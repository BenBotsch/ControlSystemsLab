"""Normal noise that depends only on a seed and a key."""

import numpy as np

from controlsystemslab.domain.arrays import Matrix, Vector


def normal_noise(covariance: Matrix, *, seed: int, key: tuple[int, ...]) -> Vector:
    """Draw one vector of normal noise with the mean zero.

    Args:
        covariance: Checked covariance of the noise.
        seed: Seed of the source.
        key: Numbers that name the draw. Different keys give independent values, so
            sources with the same seed need keys of a different form.
    """
    stream = np.random.SeedSequence(seed, spawn_key=key)
    # A covariance may be singular, which rules out the Cholesky method.
    result: Vector = np.random.default_rng(stream).multivariate_normal(
        np.zeros(len(covariance)), covariance, method="eigh"
    )
    return result
