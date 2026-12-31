"""Records of controller steps and of the safety monitor."""

from dataclasses import dataclass
from enum import StrEnum
from math import inf

import numpy as np
from bb_contracts import Quantity, Timestamp

from controlsystemslab.domain.arrays import Vector, checked_array
from controlsystemslab.domain.checks import checked_count, checked_name, checked_vector


class ControllerMode(StrEnum):
    """Who determines the action."""

    AUTOMATIC = "automatic"
    MANUAL = "manual"
    FALLBACK = "fallback"


@dataclass(frozen=True, eq=False)
class ControllerState:
    """Everything a controller carries from one step to the next.

    A field that does not apply to the controller is None and never zero.

    Attributes:
        mode: Who determines the action.
        integral: State of the integrators.
        last_valid: Last measured values that were valid.
        solver_revision: Version of the solver that produced the warm start.
        warm_start: Start values for the next solution.
    """

    mode: ControllerMode
    integral: Vector | None = None
    last_valid: Vector | None = None
    solver_revision: str | None = None
    warm_start: Vector | None = None

    def __post_init__(self) -> None:
        for field in ("integral", "last_valid", "warm_start"):
            value = getattr(self, field)
            if value is not None:
                object.__setattr__(self, field, checked_vector(field, value))
        if self.solver_revision is not None:
            checked_name("solver_revision", self.solver_revision)


class ActionStatus(StrEnum):
    """Relation between the requested and the executed action."""

    UNCHANGED = "unchanged"
    LIMITED = "limited"
    SUBSTITUTED = "substituted"


@dataclass(frozen=True, eq=False)
class Action:
    """Requested action next to the executed one.

    Attributes:
        requested: Action the controller asked for, None if it gave no result.
        executed: Action after limits and fallback.
    """

    requested: Vector | None
    executed: Vector

    def __post_init__(self) -> None:
        executed = checked_vector("executed", self.executed)
        object.__setattr__(self, "executed", executed)
        if self.requested is not None:
            requested = checked_array("requested", self.requested, executed.shape)
            object.__setattr__(self, "requested", requested)

    @property
    def status(self) -> ActionStatus:
        """Relation between both actions. It is derived, so it cannot contradict them."""
        if self.requested is None:
            return ActionStatus.SUBSTITUTED
        if np.array_equal(self.requested, self.executed):
            return ActionStatus.UNCHANGED
        return ActionStatus.LIMITED


@dataclass(frozen=True, eq=False)
class StepTrace:
    """Record of one decision.

    It contains the estimate and not the reference state, which belongs to the scorer.

    Attributes:
        tick: Number of the sample.
        decided_at: Time of the decision.
        reference: Set point.
        estimate: Estimated state, None without an observer.
        action: Requested and executed action.
        duration: Compute time of the decision in seconds, None if it was not measured.
        error_reason: Why the step failed, None if it succeeded.
    """

    tick: int
    decided_at: Timestamp
    reference: Vector
    estimate: Vector | None
    action: Action
    duration: float | None
    error_reason: str | None = None

    def __post_init__(self) -> None:
        checked_count("tick", self.tick)
        object.__setattr__(self, "reference", checked_vector("reference", self.reference))
        if self.estimate is not None:
            object.__setattr__(self, "estimate", checked_vector("estimate", self.estimate))
        if self.duration is not None and not 0 <= self.duration < inf:
            raise ValueError(f"duration must be finite and not negative, got {self.duration}")
        if self.error_reason is not None:
            checked_name("error_reason", self.error_reason)
        elif self.action.requested is None:
            raise ValueError("error_reason is required if the controller gave no result")


@dataclass(frozen=True)
class SafetyReport:
    """Result of one invariant over a run.

    Attributes:
        invariant: Name of the invariant.
        smallest_margin: Smallest distance to the limit. It is negative after a violation.
        first_violation: Tick of the first violation.
        fallback: Tick at which the fallback took over, also without a violation.
        restart: Tick at which the controller took over again.
    """

    invariant: str
    smallest_margin: Quantity
    first_violation: int | None = None
    fallback: int | None = None
    restart: int | None = None

    def __post_init__(self) -> None:
        checked_name("invariant", self.invariant)
        for field in ("first_violation", "fallback", "restart"):
            value = getattr(self, field)
            if value is not None:
                checked_count(field, value)
        if (self.smallest_margin.value < 0) != self.violated:
            raise ValueError("a violation must be named exactly if the smallest margin is negative")
        if self.restart is not None and (self.fallback is None or self.restart <= self.fallback):
            raise ValueError("a restart must follow a fallback")

    @property
    def violated(self) -> bool:
        """Whether the invariant was violated."""
        return self.first_violation is not None
