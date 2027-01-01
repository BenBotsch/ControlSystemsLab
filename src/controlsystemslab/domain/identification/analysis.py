"""Properties of recordings that decide whether a model can be identified."""

from dataclasses import dataclass

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from scipy.stats import norm

from controlsystemslab.domain.arrays import Matrix, Vector
from controlsystemslab.domain.checks import checked_count
from controlsystemslab.domain.identification.recordings import Recording, RecordingSet

# Singular values below this share of the largest one come from rounding.
_ROUNDING = 1e-9


@dataclass(frozen=True)
class RecordingAnalysis:
    """Quality of one recording. It contains no parameter of a model.

    Attributes:
        samples: Number of samples.
        missing: Samples without an output.
        known_wrong: Samples whose output is known to be wrong. They may be missing too.
        usable: Samples with a usable output.
        at_low: Samples with the action on the lower limit.
        at_high: Samples with the action on the upper limit.
        excitation_order: Number of past actions whose effects can be separated, at most
            the order that was checked.
        excitation_ratio: Smallest divided by largest singular value of the past actions
            in the checked order. A small value means that few samples carry information.
    """

    samples: int
    missing: int
    known_wrong: int
    usable: int
    at_low: int
    at_high: int
    excitation_order: int
    excitation_ratio: float


@dataclass(frozen=True)
class DeadTime:
    """First reaction of the output to the input.

    Attributes:
        first_lag: Samples between an action and the first visible reaction.
        low: Shortest dead time in seconds that fits, included.
        high: Longest dead time in seconds, excluded.
        correlations: Correlation of whitened input and output for each lag from zero on.
        threshold: Absolute correlation from which a lag counts as a reaction.
    """

    first_lag: int
    low: float
    high: float
    correlations: tuple[float, ...]
    threshold: float


def analyse_recording(recording: Recording, *, max_order: int) -> RecordingAnalysis:
    """Describe missing values, saturation and excitation of one recording.

    Args:
        recording: Recording of any partition. Nothing is learned for a model.
        max_order: Highest order of excitation that is checked.

    Raises:
        ValueError: If the recording is too short for the order.
    """
    samples = len(recording.input)
    if checked_count("max_order", max_order) < 1 or samples < 2 * max_order:
        raise ValueError(f"max_order must be in [1, {samples // 2}], got {max_order}")
    lagged = _lagged(recording.input, max_order)
    # The offset of the operating point is no excitation.
    scale = float(np.abs(recording.input).max()) * np.sqrt(lagged.size)
    strength = np.linalg.svd(lagged - lagged.mean(axis=0), compute_uv=False)
    order = int((strength > _ROUNDING * scale).sum())
    return RecordingAnalysis(
        samples=samples,
        missing=int(np.isnan(recording.output).sum()),
        known_wrong=int(recording.known_wrong.sum()),
        usable=int(recording.usable.sum()),
        at_low=int((recording.input == recording.low).sum()),
        at_high=int((recording.input == recording.high).sum()),
        excitation_order=order,
        excitation_ratio=float(strength[-1] / strength[0]) if order else 0.0,
    )


def estimate_dead_time(
    training: RecordingSet, *, max_lag: int, prewhitening_order: int, significance: float
) -> DeadTime:
    """Find the first significant reaction of the output to the input.

    An autoregressive filter makes the input of each recording nearly white. The same
    filter is applied to the output, and both are correlated for each lag. The dead time
    is a parameter of a model, so it is learned from training data only.

    The action must not depend on the output. In a closed loop the feedback adds a
    correlation that is no reaction of the plant.

    Args:
        training: Recordings of the training partition.
        max_lag: Largest lag in samples.
        prewhitening_order: Order of the filter. Zero removes the mean only.
        significance: Accepted probability that any lag without a reaction is taken for
            one. It is divided by the number of lags.

    Raises:
        ValueError: If the data are no training data, an option is out of range, the
            order is too low to whiten the input or no lag is significant.
    """
    training.require_training()
    shortest = min(len(item.input) for item in training.recordings)
    if checked_count("max_lag", max_lag) < 1:
        raise ValueError("max_lag must be positive")
    checked_count("prewhitening_order", prewhitening_order)
    if not 0 < significance < 1:
        raise ValueError(f"significance must be in (0, 1), got {significance}")
    if shortest < 2 * (max_lag + prewhitening_order + 1):
        raise ValueError(f"max_lag and prewhitening_order are too large for {shortest} samples")

    pairs = [_whitened(item, prewhitening_order) for item in training.recordings]
    _require_white([u for u, _ in pairs], max_lag=max_lag, significance=significance)
    level = float(norm.isf(significance / (2 * (max_lag + 1))))
    correlations, thresholds = [], []
    for lag in range(max_lag + 1):
        action = np.concatenate([u[: len(u) - lag] for u, _ in pairs])
        output = np.concatenate([y[lag:] for _, y in pairs])
        known = np.isfinite(output)
        action, output = action[known], output[known]
        power = float(np.sqrt((action @ action) * (output @ output)))
        if power == 0:
            raise ValueError("input or output does not vary, so there is no reaction")
        correlations.append(float(action @ output) / power)
        thresholds.append(level / float(np.sqrt(len(action))))
    for lag, (value, threshold) in enumerate(zip(correlations, thresholds, strict=True)):
        if abs(value) > threshold:
            period = training.recordings[0].sample_time
            return DeadTime(
                first_lag=lag,
                # A held action without dead time changes the next sample first.
                low=max(0, lag - 1) * period,
                high=max(1, lag) * period,
                correlations=tuple(correlations),
                threshold=threshold,
            )
    raise ValueError(f"no reaction of the output within {max_lag} samples")


def _require_white(actions: list[Vector], *, max_lag: int, significance: float) -> None:
    """Reject an input whose own correlation would look like an early reaction."""
    level = float(norm.isf(significance / (2 * max_lag)))
    power = sum(float(u @ u) for u in actions)
    for lag in range(1, max_lag + 1):
        value = sum(float(u[lag:] @ u[:-lag]) for u in actions)
        count = sum(len(u) - lag for u in actions)
        if abs(value) * np.sqrt(count) > level * power:
            raise ValueError(
                f"the filtered input still depends on its value {lag} samples earlier, "
                "so prewhitening_order does not fit this input"
            )


def _whitened(recording: Recording, order: int) -> tuple[Vector, Vector]:
    """Filter input and output. An output that needs an unusable sample is NaN."""
    usable = recording.usable
    action = recording.input - recording.input.mean()
    output = np.where(usable, recording.output, np.nan) - recording.output[usable].mean()
    if order == 0:
        return action, output
    past = _lagged(action[:-1], order)
    weights = np.linalg.lstsq(past, action[order:], rcond=None)[0]
    filtered: Vector = output[order:] - _lagged(output[:-1], order) @ weights
    return action[order:] - past @ weights, filtered


def _lagged(values: Vector, order: int) -> Matrix:
    """Return one row of consecutive values per sample."""
    return sliding_window_view(values, order)
