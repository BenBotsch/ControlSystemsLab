"""Clock of a run."""

from typing import Protocol, runtime_checkable

from bb_contracts import Timestamp


@runtime_checkable
class Clock(Protocol):
    """Source of all times of a run.

    A run uses one clock. The time of a replay and real time are never mixed.
    """

    def now(self) -> Timestamp:
        """Return the current time of the run."""

    def available_at(self, delay: float) -> Timestamp:
        """Return when a value that is observed now can be read after a delay in seconds."""


@runtime_checkable
class SteppedClock(Clock, Protocol):
    """Clock that a loop moves from sample to sample."""

    def advance(self) -> None:
        """Move to the next sample."""
