"""Linear time-invariant plants and their exact discretisation."""

from dataclasses import dataclass
from math import ceil, inf, log2

import numpy as np
from numpy.typing import ArrayLike
from scipy.linalg import expm

from controlsystemslab.domain.arrays import Matrix, Vector, checked_array, checked_covariance
from controlsystemslab.domain.plants.plant import SampledNoise


@dataclass(frozen=True, eq=False)
class LinearSystem:
    """Continuous plant dx/dt = Ax + Bu + w with the output y = Cx + Du + v.

    Use `linear_system` to create one from checked matrices.

    Attributes:
        a: State matrix.
        b: Input matrix.
        c: Output matrix.
        d: Feedthrough matrix.
        process_noise: Intensity of the white noise w, a covariance per unit of time.
        measurement_noise: Covariance of v per measurement, independent of the sample time.
    """

    a: Matrix
    b: Matrix
    c: Matrix
    d: Matrix
    process_noise: Matrix
    measurement_noise: Matrix

    @property
    def state_size(self) -> int:
        """Number of states."""
        return len(self.b)

    @property
    def input_size(self) -> int:
        """Number of actuator values."""
        return len(self.b.T)

    def derivative(self, state: Vector, action: Vector) -> Vector:
        """Return the time derivative of the state without noise."""
        result: Vector = self.a @ state + self.b @ action
        return result

    def output(self, state: Vector, action: Vector) -> Vector:
        """Return the output without measurement noise."""
        result: Vector = self.c @ state + self.d @ action
        return result


@dataclass(frozen=True, eq=False)
class DiscreteLinearSystem:
    """Discrete plant x' = Ax + Bu with a fixed sample time.

    Attributes:
        a: State matrix of one sample.
        b: Input matrix of one sample.
        c: Output matrix.
        d: Feedthrough matrix.
        process_noise: Covariance of the state noise per sample.
        measurement_noise: Covariance of the output noise per measurement.
        sample_time: Time that one step covers.
    """

    a: Matrix
    b: Matrix
    c: Matrix
    d: Matrix
    process_noise: Matrix
    measurement_noise: Matrix
    sample_time: float

    @property
    def state_size(self) -> int:
        """Number of states."""
        return len(self.b)

    @property
    def input_size(self) -> int:
        """Number of actuator values."""
        return len(self.b.T)

    @property
    def noise(self) -> SampledNoise:
        """Both covariances for the simulation loop."""
        return SampledNoise(self.process_noise, self.measurement_noise)

    def step(self, state: Vector, action: Vector) -> Vector:
        """Return the state after one sample without noise."""
        result: Vector = self.a @ state + self.b @ action
        return result

    def output(self, state: Vector, action: Vector) -> Vector:
        """Return the output without measurement noise."""
        result: Vector = self.c @ state + self.d @ action
        return result


def linear_system(  # noqa: PLR0913, one argument per matrix of the model
    a: ArrayLike,
    b: ArrayLike,
    c: ArrayLike,
    d: ArrayLike | None = None,
    *,
    process_noise: ArrayLike | None = None,
    measurement_noise: ArrayLike | None = None,
) -> LinearSystem:
    """Create a linear plant from checked copies of its matrices.

    A missing feedthrough or noise matrix is zero.

    Raises:
        ValueError: If the dimensions do not fit, a value is not finite or a
            noise matrix is not symmetric and positive semidefinite.
    """
    states = _length("a", a, axis=0)
    inputs = _length("b", b, axis=1)
    outputs = _length("c", c, axis=0)
    return LinearSystem(
        a=checked_array("a", a, (states, states)),
        b=checked_array("b", b, (states, inputs)),
        c=checked_array("c", c, (outputs, states)),
        d=checked_array("d", np.zeros((outputs, inputs)) if d is None else d, (outputs, inputs)),
        process_noise=checked_covariance(
            "process_noise",
            np.zeros((states, states)) if process_noise is None else process_noise,
            states,
        ),
        measurement_noise=checked_covariance(
            "measurement_noise",
            np.zeros((outputs, outputs)) if measurement_noise is None else measurement_noise,
            outputs,
        ),
    )


def discretise(system: LinearSystem, sample_time: float) -> DiscreteLinearSystem:
    """Discretise a plant exactly for an action held constant over the sample.

    The state matrix may be singular, because the input matrix comes from the
    matrix exponential of the joint system and not from an inverse.

    Raises:
        ValueError: If the sample time is not positive and finite.
    """
    if not 0 < sample_time < inf:
        raise ValueError(f"sample_time must be positive and finite, got {sample_time}")
    size = system.state_size
    joint = np.zeros((size + system.input_size,) * 2)
    joint[:size, :size] = system.a
    joint[:size, size:] = system.b
    transition = expm(joint * sample_time)
    return DiscreteLinearSystem(
        a=checked_array("a", transition[:size, :size], system.a.shape),
        b=checked_array("b", transition[:size, size:], system.b.shape),
        c=system.c,
        d=system.d,
        process_noise=_sampled_process_noise(system, sample_time),
        measurement_noise=system.measurement_noise,
        sample_time=sample_time,
    )


def _sampled_process_noise(system: LinearSystem, sample_time: float) -> Matrix:
    """Integrate the noise intensity over one sample.

    The formula of Van Loan contains growing and decaying exponentials and loses
    the slow states of a stiff plant. It is therefore used for a short time only,
    and the result is doubled up to the sample time.
    """
    size = system.state_size
    stiffness = float(np.linalg.norm(system.a, 1)) * sample_time
    doublings = ceil(log2(stiffness)) if stiffness > 1 else 0
    joint = np.zeros((2 * size, 2 * size))
    joint[:size, :size] = -system.a
    joint[:size, size:] = system.process_noise
    joint[size:, size:] = system.a.T
    exponential = expm(joint * (sample_time / 2**doublings))
    transition = exponential[size:, size:].T
    noise = transition @ exponential[:size, size:]
    for _ in range(doublings):
        noise = noise + transition @ noise @ transition.T
        transition = transition @ transition
    return checked_covariance("process_noise", (noise + noise.T) / 2, size)


def _length(name: str, value: ArrayLike, *, axis: int) -> int:
    """Return one dimension of a matrix that must not be empty."""
    shape = np.shape(value)
    if len(shape) != 2 or 0 in shape:
        raise ValueError(f"{name} must be a matrix with at least one row and column, got {shape}")
    return int(shape[axis])
