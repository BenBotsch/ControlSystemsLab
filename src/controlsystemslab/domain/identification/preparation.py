"""Windows, scaling and folds of recordings."""

from dataclasses import dataclass, replace

import numpy as np
from bb_contracts import GroupId
from numpy.typing import ArrayLike

from controlsystemslab.domain.arrays import Vector
from controlsystemslab.domain.identification.recordings import TRAIN, Recording, RecordingSet


@dataclass(frozen=True, eq=False)
class Window:
    """Consecutive samples of one recording.

    Attributes:
        recording_id: Recording from which the samples come.
        trial: Trial of the recording.
        start: First sample in the recording.
        input: Executed actions.
        output: Measured outputs, all of them usable.
    """

    recording_id: str
    trial: GroupId
    start: int
    input: Vector
    output: Vector


def windows(data: RecordingSet, *, length: int, stride: int) -> tuple[Window, ...]:
    """Cut every recording into windows of the same length.

    The windows are cut after the split, so overlapping ones are in one partition. A
    window with an unusable output and a remainder at the end are left out.

    Args:
        data: Recordings of one partition.
        length: Samples per window.
        stride: Samples between two starts.

    Raises:
        ValueError: If an argument is no positive integer or there is no window.
    """
    for name, value in (("length", length), ("stride", stride)):
        if type(value) is not int or value < 1:
            raise ValueError(f"{name} must be a positive integer, got {value!r}")
    result = tuple(
        Window(
            recording_id=item.recording_id,
            trial=item.trial,
            start=start,
            input=item.input[start : start + length],
            output=item.output[start : start + length],
        )
        for item in data.recordings
        for start in range(0, len(item.input) - length + 1, stride)
        if item.usable[start : start + length].all()
    )
    if not result:
        raise ValueError(f"no recording has {length} usable samples in a row for this length")
    return result


@dataclass(frozen=True)
class Scaling:
    """Mean and standard deviation of the training data.

    Attributes:
        input_mean: Mean of the input.
        input_deviation: Standard deviation of the input.
        output_mean: Mean of the usable outputs.
        output_deviation: Standard deviation of the usable outputs.
        input_unit: Unit of the unscaled input.
        output_unit: Unit of the unscaled output.
    """

    input_mean: float
    input_deviation: float
    output_mean: float
    output_deviation: float
    input_unit: str
    output_unit: str

    def apply(self, recording: Recording) -> Recording:
        """Return a recording without units, whose limits are scaled as well.

        Raises:
            ValueError: If the recording has other units.
        """
        units = (recording.input_unit, recording.output_unit)
        if units != (self.input_unit, self.output_unit):
            raise ValueError(f"the scaling belongs to another unit than {units}")
        low, high = (
            (limit - self.input_mean) / self.input_deviation
            for limit in (recording.low, recording.high)
        )
        return replace(
            recording,
            input=(recording.input - self.input_mean) / self.input_deviation,
            output=(recording.output - self.output_mean) / self.output_deviation,
            input_unit="1",
            output_unit="1",
            low=low,
            high=high,
        )

    def restore_output(self, output: ArrayLike) -> Vector:
        """Return scaled outputs in their original unit."""
        return np.asarray(output, dtype=np.float64) * self.output_deviation + self.output_mean


def fit_scaling(training: RecordingSet) -> Scaling:
    """Determine the scaling from the training data.

    Every sample counts once. The input of an unusable sample counts too, because only
    its output is in doubt.

    Raises:
        ValueError: If the data are no training data or a signal does not vary.
    """
    training.require_training()
    action = np.concatenate([item.input for item in training.recordings])
    output = np.concatenate([item.output[item.usable] for item in training.recordings])
    for name, values in (("input", action), ("output", output)):
        if values.min() == values.max():
            raise ValueError(f"the {name} does not vary, so it cannot be scaled")
    first = training.recordings[0]
    return Scaling(
        input_mean=float(action.mean()),
        input_deviation=float(action.std()),
        output_mean=float(output.mean()),
        output_deviation=float(output.std()),
        input_unit=first.input_unit,
        output_unit=first.output_unit,
    )


def trial_folds(
    training: RecordingSet, *, count: int
) -> tuple[tuple[RecordingSet, RecordingSet], ...]:
    """Split the training data for a parameter search.

    Each trial is held back in exactly one fold. A scaling belongs to the first part of
    a fold, so it has to be fitted again for every fold.

    Args:
        training: Recordings of the training partition.
        count: Number of folds.

    Returns:
        Pairs of the part for fitting, which is `train`, and the part `validation`.

    Raises:
        ValueError: If the data are no training data or there are fewer trials than folds.
    """
    training.require_training()
    trials = sorted({str(item.trial) for item in training.recordings})
    if type(count) is not int or not 2 <= count <= len(trials):
        raise ValueError(f"count must be in [2, {len(trials)}], got {count!r}")
    folds = []
    for fold in range(count):
        held = set(trials[fold::count])
        folds.append(
            (
                RecordingSet(TRAIN, _choose(training, set(trials) - held)),
                RecordingSet("validation", _choose(training, held)),
            )
        )
    return tuple(folds)


def _choose(data: RecordingSet, trials: set[str]) -> tuple[Recording, ...]:
    return tuple(item for item in data.recordings if str(item.trial) in trials)
