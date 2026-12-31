"""Checked numeric arrays of the domain."""

import numpy as np
from numpy.typing import ArrayLike, NDArray

type Vector = NDArray[np.float64]
type Matrix = NDArray[np.float64]

# Relative tolerance for rounding errors in a covariance.
_ROUNDING = 1e-10


def checked_array(name: str, value: ArrayLike, shape: tuple[int, ...]) -> NDArray[np.float64]:
    """Return a read-only copy of a finite array with the expected shape.

    Raises:
        ValueError: If the shape differs or a value is not finite.
    """
    array = np.array(value, dtype=np.float64)
    if array.shape != shape:
        raise ValueError(f"{name} has shape {array.shape}, expected {shape}")
    if not np.isfinite(array).all():
        raise ValueError(f"{name} contains a value that is not finite")
    array.flags.writeable = False
    return array


def checked_covariance(name: str, value: ArrayLike, size: int) -> Matrix:
    """Return a read-only copy of a symmetric positive semidefinite matrix.

    Raises:
        ValueError: If the matrix is no covariance of the expected size.
    """
    matrix = checked_array(name, value, (size, size))
    tolerance = _ROUNDING * float(np.abs(matrix).max(initial=0.0))
    if not np.allclose(matrix, matrix.T, rtol=0.0, atol=tolerance):
        raise ValueError(f"{name} is not symmetric")
    if np.linalg.eigvalsh(matrix).min(initial=0.0) < -tolerance:
        raise ValueError(f"{name} is not positive semidefinite")
    return matrix
