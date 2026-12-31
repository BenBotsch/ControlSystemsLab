"""Observer and controller as the closed loop sees them.

An implementation needs no base class.
"""

from dataclasses import dataclass
from typing import Protocol

from bb_contracts import Timestamp
from numpy.typing import ArrayLike

from controlsystemslab.domain.arrays import Vector
from controlsystemslab.domain.checks import checked_name, checked_vector
from controlsystemslab.domain.measurements import Measurement


class NoActionError(Exception):
    """An observer or a controller has no result, so the fallback acts."""

    def __init__(self, reason: str) -> None:
        """Keep the reason for the record of the step.

        Raises:
            ValueError: If the reason is no name such as `infeasible`.
        """
        super().__init__(checked_name("reason", reason))
        self.reason = reason


@dataclass(frozen=True, eq=False)
class Information:
    """Everything that is known at the time of a decision.

    The reference state is missing on purpose, because it belongs to the scorer.

    Attributes:
        tick: Number of the sample.
        decided_at: Time of the decision.
        set_point: Current set point. Later ones are not known.
        measurement: Newest measurement that is available, None before the first one.
        previous_action: Executed action of the previous sample, zero at the start.
    """

    tick: int
    decided_at: Timestamp
    set_point: Vector
    measurement: Measurement | None
    previous_action: Vector

    def __post_init__(self) -> None:
        for field in ("set_point", "previous_action"):
            object.__setattr__(self, field, checked_vector(field, getattr(self, field)))


class Observer(Protocol):
    """Estimates the state from the measurements."""

    def reset(self) -> None:
        """Forget everything from an earlier run."""

    def update(self, information: Information) -> ArrayLike:
        """Return the estimated state.

        Raises:
            NoActionError: If there is no estimate.
        """


class Controller(Protocol):
    """Chooses the action."""

    def reset(self) -> None:
        """Forget everything from an earlier run."""

    def step(self, information: Information, estimate: Vector | None) -> ArrayLike:
        """Return the requested action, which may be outside the limits.

        The estimate is None in a loop without an observer.

        Raises:
            NoActionError: If there is no action.
        """
