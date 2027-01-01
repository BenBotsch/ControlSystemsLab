"""Development cases, their manifests and the separation of groups."""

import json
from collections.abc import Callable
from hashlib import sha256
from pathlib import Path

import pytest
from bb_contracts import digest_of
from numpy.testing import assert_allclose

from controlsystemslab.adapters.dataset_files import MAX_BYTES
from controlsystemslab.adapters.scenario_files import load_scenarios

DATA = Path(__file__).resolve().parents[2] / "data"
CASES = DATA / "fixtures" / "controlsystemslab-dev.json"
DATASET = DATA / "manifests" / "controlsystemslab-dev.dataset.json"
SPLIT = DATA / "manifests" / "controlsystemslab-dev.split.json"


def load(cases=CASES, *, manifest=DATASET, split=SPLIT, partition="development", use="development"):
    return load_scenarios(cases, manifest=manifest, split=split, partition=partition, use=use)


class Files:
    """Copy of the dataset whose digests follow a change, so later checks are reached."""

    def __init__(self, folder: Path) -> None:
        self.cases, self.manifest, self.split = (
            folder / name for name in ("cases.json", "dataset.json", "split.json")
        )
        self.data = json.loads(CASES.read_text(encoding="utf-8"))
        self.dataset = json.loads(DATASET.read_text(encoding="utf-8"))
        self.assignment = json.loads(SPLIT.read_text(encoding="utf-8"))

    def write(self, text: str | None = None) -> None:
        blob = (json.dumps(self.data) if text is None else text).encode()
        self.cases.write_bytes(blob)
        self.dataset["sha256"] = self.assignment["dataset_digest"] = sha256(blob).hexdigest()
        content = {k: v for k, v in self.assignment.items() if k not in {"id", "digest"}}
        self.assignment["digest"] = str(digest_of(content))
        self.manifest.write_text(json.dumps(self.dataset), encoding="utf-8")
        self.split.write_text(json.dumps(self.assignment), encoding="utf-8")

    def load(self, **options):
        return load(self.cases, manifest=self.manifest, split=self.split, **options)


@pytest.fixture
def files(tmp_path: Path) -> Files:
    return Files(tmp_path)


def test_the_development_cases_load() -> None:
    scenarios = load()

    assert len(scenarios) == 12
    assert len({str(scenario.case_id) for scenario in scenarios}) == 12
    assert len({scenario.group for scenario in scenarios}) == 3
    saturation = next(s for s in scenarios if str(s.case_id) == "pt1-gain-1-tau-2.saturation")
    assert_allclose(saturation.set_points[[0, 149, 150, 299], 0], [1.5, 1.5, 0.5, 0.5])


# Groups


def test_group_in_one_partition(files: Files) -> None:
    groups = files.assignment["partitions"]["development"]
    files.assignment["partitions"]["test"] = [groups[0]]
    files.write()

    with pytest.raises(ValueError, match="more than once"):
        files.load()


def test_only_the_requested_partition_is_returned(files: Files) -> None:
    held_back = files.assignment["partitions"]["development"].pop()
    files.assignment["partitions"]["test"] = [held_back]
    files.write()

    assert held_back not in {str(scenario.group) for scenario in files.load()}
    assert {str(scenario.group) for scenario in files.load(partition="test")} == {held_back}


def test_an_excluded_group_is_not_returned(files: Files) -> None:
    excluded = files.assignment["partitions"]["development"].pop()
    files.assignment["exclusions"] = [{"group": excluded, "reason": "Constructed for a test"}]
    files.write()

    assert len(files.load()) == 8


def test_a_group_without_partition_blocks(files: Files) -> None:
    files.assignment["partitions"]["development"].pop()
    files.write()

    with pytest.raises(ValueError, match="does not assign"):
        files.load()


def test_a_group_without_cases_blocks(files: Files) -> None:
    files.assignment["partitions"]["development"].append("unknown-plant")
    files.write()

    with pytest.raises(ValueError, match="has no cases"):
        files.load()


def test_one_plant_under_two_groups_blocks(files: Files) -> None:
    # Otherwise the same plant could be in two partitions under different names.
    files.data["cases"][4]["plant"] = files.data["cases"][0]["plant"]
    for case in files.data["cases"][5:8]:
        case["plant"] = files.data["cases"][0]["plant"]
    files.write()

    with pytest.raises(ValueError, match="same plant"):
        files.load()


def test_two_plants_in_one_group_block(files: Files) -> None:
    files.data["cases"][1]["plant"] = {"kind": "pt1", "gain": 1.0, "tau_s": 2.5}
    files.write()

    with pytest.raises(ValueError, match="different plants"):
        files.load()


# Origin and permitted use


def test_changed_data_blocks(files: Files) -> None:
    files.write()
    files.cases.write_bytes(files.cases.read_bytes() + b" ")

    with pytest.raises(ValueError, match="digest of the data"):
        files.load()


def test_a_split_of_other_data_blocks(files: Files) -> None:
    files.write()

    with pytest.raises(ValueError, match="split belongs to other data"):
        load(files.cases, manifest=files.manifest)


def test_a_use_that_is_not_permitted_blocks() -> None:
    with pytest.raises(ValueError, match="does not permit"):
        load(use="training")


def test_an_unknown_partition_blocks() -> None:
    with pytest.raises(ValueError, match="no partition"):
        load(partition="test")


@pytest.mark.parametrize(
    ("field", "value"), [("group_key", "station"), ("schema_rev", "controlsystemslab.scenario@2")]
)
def test_a_manifest_of_another_format_blocks(files: Files, field: str, value: str) -> None:
    files.dataset[field] = value
    files.write()

    with pytest.raises(ValueError, match=field):
        files.load()


# Times and values of a case


def change(path: tuple, value: object) -> Callable[[dict], None]:
    def apply(case: dict) -> None:
        for key in path[:-1]:
            case = case[key]
        case[path[-1]] = value

    return apply


@pytest.mark.parametrize(
    ("path", "value", "message"),
    [
        (("sensor", "delay_s"), -0.1, "delay_s"),
        (("sensor", "delay_s"), 1e-7, "delay_s"),
        (("sensor", "delay_s"), 30.0, "never available"),
        (("sample_period_s",), 0.0, "sample_period_s"),
        (("sample_period_s",), 1 / 3, "sample_period_s"),
        (("steps",), 0, "steps"),
        (("steps",), 10**9, "steps"),
        (("steps",), 300.0, "steps"),
        (("set_points",), [], "set_points"),
        (("set_points",), [{"from_tick": 1, "value": 1.0}], "tick 0"),
        (
            ("set_points",),
            [{"from_tick": 0, "value": 1.0}, {"from_tick": 0, "value": 2.0}],
            "increase",
        ),
        (
            ("set_points",),
            [{"from_tick": 0, "value": 1.0}, {"from_tick": 300, "value": 2.0}],
            "end of the run",
        ),
        (("disturbances",), [{"channel": "action.0", "value": 1.0, "start_s": 30.0}], "never acts"),
        (("disturbances",), [{"channel": "state.0", "value": 1.0, "start_s": 1.0}], "channel"),
        (("disturbances",), None, "disturbances"),
        (("sensor", "variance"), -1.0, "variance"),
        (("bounds",), [1.2, 0.0], "bounds"),
        (("bounds",), [0.0], "bounds"),
        (("fallback",), 1.3, "fallback"),
        (("plant", "kind"), "pt9", "plant kind"),
        (("plant", "tau_s"), 0.0, "tau"),
        (("plant", "tau_s"), "2", "tau_s"),
        (("case_id",), "Not valid", "CaseId"),
        (("case_id",), "pt1-gain-1-tau-2.load", "twice"),
        (("case_id",), 7, "case_id"),
        (("partition",), "development", "exactly the fields"),
    ],
)
def test_a_case_with_an_error_blocks(files: Files, path, value, message: str) -> None:
    change(path, value)(files.data["cases"][0])
    files.write()

    with pytest.raises(ValueError, match=message):
        files.load()


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ('{"schema": "controlsystemslab.scenario@1", "cases": []}', "no cases"),
        ('{"schema": "controlsystemslab.scenario@2", "cases": []}', "schema"),
        ('{"schema": "a@1", "schema": "a@1", "cases": []}', "twice"),
        ('{"schema": NaN, "cases": []}', "NaN"),
        ("{", "no valid JSON"),
        ("[" * 100_000, "no valid JSON"),
        ("[]", "exactly the fields"),
    ],
)
def test_a_broken_file_blocks(files: Files, text: str, message: str) -> None:
    files.write(text)

    with pytest.raises(ValueError, match=message):
        files.load()


def test_a_file_that_is_too_large_blocks(files: Files) -> None:
    files.write()
    with files.cases.open("ab") as stream:
        stream.truncate(MAX_BYTES + 1)

    with pytest.raises(ValueError, match="larger than"):
        files.load()
