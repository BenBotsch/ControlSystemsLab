"""Checks shared by the data objects of the domain."""

import re
from datetime import timedelta
from math import isclose, isfinite

import numpy as np
from bb_contracts import Quantity
from numpy.typing import ArrayLike

from controlsystemslab.domain.arrays import Vector, checked_array

_NAME = re.compile(r"[A-Za-z0-9]+(?:[._-][A-Za-z0-9]+)*")
_MICROSECONDS = 1_000_000


def checked_name(field: str, value: str) -> str:
    """Return a name of letters and digits, separated by single `.`, `_` or `-`.

    Raises:
        ValueError: If the name is empty or has another form.
    """
    if not isinstance(value, str) or not _NAME.fullmatch(value):
        raise ValueError(f"{field} is no valid name: {value!r}")
    return value


def checked_count(field: str, value: int) -> int:
    """Return an integer that is not negative.

    Raises:
        ValueError: If the value has another type or is negative.
    """
    if type(value) is not int or value < 0:
        raise ValueError(f"{field} must be an integer that is not negative, got {value!r}")
    return value


def checked_units(units: tuple[str, ...]) -> tuple[str, ...]:
    """Return at least one unit in the form that ResearchKit accepts.

    Raises:
        ValueError: If there is no unit or a unit is malformed.
    """
    if not units:
        raise ValueError("units must name at least one unit")
    return tuple(Quantity(0.0, unit).unit for unit in units)


def checked_vector(field: str, value: ArrayLike) -> Vector:
    """Return a read-only copy of a finite vector with at least one value.

    Raises:
        ValueError: If the value is empty, no vector or not finite.
    """
    if not np.size(value):
        raise ValueError(f"{field} must have at least one value")
    return checked_array(field, value, (np.size(value),))


def exact_duration(field: str, seconds: float) -> timedelta:
    """Convert seconds that are a whole number of microseconds.

    Timestamps have this precision. A rounded sample time would move a measurement
    to the wrong side of a decision after some steps.

    Raises:
        ValueError: If the value is negative, not finite, too long or finer than a
            microsecond.
    """
    if not isfinite(seconds) or seconds < 0:
        raise ValueError(f"{field} must be finite and not negative, got {seconds}")
    count = round(seconds * _MICROSECONDS)
    if not isclose(count, seconds * _MICROSECONDS, rel_tol=1e-12):
        raise ValueError(f"{field} must be a whole number of microseconds, got {seconds}")
    try:
        return timedelta(microseconds=count)
    except OverflowError as error:
        raise ValueError(f"{field} is too long, got {seconds}") from error
