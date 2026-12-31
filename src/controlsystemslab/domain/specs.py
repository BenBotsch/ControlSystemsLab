"""Descriptions of plants and disturbances before a run."""

from dataclasses import dataclass
from enum import StrEnum
from math import inf, isnan

import numpy as np
from bb_contracts import Quantity

from controlsystemslab.domain.arrays import Vector
from controlsystemslab.domain.checks import checked_count, checked_name


class IntegratorKind(StrEnum):
    """How a plant advances by one sample."""

    EXACT = "exact"
    EULER = "euler"
    RK4 = "rk4"


@dataclass(frozen=True)
class StateSpec:
    """Name and start value of a state, whose unit is that of the start value."""

    name: str
    start: Quantity

    def __post_init__(self) -> None:
        checked_name("state name", self.name)


@dataclass(frozen=True)
class ParameterSpec:
    """Value of a parameter and the permitted range in the same unit."""

    name: str
    value: Quantity
    low: float = -inf
    high: float = inf

    def __post_init__(self) -> None:
        checked_name("parameter name", self.name)
        if not self.low <= self.value.value <= self.high:
            raise ValueError(f"{self.name} must be in [{self.low}, {self.high}], got {self.value}")


@dataclass(frozen=True)
class PlantSpec:
    """Checked description of a plant.

    Attributes:
        kind: Name of the model, for example `pt1`.
        states: States in the order of the state vector.
        parameters: Parameters of the model.
        integrator: How the plant advances by one sample.
    """

    kind: str
    states: tuple[StateSpec, ...]
    parameters: tuple[ParameterSpec, ...]
    integrator: IntegratorKind

    def __post_init__(self) -> None:
        checked_name("kind", self.kind)
        if not self.states:
            raise ValueError("states must not be empty")
        for field, items in (("states", self.states), ("parameters", self.parameters)):
            if len({item.name for item in items}) != len(items):
                raise ValueError(f"{field} must have different names")

    @property
    def initial_state(self) -> Vector:
        """Start values in the order of the states."""
        return np.array([state.start.value for state in self.states])

    def parameter(self, name: str, *, unit: str) -> float:
        """Return a parameter for a reader that expects a certain unit.

        Raises:
            ValueError: If the parameter does not exist or has another unit.
        """
        for parameter in self.parameters:
            if parameter.name == name:
                if parameter.value.unit != unit:
                    raise ValueError(f"{name} has the unit {parameter.value.unit}, expected {unit}")
                return parameter.value.value
        raise ValueError(f"the plant {self.kind} has no parameter {name}")


class DisturbanceKind(StrEnum):
    """Course of a disturbance while it is active."""

    STEP = "step"
    NOISE = "noise"


@dataclass(frozen=True)
class DisturbanceSpec:
    """Disturbance of one channel during a part of the run.

    Attributes:
        kind: Course of the disturbance.
        channel: Name of the affected signal.
        intensity: Height of a step or standard deviation of a noise.
        start: Seconds from the start of the run to the first effect.
        end: Seconds from the start of the run to the end, which is not included.
        seed: Seed of the noise, required for noise only.
    """

    kind: DisturbanceKind
    channel: str
    intensity: Quantity
    start: float
    end: float = inf
    seed: int | None = None

    def __post_init__(self) -> None:
        checked_name("channel", self.channel)
        if not 0 <= self.start < inf:
            raise ValueError(f"start must be finite and not negative, got {self.start}")
        if isnan(self.end) or self.end <= self.start:
            raise ValueError(f"end must be after the start {self.start}, got {self.end}")
        random = self.kind is DisturbanceKind.NOISE
        if random != (self.seed is not None):
            raise ValueError("a seed is required for noise and not permitted otherwise")
        if self.seed is not None:
            checked_count("seed", self.seed)
        if random and self.intensity.value < 0:
            raise ValueError("the intensity of noise must not be negative")

    def is_active(self, seconds: float) -> bool:
        """Return whether the disturbance acts at a time since the start of the run."""
        return self.start <= seconds < self.end
