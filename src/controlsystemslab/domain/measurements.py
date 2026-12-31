"""Measurements with noise and delay.

A controller gets a measurement from the queue only after it has become available.
"""

from dataclasses import dataclass
from enum import StrEnum

import numpy as np
from bb_contracts import Timestamp
from numpy.typing import ArrayLike

from controlsystemslab.domain.arrays import Matrix, Vector, checked_array, checked_covariance
from controlsystemslab.domain.checks import (
    checked_count,
    checked_name,
    checked_units,
    exact_duration,
)


class Quality(StrEnum):
    """How far a measurement can be trusted. Lateness follows from its two times."""

    VALID = "valid"
    SUSPECT = "suspect"
    MISSING = "missing"


@dataclass(frozen=True, eq=False)
class Measurement:
    """One reading of a sensor.

    Attributes:
        tick: Number of the sample in which the sensor measured.
        observed_at: Time to which the value refers.
        available_at: Earliest time at which a controller may read the value.
        value: Measured values, absent exactly if the quality is `missing`.
        units: Unit of each value.
        covariance: Covariance of the noise. None means that it is unknown.
        frame_id: Coordinate frame of the values.
        quality: Trust in the values.
    """

    tick: int
    observed_at: Timestamp
    available_at: Timestamp
    value: Vector | None
    units: tuple[str, ...]
    covariance: Matrix | None
    frame_id: str
    quality: Quality

    def __post_init__(self) -> None:
        checked_count("tick", self.tick)
        checked_name("frame_id", self.frame_id)
        if self.available_at.moment < self.observed_at.moment:
            raise ValueError("available_at must not be before observed_at")
        units = checked_units(self.units)
        object.__setattr__(self, "units", units)
        if (self.value is None) != (self.quality is Quality.MISSING):
            raise ValueError("a value must be absent exactly if the quality is missing")
        if self.value is not None:
            object.__setattr__(self, "value", checked_array("value", self.value, (len(units),)))
        if self.covariance is not None:
            covariance = checked_covariance("covariance", self.covariance, len(units))
            object.__setattr__(self, "covariance", covariance)

    def read(self, *, units: tuple[str, ...]) -> Vector:
        """Return the values for a reader that expects certain units.

        Units are compared and not converted.

        Raises:
            ValueError: If the units differ or the measurement is missing.
        """
        if units != self.units:
            raise ValueError(f"expected the units {units}, the measurement has {self.units}")
        if self.value is None:
            raise ValueError(f"the measurement of tick {self.tick} is missing")
        return self.value


@dataclass(frozen=True, eq=False)
class MeasurementModel:
    """Sensor that adds normal noise and delivers its values late.

    Attributes:
        units: Unit of each output.
        covariance: Covariance of the noise per measurement.
        delay: Seconds between observation and availability.
        frame_id: Coordinate frame of the outputs.
        seed: Seed of the noise.
    """

    units: tuple[str, ...]
    covariance: Matrix
    delay: float
    frame_id: str
    seed: int

    def __post_init__(self) -> None:
        object.__setattr__(self, "units", checked_units(self.units))
        covariance = checked_covariance("covariance", self.covariance, len(self.units))
        object.__setattr__(self, "covariance", covariance)
        exact_duration("delay", self.delay)
        checked_name("frame_id", self.frame_id)
        checked_count("seed", self.seed)

    def measure(
        self, output: ArrayLike, *, tick: int, observed_at: Timestamp, available_at: Timestamp
    ) -> Measurement:
        """Measure an output of the plant.

        The noise depends only on the seed and the tick, so a replay may start at
        any tick. The clock supplies both times.

        Raises:
            ValueError: If the output has a wrong size or the times are inconsistent.
        """
        size = len(self.units)
        exact = checked_array("output", output, (size,))
        stream = np.random.SeedSequence(self.seed, spawn_key=(checked_count("tick", tick),))
        # A covariance may be singular, which rules out the Cholesky method.
        noise = np.random.default_rng(stream).multivariate_normal(
            np.zeros(size), self.covariance, method="eigh"
        )
        return Measurement(
            tick=tick,
            observed_at=observed_at,
            available_at=available_at,
            value=exact + noise,
            units=self.units,
            covariance=self.covariance,
            frame_id=self.frame_id,
            quality=Quality.VALID,
        )


class MeasurementQueue:
    """Holds measurements back until they are available."""

    def __init__(self) -> None:
        self._pending: list[Measurement] = []
        self._newest: Measurement | None = None
        self._now: Timestamp | None = None

    def add(self, measurement: Measurement) -> None:
        """Take a measurement that may become available later."""
        self._pending.append(measurement)

    def latest(self, now: Timestamp) -> Measurement | None:
        """Return the measurement with the latest observation that is available now.

        An older observation that arrives late never replaces a newer one. A missing
        measurement is returned as well, so the reader notices the gap.

        Raises:
            ValueError: If the time is before that of an earlier call.
        """
        if self._now is not None and now.moment < self._now.moment:
            raise ValueError("the time of the queue must not run backwards")
        self._now = now
        waiting = []
        for measurement in self._pending:
            if measurement.available_at.moment > now.moment:
                waiting.append(measurement)
            elif (
                self._newest is None
                or measurement.observed_at.moment >= self._newest.observed_at.moment
            ):
                self._newest = measurement
        self._pending = waiting
        return self._newest
