"""Metrics of recorded responses.

Invalid input is a ValueError. A valid run in which a metric has no value raises
UndefinedMetricError instead, so nobody takes a missing value for a zero.
"""

from math import atan2, hypot, inf, isclose, isfinite, pi

import numpy as np
from numpy.typing import ArrayLike

from controlsystemslab.domain.arrays import Vector, checked_array
from controlsystemslab.domain.checks import checked_name, checked_vector

# An oscillation below this share of the largest value is rounding error.
_NO_OSCILLATION = 1e-9


class UndefinedMetricError(Exception):
    """A metric has no value for a valid run. This is a result and no technical error."""

    def __init__(self, reason: str) -> None:
        """Store the reason, a name such as `not_settled`."""
        super().__init__(checked_name("reason", reason))
        self.reason = reason


def integral_absolute_error(error: ArrayLike, *, sample_time: float) -> float:
    """Return the sum of |e_k| dt, which weights all errors alike.

    Raises:
        ValueError: If the error or the sample time is invalid.
    """
    values = checked_vector("error", error)
    return _integral(np.abs(values), sample_time)


def integral_squared_error(error: ArrayLike, *, sample_time: float) -> float:
    """Return the sum of e_k^2 dt, which weights large errors more.

    The result is infinite if a square is too large for a number.

    Raises:
        ValueError: If the error or the sample time is invalid.
    """
    return _integral_of_squares(checked_vector("error", error), sample_time)


def integral_time_absolute_error(error: ArrayLike, *, sample_time: float) -> float:
    """Return the sum of t_k |e_k| dt with the time since the first sample.

    Raises:
        ValueError: If the error or the sample time is invalid.
    """
    values = checked_vector("error", error)
    times = np.arange(len(values)) * _checked_sample_time(sample_time)
    with np.errstate(over="ignore"):
        return _integral(times * np.abs(values), sample_time)


def control_effort(action: ArrayLike, *, sample_time: float) -> float:
    """Return the sum of u_k^2 dt. This is an effort and no energy in physical units.

    Raises:
        ValueError: If the action or the sample time is invalid.
    """
    return _integral_of_squares(checked_vector("action", action), sample_time)


def rise_time(response: ArrayLike, *, start: float, target: float, sample_time: float) -> float:
    """Return the time from 10 to 90 percent of the way from start to target.

    The first passage of each level counts. It is interpolated linearly between
    the samples.

    Raises:
        ValueError: If a value is invalid.
        UndefinedMetricError: With `no_step` if start and target are equal, or with
            `level_not_reached`.
    """
    values = checked_vector("response", response)
    _checked_sample_time(sample_time)
    for name, value in (("start", start), ("target", target)):
        if not isfinite(value):
            raise ValueError(f"{name} must be finite, got {value}")
    if start == target:
        raise UndefinedMetricError("no_step")
    share = (values - start) / (target - start)
    return (_first_passage(share, 0.9) - _first_passage(share, 0.1)) * sample_time


def settling_time(error: ArrayLike, *, sample_time: float, band: float, hold: float) -> float:
    """Return the time after which the error stays within the band.

    An earlier entry does not count if the error leaves the band again.

    Args:
        error: Error at each sample.
        sample_time: Seconds between two samples.
        band: Largest permitted absolute error, which is still inside.
        hold: Seconds the error has to stay inside at the end of the record.

    Raises:
        ValueError: If a value is invalid or the hold time is no multiple of the sample
            time or longer than the record.
        UndefinedMetricError: With `not_settled`.
    """
    values = checked_vector("error", error)
    needed = checked_window("hold", hold, sample_time=sample_time, samples=len(values))
    outside = np.flatnonzero(np.abs(values) > _checked_band(band))
    first = int(outside[-1]) + 1 if outside.size else 0
    if first + needed >= len(values):
        raise UndefinedMetricError("not_settled")
    return first * sample_time


def steady_state_error(
    error: ArrayLike, *, sample_time: float, band: float, window: float
) -> float:
    """Return the absolute value of the mean error at the end of the record.

    Args:
        error: Error at each sample.
        sample_time: Seconds between two samples.
        band: The error may vary by twice this value within the window.
        window: Seconds at the end that are averaged, including both ends.

    Raises:
        ValueError: If a value is invalid or the window is no multiple of the sample
            time or longer than the record.
        UndefinedMetricError: With `not_steady` if the error still varies more.
    """
    values = checked_vector("error", error)
    count = checked_window("window", window, sample_time=sample_time, samples=len(values))
    last = values[-count - 1 :]
    if np.ptp(last) > 2 * _checked_band(band):
        raise UndefinedMetricError("not_steady")
    return abs(float(last.mean()))


def checked_window(field: str, seconds: float, *, sample_time: float, samples: int) -> int:
    """Return the number of sample intervals in a time span of a record.

    Raises:
        ValueError: If the span is not positive, no multiple of the sample time or
            longer than the record.
    """
    _checked_sample_time(sample_time)
    if not 0 < seconds < inf:
        raise ValueError(f"{field} must be positive and finite, got {seconds}")
    count = round(seconds / sample_time)
    if count < 1 or not isclose(count * sample_time, seconds):
        raise ValueError(f"{field} must be a multiple of {sample_time}, got {seconds}")
    if count >= samples:
        raise ValueError(f"{field} is longer than the record, got {seconds}")
    return count


def overshoot(response: ArrayLike, *, final_value: float) -> float:
    """Return how far a response from zero exceeds its final value.

    The result is a share of the final value, so 0.2 means 20 percent, and zero
    if the response never exceeds it. The peak is taken from the samples and may
    lie slightly below the peak of the continuous signal.

    Raises:
        ValueError: If the response is empty or not finite or the final value is
            zero or not finite.
    """
    values = checked_array("response", response, (np.size(response),))
    if not values.size:
        raise ValueError("response must have at least one value")
    if not isfinite(final_value) or final_value == 0:
        raise ValueError(f"final_value must be finite and not zero, got {final_value}")
    return max(float((values / final_value).max()) - 1.0, 0.0)


def phase_lag(response: ArrayLike, *, times: ArrayLike, angular_frequency: float) -> float:
    """Return the lag of a settled response behind sin(angular_frequency * t).

    A sine, a cosine and an offset are fitted by least squares. The caller removes
    the transient first, because the fit would take it for a part of the lag.

    Returns:
        The lag in radians from zero up to a full turn. Whole turns cannot be
        seen in a settled oscillation.

    Raises:
        ValueError: If the values are invalid, cover less than one period or
            contain no oscillation.
    """
    if not 0 < angular_frequency < inf:
        raise ValueError(f"angular_frequency must be positive and finite, got {angular_frequency}")
    count = np.size(times)
    t = checked_array("times", times, (count,))
    values = checked_array("response", response, (count,))
    if not count or np.ptp(t) * angular_frequency < 2 * pi:
        raise ValueError("times must cover at least one period")
    angle = angular_frequency * t
    basis = np.column_stack([np.sin(angle), np.cos(angle), np.ones(count)])
    (sine, cosine, _), _, rank, _ = np.linalg.lstsq(basis, values)
    if rank < 3:
        raise ValueError("times are too sparse to separate the oscillation from its offset")
    if hypot(sine, cosine) <= _NO_OSCILLATION * np.abs(values).max():
        raise ValueError("response contains no oscillation at this frequency")
    return atan2(-cosine, sine) % (2 * pi)


def _integral(values: Vector, sample_time: float) -> float:
    with np.errstate(over="ignore"):
        return float(values.sum() * _checked_sample_time(sample_time))


def _integral_of_squares(values: Vector, sample_time: float) -> float:
    with np.errstate(over="ignore"):
        return _integral(np.square(values), sample_time)


def _first_passage(share: Vector, level: float) -> float:
    """Return the first passage of a level from below as a number of samples."""
    reached = np.flatnonzero(share >= level)
    if not reached.size:
        raise UndefinedMetricError("level_not_reached")
    index = int(reached[0])
    if index == 0:
        return 0.0
    before, after = share[index - 1], share[index]
    return float(index - 1 + (level - before) / (after - before))


def _checked_sample_time(sample_time: float) -> float:
    if not 0 < sample_time < inf:
        raise ValueError(f"sample_time must be positive and finite, got {sample_time}")
    return sample_time


def _checked_band(band: float) -> float:
    if not 0 < band < inf:
        raise ValueError(f"band must be positive and finite, got {band}")
    return band
