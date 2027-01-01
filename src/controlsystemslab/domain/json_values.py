"""Checks for values from parsed JSON."""

from collections.abc import Mapping
from math import inf


def object_fields(name: str, data: object, *names: str) -> Mapping[str, object]:
    """Return an object that has exactly the named fields.

    Raises:
        ValueError: If the value is no object or a field is missing or unknown.
    """
    if not isinstance(data, dict) or data.keys() != set(names):
        raise ValueError(f"{name} must be an object with exactly the fields {', '.join(names)}")
    return data


def items(name: str, value: object) -> list[object]:
    """Return a list.

    Raises:
        ValueError: If the value has another type.
    """
    if not isinstance(value, list):
        raise ValueError(f"{name} must be a list, got {value!r}")
    return value


def text(name: str, value: object) -> str:
    """Return a string.

    Raises:
        ValueError: If the value has another type.
    """
    if not isinstance(value, str):
        raise ValueError(f"{name} must be a string, got {value!r}")
    return value


def integer(name: str, value: object) -> int:
    """Return an integer. A number such as 1.0 and a boolean are none.

    Raises:
        ValueError: If the value has another type.
    """
    if type(value) is not int:
        raise ValueError(f"{name} must be an integer, got {value!r}")
    return value


def number(name: str, value: object) -> float:
    """Return a finite number.

    Raises:
        ValueError: If the value is no number, a boolean, too large or not finite.
    """
    if isinstance(value, bool) or not isinstance(value, int | float):
        raise ValueError(f"{name} must be a number, got {value!r}")
    try:
        result = float(value)
    except OverflowError as error:
        raise ValueError(f"{name} is too large") from error
    if not -inf < result < inf:
        raise ValueError(f"{name} must be finite, got {value!r}")
    return result


def bounds(value: object) -> tuple[float, float]:
    """Return the lower and the upper actuator limit.

    Raises:
        ValueError: If there are not two numbers or the lower one is above the upper one.
    """
    if not isinstance(value, list) or len(value) != 2:
        raise ValueError("bounds must be a list of the lower and the upper limit")
    low, high = (number("bounds", bound) for bound in value)
    if low > high:
        raise ValueError(f"bounds have a lower limit {low} above the upper limit {high}")
    return low, high
