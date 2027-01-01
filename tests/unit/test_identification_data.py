"""Recordings of trials, their split and what may be learned from them."""

import importlib.util
import json
from dataclasses import replace
from hashlib import sha256
from pathlib import Path

import numpy as np
import pytest
from bb_contracts import Digest, Exclusion, GroupId, digest_of
from numpy.testing import assert_allclose, assert_array_equal

from controlsystemslab.adapters.recording_files import load_recordings
from controlsystemslab.domain.identification.analysis import analyse_recording, estimate_dead_time
from controlsystemslab.domain.identification.preparation import fit_scaling, trial_folds, windows
from controlsystemslab.domain.identification.recordings import (
    KnownError,
    Recording,
    RecordingSet,
    recordings_from_json,
    split_by_trial,
)

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "fixtures" / "controlsystemslab-identification.json"
DATASET = ROOT / "data" / "manifests" / "controlsystemslab-identification.dataset.json"
SPLIT = ROOT / "data" / "manifests" / "controlsystemslab-identification.split.json"
PROTOCOL = ROOT / "protocols" / "identification" / "v1" / "protocol.json"
DIGEST = Digest("0" * 64)


def load(data=DATA, *, manifest=DATASET, split=SPLIT, partition="train", use="development"):
    return load_recordings(data, manifest=manifest, split=split, partition=partition, use=use)


def recording(name="a.1", *, trial=None, seed=0, **changes) -> Recording:
    rng = np.random.default_rng(seed)
    values = {
        "recording_id": name,
        "trial": GroupId(trial or name.split(".")[0]),
        "sample_time": 0.5,
        "input": rng.choice([1.0, 3.0], 100),
        "output": rng.normal(20.0, 1.0, 100),
        "input_unit": "V",
        "output_unit": "Cel",
        "low": 0.0,
        "high": 5.0,
    }
    return Recording(**(values | changes))


def training(*recordings) -> RecordingSet:
    return RecordingSet("train", recordings)


def delayed(lag: int, *, hold=1, seed=3, name="a.1") -> Recording:
    """First order response whose first reaction comes `lag` samples after the input."""
    samples = 600
    rng = np.random.default_rng(seed)
    action = np.repeat(rng.choice([1.0, 3.0], samples // hold + 1), hold)[:samples]
    output = np.zeros(samples)
    for tick in range(1, samples):
        arrived = action[tick - lag] if tick >= lag else 0.0
        output[tick] = 0.8 * output[tick - 1] + 0.2 * arrived
    return recording(name, input=action, output=output + rng.normal(0.0, 0.05, samples))


# Partitions


def test_trial_in_one_partition() -> None:
    trials = [GroupId(f"trial-{number}") for number in range(9)]
    excluded = (Exclusion(trials[0], "Constant input"),)
    for seed in range(20):
        split = split_by_trial(
            trials, dataset_digest=DIGEST, seed=seed, test_trials=3, exclusions=excluded
        )
        parts = {partition.name: partition.groups for partition in split.partitions}
        assert set(parts) == {"train", "test"}
        assert len(parts["test"]) == 3
        assert not parts["train"] & parts["test"]
        assert parts["train"] | parts["test"] == set(trials[1:])


def test_the_split_depends_on_the_seed_and_not_on_the_order() -> None:
    trials = [GroupId(f"trial-{number}") for number in range(9)]

    def split(order, seed):
        return split_by_trial(order, dataset_digest=DIGEST, seed=seed, test_trials=3)

    assert split(trials, 1).digest == split(trials[::-1] + trials, 1).digest
    # The digest contains the seed itself, so the groups are compared.
    tests = {
        next(part.groups for part in split(trials, seed).partitions if part.name == "test")
        for seed in range(10)
    }
    assert len(tests) > 1


@pytest.mark.parametrize("count", [0, 9, 10, 1.0])
def test_a_split_without_training_or_test_trials_is_rejected(count) -> None:
    trials = [GroupId(f"trial-{number}") for number in range(9)]
    with pytest.raises(ValueError, match="test_trials"):
        split_by_trial(trials, dataset_digest=DIGEST, seed=0, test_trials=count)


def test_an_exclusion_without_a_trial_is_rejected() -> None:
    with pytest.raises(ValueError, match="other"):
        split_by_trial(
            [GroupId("a"), GroupId("b")],
            dataset_digest=DIGEST,
            seed=0,
            test_trials=1,
            exclusions=(Exclusion(GroupId("other"), "Unknown"),),
        )


def test_all_recordings_of_a_trial_stay_together() -> None:
    train, test = load(), load(partition="test")

    assert train.partition == "train"
    assert test.partition == "test"
    trials = [{str(item.trial) for item in part.recordings} for part in (train, test)]
    assert not trials[0] & trials[1]
    assert len(trials[0] | trials[1]) == 6
    assert "constant" not in trials[0] | trials[1]
    assert len(train.recordings) + len(test.recordings) > 6


def test_windows_stay_inside_one_recording() -> None:
    first, second = recording("a.1"), recording("a.2", seed=1)
    result = windows(training(first, second), length=30, stride=20)

    assert [(w.recording_id, w.start) for w in result] == [
        (name, start) for name in ("a.1", "a.2") for start in (0, 20, 40, 60)
    ]
    assert {str(w.trial) for w in result} == {"a"}
    assert_array_equal(result[5].output, second.output[20:50])


def test_windows_skip_unusable_samples() -> None:
    output = np.full(100, 20.0)
    output[35] = np.nan
    item = recording(output=output, known_errors=(KnownError(70, 72, "sensor stuck"),))

    result = windows(training(item), length=10, stride=10)
    assert [w.start for w in result] == [0, 10, 20, 40, 50, 60, 80, 90]


@pytest.mark.parametrize(("length", "stride"), [(0, 1), (1, 0), (101, 1), (2.0, 1)])
def test_impossible_windows_are_rejected(length, stride) -> None:
    with pytest.raises(ValueError, match=r"length|stride"):
        windows(training(recording()), length=length, stride=stride)


# Only training data may be learned from


def test_scaling_uses_train_only(tmp_path: Path) -> None:
    before = fit_scaling(load())
    content = json.loads(DATA.read_text(encoding="utf-8"))
    held_back = {str(item.trial) for item in load(partition="test").recordings}
    for item in content["recordings"]:
        if item["trial"] in held_back:
            item["output"]["values"] = [
                None if value is None else 1000.0 * value for value in item["output"]["values"]
            ]
    blob = json.dumps(content).encode()
    dataset = json.loads(DATASET.read_text(encoding="utf-8"))
    split = json.loads(SPLIT.read_text(encoding="utf-8"))
    dataset["sha256"] = split["dataset_digest"] = sha256(blob).hexdigest()
    split["digest"] = str(digest_of({k: v for k, v in split.items() if k not in {"id", "digest"}}))
    paths = [tmp_path / name for name in ("data.json", "dataset.json", "split.json")]
    for path, text in zip(
        paths, (blob, json.dumps(dataset).encode(), json.dumps(split).encode()), strict=True
    ):
        path.write_bytes(text)
    changed = {"manifest": paths[1], "split": paths[2]}

    assert np.nanmax(load(paths[0], partition="test", **changed).recordings[0].output) > 1000
    assert fit_scaling(load(paths[0], **changed)) == before


@pytest.mark.parametrize("partition", ["test", "validation"])
def test_nothing_is_learned_from_another_partition(partition: str) -> None:
    other = RecordingSet(partition, (delayed(2), delayed(2, name="b.1", seed=4)))

    with pytest.raises(ValueError, match="training data only"):
        fit_scaling(other)
    with pytest.raises(ValueError, match="training data only"):
        trial_folds(other, count=2)
    with pytest.raises(ValueError, match="training data only"):
        estimate_dead_time(other, max_lag=10, prewhitening_order=2, significance=0.01)


def test_scaling_has_the_hand_calculated_values() -> None:
    item = recording(
        input=[0.0, 2.0, 4.0, 2.0],
        output=[10.0, 14.0, np.nan, 99.0],
        known_errors=(KnownError(3, 4, "sensor stuck"),),
    )
    scaling = fit_scaling(training(item))

    # The input has no unusable sample. The output has the usable values 10 and 14 only.
    assert (scaling.input_mean, scaling.output_mean, scaling.output_deviation) == (2.0, 12.0, 2.0)
    assert_allclose(scaling.input_deviation, np.sqrt(2.0))
    scaled = scaling.apply(item)
    assert_allclose(scaled.output[:2], [-1.0, 1.0])
    assert np.isnan(scaled.output[2])
    assert (scaled.input_unit, scaled.output_unit) == ("1", "1")
    assert_allclose(scaled.high, 3.0 / np.sqrt(2.0))
    assert_allclose(scaling.restore_output(scaled.output[:2]), [10.0, 14.0])
    with pytest.raises(ValueError, match="unit"):
        scaling.apply(scaled)


def test_a_constant_signal_cannot_be_scaled() -> None:
    with pytest.raises(ValueError, match="input does not vary"):
        fit_scaling(training(recording(input=np.full(100, 0.1))))


def test_folds_for_the_parameter_search_keep_trials_together() -> None:
    items = [recording(f"{t}.{n}", seed=i) for i, t in enumerate("abcde") for n in (1, 2)]
    for seed, item in enumerate(items):
        items[seed] = replace(item, output=item.output + seed)
    folds = trial_folds(training(*items), count=3)

    seen = []
    for fit, held in folds:
        assert (fit.partition, held.partition) == ("train", "validation")
        trials = [{str(item.trial) for item in part.recordings} for part in (fit, held)]
        assert not trials[0] & trials[1]
        assert trials[0] | trials[1] == set("abcde")
        seen += sorted(trials[1])
    assert sorted(seen) == list("abcde")


@pytest.mark.parametrize("count", [1, 3, 2.0])
def test_an_impossible_number_of_folds_is_rejected(count) -> None:
    with pytest.raises(ValueError, match="count"):
        trial_folds(training(recording("a.1"), recording("b.1", seed=1)), count=count)


# Analysis


def test_analysis_counts_missing_wrong_and_saturated_samples() -> None:
    action = np.tile([0.0, 2.0, 5.0, 3.0, 5.0], 20)
    output = np.full(100, 20.0)
    output[:5] = np.nan
    item = recording(input=action, output=output, known_errors=(KnownError(3, 10, "sensor stuck"),))
    result = analyse_recording(item, max_order=3)

    assert (result.samples, result.missing, result.known_wrong) == (100, 5, 7)
    assert result.usable == 90
    assert (result.at_low, result.at_high) == (20, 40)


@pytest.mark.parametrize(
    ("signal", "order"),
    [
        (np.full(200, 2.0), 0),
        (2.0 + np.sin(0.3 * np.arange(200)), 2),
        (2.0 + np.sin(0.3 * np.arange(200)) + np.sin(1.1 * np.arange(200)), 4),
        (np.random.default_rng(0).choice([1.0, 3.0], 200), 6),
    ],
)
def test_excitation_order(signal, order: int) -> None:
    item = recording(input=signal, output=np.arange(200.0))

    assert analyse_recording(item, max_order=6).excitation_order == order


def test_a_single_step_has_a_weak_excitation() -> None:
    step = recording(input=np.repeat([1.0, 3.0], 50))
    noise = recording()

    weak, strong = (analyse_recording(item, max_order=5) for item in (step, noise))
    assert weak.excitation_ratio < 0.1 < strong.excitation_ratio


@pytest.mark.parametrize("lag", [1, 2, 4, 7])
@pytest.mark.parametrize("hold", [1, 3])
def test_dead_time_is_found(lag: int, hold: int) -> None:
    data = training(delayed(lag, hold=hold), delayed(lag, hold=hold, seed=5, name="b.1"))
    result = estimate_dead_time(data, max_lag=12, prewhitening_order=16, significance=0.01)

    # A held action without dead time is seen one sample later.
    assert result.first_lag == lag
    assert_allclose([result.low, result.high], [0.5 * (lag - 1), 0.5 * lag])


@pytest.mark.parametrize("order", [0, 2, 6])
def test_an_input_that_is_not_whitened_is_rejected(order: int) -> None:
    # Without the check the correlation of the held input shows a reaction at lag zero.
    data = training(delayed(7, hold=3), delayed(7, hold=3, seed=5, name="b.1"))

    with pytest.raises(ValueError, match="prewhitening_order"):
        estimate_dead_time(data, max_lag=12, prewhitening_order=order, significance=0.01)


def test_an_alternating_input_is_not_white() -> None:
    rng = np.random.default_rng(0)
    action = np.where(rng.random(600) < 0.9, np.tile([1.0, 3.0], 300), 2.0)
    data = training(recording(input=action, output=rng.normal(20.0, 1.0, 600)))

    with pytest.raises(ValueError, match="prewhitening_order"):
        estimate_dead_time(data, max_lag=1, prewhitening_order=0, significance=0.01)


def test_the_threshold_counts_every_lag_and_every_pair() -> None:
    result = estimate_dead_time(
        training(delayed(4)), max_lag=9, prewhitening_order=2, significance=0.01
    )

    # Ten lags share 0.01 on two sides, so the quantile of 1 - 0.0005 is 3.2905. At lag 4
    # there are 600 - 2 - 4 pairs.
    assert_allclose(result.threshold, 3.2905 / np.sqrt(594), rtol=1e-4)


def test_dead_time_ignores_unusable_samples() -> None:
    item = delayed(4)
    output = item.output.copy()
    output[100:110] = np.nan
    output[200:210] = 1e6
    item = replace(item, output=output, known_errors=(KnownError(200, 210, "sensor fault"),))

    result = estimate_dead_time(training(item), max_lag=12, prewhitening_order=4, significance=0.01)
    assert result.first_lag == 4


def test_an_output_without_reaction_has_no_dead_time() -> None:
    rng = np.random.default_rng(1)
    item = recording(input=rng.choice([1.0, 3.0], 600), output=rng.normal(20.0, 1.0, 600))

    with pytest.raises(ValueError, match="no reaction"):
        estimate_dead_time(training(item), max_lag=10, prewhitening_order=2, significance=0.001)


@pytest.mark.parametrize(
    "changes",
    [{"max_lag": 0}, {"max_lag": 600}, {"prewhitening_order": -1}, {"significance": 0.0}],
)
def test_wrong_options_of_the_dead_time_are_rejected(changes) -> None:
    options = {"max_lag": 10, "prewhitening_order": 2, "significance": 0.01} | changes
    with pytest.raises(ValueError, match=next(iter(changes))):
        estimate_dead_time(training(delayed(2)), **options)


# Recordings


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"input": [1.0, np.nan], "output": [1.0, 1.0]}, "input"),
        ({"input": [1.0, 6.0], "output": [1.0, 1.0]}, "limits"),
        ({"output": [1.0]}, "output"),
        ({"output": np.full(100, np.inf)}, "output"),
        ({"output": np.full(100, np.nan)}, "no usable"),
        ({"sample_time": 0.0}, "sample_time"),
        ({"output_unit": ""}, "unit"),
        ({"low": 6.0}, "limit"),
        ({"known_errors": (KnownError(90, 101, "sensor stuck"),)}, "end of the recording"),
        ({"recording_id": "a b"}, "recording_id"),
    ],
)
def test_wrong_recordings_are_rejected(changes, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        recording(**changes)


@pytest.mark.parametrize(
    ("other", "message"),
    [
        ({"output_unit": "K"}, "unit"),
        ({"sample_time": 0.1}, "sample_time"),
        ({"name": "a.1"}, "twice"),
        ({"seed": 0}, "same values"),
    ],
)
def test_recordings_that_do_not_fit_together_are_rejected(other, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        training(recording("a.1"), recording(**({"name": "b.1", "seed": 1} | other)))


def test_recordings_are_read_only() -> None:
    with pytest.raises(ValueError, match="read-only"):
        recording().output[0] = 1.0


@pytest.mark.parametrize(
    ("path", "value", "message"),
    [
        (("trial",), 7, "trial"),
        (("input", "values"), [1.0], "output"),
        (("input", "values", 0), None, "input"),
        (("output", "values", 0), "20", "output"),
        (("output", "low"), 0.0, "exactly the fields"),
        (("known_errors",), [{"from_tick": 5, "to_tick": 5, "reason": "none"}], "to_tick"),
        (("known_errors",), [{"from_tick": -1, "to_tick": 5, "reason": "none"}], "from_tick"),
        (("known_errors",), [{"from_tick": 0, "to_tick": 5, "reason": ""}], "reason"),
    ],
)
def test_a_malformed_file_is_rejected(path, value, message: str) -> None:
    content = json.loads(DATA.read_text(encoding="utf-8"))
    target = content["recordings"][0]
    for key in path[:-1]:
        target = target[key]
    target[path[-1]] = value

    with pytest.raises(ValueError, match=message):
        recordings_from_json(content)


# Stored dataset and protocol


def test_the_script_reproduces_the_stored_dataset(tmp_path: Path) -> None:
    path = ROOT / "scripts" / "make_identification_recordings.py"
    spec = importlib.util.spec_from_file_location("make_identification_recordings", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    stored = json.loads(DATA.read_text(encoding="utf-8"))["recordings"]
    created = module.dataset()["recordings"]

    assert [item["recording_id"] for item in created] == [item["recording_id"] for item in stored]
    for new, old in zip(created, stored, strict=True):
        assert_allclose(new["input"]["values"], old["input"]["values"], atol=2e-4)
        values = [np.array(item["output"]["values"], dtype=float) for item in (new, old)]
        assert_allclose(*values, atol=2e-4)


def test_the_protocol_fits_the_dataset() -> None:
    protocol = json.loads(PROTOCOL.read_text(encoding="utf-8"))
    split = json.loads(SPLIT.read_text(encoding="utf-8"))
    dataset = json.loads(DATASET.read_text(encoding="utf-8"))

    assert protocol["dataset"] == {
        "id": dataset["id"],
        "revision": dataset["revision"],
        "sha256": dataset["sha256"],
    }
    assert protocol["split"] == {
        "id": split["id"],
        "method": split["method"],
        "digest": split["digest"],
    }
    train = load()
    assert windows(train, **protocol["windows"])
    assert len(trial_folds(train, count=protocol["parameter_search"]["folds"])) > 1

    # The constructed plant has a dead time of 1.5 s.
    result = estimate_dead_time(train, **protocol["dead_time"])
    assert result.low <= 1.5 < result.high
