"""What the simulation loop needs from a plant.

A plant implements a continuous derivative or a discrete step. It needs no base class.
"""

from dataclasses import dataclass
from typing import Protocol, runtime_checkable

from controlsystemslab.domain.arrays import Matrix, Vector


class Plant(Protocol):
    """Common part of both kinds of plants."""

    @property
    def state_size(self) -> int:
        """Number of states."""

    @property
    def input_size(self) -> int:
        """Number of actuator values."""

    def output(self, state: Vector, action: Vector) -> Vector:
        """Return the output without measurement noise."""


@runtime_checkable
class ContinuousPlant(Plant, Protocol):
    """Plant that needs an integrator."""

    def derivative(self, state: Vector, action: Vector) -> Vector:
        """Return the time derivative of the state."""


@runtime_checkable
class DiscretePlant(Plant, Protocol):
    """Plant with a fixed sample time."""

    @property
    def sample_time(self) -> float:
        """Time that one step covers."""

    def step(self, state: Vector, action: Vector) -> Vector:
        """Return the state after one sample with the action held constant."""


@dataclass(frozen=True, eq=False)
class SampledNoise:
    """Covariances of independent normal noise per sample.

    Attributes:
        process: Covariance of the noise added to the state at the end of a sample.
        measurement: Covariance of the noise added to the output at each measurement.
    """

    process: Matrix
    measurement: Matrix
