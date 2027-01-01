"""Recordings of trials with one input and one output.

A trial is a series of recordings that belong together, for example those of one day.
Neighbouring samples and recordings resemble each other, so the trial is the group that
is never split between partitions.
"""

from collections.abc import Iterable
from dataclasses import dataclass
from hashlib import sha256

import numpy as np
from bb_contracts import (
    Digest,
    Exclusion,
    GroupId,
    Partition,
    Reference,
    SplitId,
    SplitManifest,
)
from numpy.typing import ArrayLike, NDArray

from controlsystemslab.domain.arrays import Vector, checked_array
from controlsystemslab.domain.checks import (
    checked_count,
    checked_name,
    checked_units,
    checked_vector,
    exact_duration,
)
from controlsystemslab.domain.json_values import integer, items, number, object_fields, text

SCHEMA = Reference("controlsystemslab.recording", 1)
GROUP_KEY = "trial"
SPLIT_METHOD = Reference("by-trial", 1)
TRAIN = "train"


@dataclass(frozen=True)
class KnownError:
    """Samples whose output is known to be wrong, up to but without `to_tick`."""

    from_tick: int
    to_tick: int
    reason: str

    def __post_init__(self) -> None:
        checked_count("from_tick", self.from_tick)
        if checked_count("to_tick", self.to_tick) <= self.from_tick:
            raise ValueError(f"to_tick must be after from_tick {self.from_tick}")
        if not self.reason.strip():
            raise ValueError("a known error needs a reason")


@dataclass(frozen=True, eq=False)
class Recording:
    """Input and output at the same samples without a gap in time.

    Attributes:
        recording_id: Name of the recording.
        trial: Series of trials to which it belongs.
        sample_time: Seconds between two samples.
        input: Executed action, held until the next sample.
        output: Measured output. A missing value is NaN and never a number.
        input_unit: Unit of the input.
        output_unit: Unit of the output.
        low: Lower actuator limit.
        high: Upper actuator limit.
        known_errors: Samples with a wrong output. Their values are kept.
    """

    recording_id: str
    trial: GroupId
    sample_time: float
    input: Vector
    output: Vector
    input_unit: str
    output_unit: str
    low: float
    high: float
    known_errors: tuple[KnownError, ...] = ()

    def __post_init__(self) -> None:
        checked_name("recording_id", self.recording_id)
        if not exact_duration("sample_time", self.sample_time):
            raise ValueError("sample_time must be positive")
        checked_units((self.input_unit, self.output_unit))
        checked_array("limits", [self.low, self.high], (2,))
        if self.low > self.high:
            raise ValueError("the lower limit is above the upper limit")
        object.__setattr__(self, "input", checked_vector("input", self.input))
        if ((self.input < self.low) | (self.input > self.high)).any():
            raise ValueError("the input leaves its limits, so it is no executed action")
        output = np.array(self.output, dtype=np.float64)
        if output.shape != self.input.shape or np.isinf(output).any():
            raise ValueError(f"output must have {len(self.input)} finite or missing values")
        output.flags.writeable = False
        object.__setattr__(self, "output", output)
        if any(error.to_tick > len(output) for error in self.known_errors):
            raise ValueError("a known error is after the end of the recording")
        if not self.usable.any():
            raise ValueError(f"the recording {self.recording_id} has no usable output")

    @property
    def usable(self) -> NDArray[np.bool_]:
        """Samples whose output is neither missing nor known to be wrong."""
        result: NDArray[np.bool_] = np.isfinite(self.output) & ~self.known_wrong
        return result

    @property
    def known_wrong(self) -> NDArray[np.bool_]:
        """Samples whose output is known to be wrong."""
        result = np.zeros(len(self.output), dtype=np.bool_)
        for error in self.known_errors:
            result[error.from_tick : error.to_tick] = True
        return result


@dataclass(frozen=True, eq=False)
class RecordingSet:
    """Recordings of one partition with the same units and sample time.

    Functions that learn from data accept the partition `train` only. The name comes
    from the loader, so it must not be changed by hand.
    """

    partition: str
    recordings: tuple[Recording, ...]

    def __post_init__(self) -> None:
        checked_name("partition", self.partition)
        object.__setattr__(self, "recordings", checked_recordings(self.recordings))

    def require_training(self) -> None:
        """Stop a function that would learn from other data.

        Raises:
            ValueError: If this is not the training partition.
        """
        if self.partition != TRAIN:
            raise ValueError(f"training data only, got the partition {self.partition!r}")


def checked_recordings(recordings: Iterable[Recording]) -> tuple[Recording, ...]:
    """Return recordings that can be used together.

    Raises:
        ValueError: If there are none, a name or the values appear twice or the units
            or the sample times differ.
    """
    recordings = tuple(recordings)
    if not recordings:
        raise ValueError("there are no recordings")
    first = recordings[0]
    names: set[str] = set()
    contents: dict[tuple[bytes, bytes], str] = {}
    for item in recordings:
        if item.recording_id in names:
            raise ValueError(f"the recording {item.recording_id} appears twice")
        names.add(item.recording_id)
        if (item.input_unit, item.output_unit) != (first.input_unit, first.output_unit):
            raise ValueError(f"{item.recording_id} has another unit than {first.recording_id}")
        if item.sample_time != first.sample_time:
            raise ValueError(
                f"{item.recording_id} has another sample_time than {first.recording_id}"
            )
        # A copy under another trial would put the same data into two partitions.
        content = (item.input.tobytes(), item.output.tobytes())
        if content in contents:
            raise ValueError(f"{contents[content]} and {item.recording_id} have the same values")
        contents[content] = item.recording_id
    return recordings


def split_by_trial(
    trials: Iterable[GroupId],
    *,
    dataset_digest: Digest,
    seed: int,
    test_trials: int,
    exclusions: tuple[Exclusion, ...] = (),
) -> SplitManifest:
    """Assign whole trials to the partitions `train` and `test`.

    The order follows a hash of seed and name. So it depends neither on the order of the
    arguments nor on the random generator of a library version.

    Args:
        trials: Trials of the dataset. Repeated names count once.
        dataset_digest: Digest of the data.
        seed: Number that selects one of the possible splits.
        test_trials: Number of trials in `test`.
        exclusions: Trials that are left out, with the reason.

    Raises:
        ValueError: If a partition would be empty or an excluded trial does not exist.
    """
    remaining = set(trials)
    for exclusion in exclusions:
        if exclusion.group not in remaining:
            raise ValueError(f"the excluded trial {exclusion.group} does not exist")
        remaining.remove(exclusion.group)
    if type(test_trials) is not int or not 0 < test_trials < len(remaining):
        raise ValueError(
            f"test_trials must leave trials for both partitions, got {test_trials!r} "
            f"of {len(remaining)}"
        )
    order = sorted(remaining, key=lambda trial: sha256(f"{seed}:{trial}".encode()).digest())
    return SplitManifest(
        id=SplitId("by-trial-split"),
        dataset_digest=dataset_digest,
        method=SPLIT_METHOD,
        seed=seed,
        partitions=(
            Partition(TRAIN, frozenset(order[test_trials:])),
            Partition("test", frozenset(order[:test_trials])),
        ),
        exclusions=exclusions,
    )


def recordings_from_json(data: object) -> tuple[Recording, ...]:
    """Check a parsed dataset and convert it.

    Raises:
        ValueError: If a field is missing, unknown or malformed or the recordings do not
            fit together.
    """
    fields = object_fields("dataset", data, "schema", "recordings")
    if fields["schema"] != str(SCHEMA):
        raise ValueError(f"unknown schema {fields['schema']!r}, expected {SCHEMA}")
    return checked_recordings(
        _recording(item) for item in items("recordings", fields["recordings"])
    )


def _recording(data: object) -> Recording:
    fields = object_fields(
        "recording",
        data,
        "recording_id",
        GROUP_KEY,
        "sample_period_s",
        "input",
        "output",
        "known_errors",
    )
    action = object_fields("input", fields["input"], "unit", "low", "high", "values")
    output = object_fields("output", fields["output"], "unit", "values")
    return Recording(
        recording_id=text("recording_id", fields["recording_id"]),
        trial=GroupId(text(GROUP_KEY, fields[GROUP_KEY])),
        sample_time=number("sample_period_s", fields["sample_period_s"]),
        input=_values("input", action["values"], missing=False),
        output=_values("output", output["values"], missing=True),
        input_unit=text("unit", action["unit"]),
        output_unit=text("unit", output["unit"]),
        low=number("low", action["low"]),
        high=number("high", action["high"]),
        known_errors=tuple(
            _known_error(item) for item in items("known_errors", fields["known_errors"])
        ),
    )


def _values(name: str, data: object, *, missing: bool) -> Vector:
    values: ArrayLike = [
        np.nan if missing and value is None else number(name, value) for value in items(name, data)
    ]
    return np.array(values, dtype=np.float64)


def _known_error(data: object) -> KnownError:
    fields = object_fields("known error", data, "from_tick", "to_tick", "reason")
    return KnownError(
        from_tick=integer("from_tick", fields["from_tick"]),
        to_tick=integer("to_tick", fields["to_tick"]),
        reason=text("reason", fields["reason"]),
    )
