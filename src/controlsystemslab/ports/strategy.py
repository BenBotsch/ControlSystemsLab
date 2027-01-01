"""Strategies and what they may know before a run."""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Protocol

from controlsystemslab.domain.arrays import Vector, checked_array
from controlsystemslab.domain.checks import checked_units, exact_duration
from controlsystemslab.domain.simulation.roles import Controller


@dataclass(frozen=True, eq=False)
class StrategyTask:
    """Facts about the loop that every strategy of a comparison gets.

    The case, its group, its plant, its disturbances and its later set points are
    missing on purpose. A strategy that needs a model gets it as a parameter, so the
    model is visible in the configuration and may differ from the plant.

    Attributes:
        sample_time: Seconds between two decisions.
        output_units: Unit of each measured output.
        action_units: Unit of each actuator.
        low: Lower limit of each actuator.
        high: Upper limit of each actuator.
    """

    sample_time: float
    output_units: tuple[str, ...]
    action_units: tuple[str, ...]
    low: Vector
    high: Vector

    def __post_init__(self) -> None:
        if not exact_duration("sample_time", self.sample_time):
            raise ValueError("sample_time must be positive")
        checked_units(self.output_units)
        size = (len(checked_units(self.action_units)),)
        for field in ("low", "high"):
            object.__setattr__(self, field, checked_array(field, getattr(self, field), size))
        if (self.low > self.high).any():
            raise ValueError("a lower limit is above the upper limit")


class StrategyFactory(Protocol):
    """Creates a strategy for one task."""

    def __call__(self, task: StrategyTask, params: Mapping[str, object]) -> Controller:
        """Return a new strategy.

        Args:
            task: Facts about the loop.
            params: Resolved parameters. A strategy has no hidden defaults.

        Raises:
            ValueError: If a parameter is missing, unknown or malformed or the
                strategy does not support the task.
        """
