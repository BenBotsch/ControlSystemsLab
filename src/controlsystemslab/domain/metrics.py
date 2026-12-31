"""Metrics of recorded responses."""

from math import atan2, hypot, inf, isfinite, pi

import numpy as np
from numpy.typing import ArrayLike

from controlsystemslab.domain.arrays import checked_array

# An oscillation below this share of the largest value is rounding error.
_NO_OSCILLATION = 1e-9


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
