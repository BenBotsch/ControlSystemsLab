"""Clock for simulation and replay."""

from bb_contracts import Timestamp

from controlsystemslab.domain.checks import exact_duration


class SimulatedClock:
    """Clock that moves only when the loop advances it.

    It never reads the time of the computer, so every run sees the same times.
    """

    def __init__(self, start: Timestamp, *, sample_time: float) -> None:
        """Set the clock to tick zero.

        Raises:
            ValueError: If the sample time is not positive or not a whole number of
                microseconds.
        """
        self._start = start
        self._period = exact_duration("sample_time", sample_time)
        if not self._period:
            raise ValueError(f"sample_time must be positive, got {sample_time}")
        self._tick = 0

    @property
    def tick(self) -> int:
        """Number of the current sample."""
        return self._tick

    def advance(self) -> None:
        """Move to the next sample."""
        self._tick += 1

    def now(self) -> Timestamp:
        """Return the time of the current sample."""
        return Timestamp(self._start.moment + self._tick * self._period)

    def available_at(self, delay: float) -> Timestamp:
        """Return the time of the current sample plus the delay.

        Raises:
            ValueError: If the delay is negative or not a whole number of microseconds.
        """
        return Timestamp(self.now().moment + exact_duration("delay", delay))
