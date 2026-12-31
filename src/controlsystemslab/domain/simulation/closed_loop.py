"""Closed loop of plant, measurement, observer, controller and limits.

`simulate` is the short form for numerical studies of a plant. This loop adds the
times, the delay, the fallback and the record that a comparison of controllers needs.
"""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import timedelta

import numpy as np
from bb_contracts import Timestamp
from numpy.typing import ArrayLike

from controlsystemslab.domain.arrays import Matrix, Vector, checked_array, checked_covariance
from controlsystemslab.domain.checks import (
    checked_count,
    checked_units,
    checked_vector,
    exact_duration,
)
from controlsystemslab.domain.measurements import MeasurementModel, MeasurementQueue
from controlsystemslab.domain.noise import normal_noise
from controlsystemslab.domain.plants.plant import ContinuousPlant, DiscretePlant
from controlsystemslab.domain.records import Action, StepTrace
from controlsystemslab.domain.simulation.loop import (
    Integration,
    Limits,
    checked_limits,
    sample_step,
)
from controlsystemslab.domain.simulation.roles import (
    Controller,
    Information,
    NoActionError,
    Observer,
)
from controlsystemslab.domain.specs import DisturbanceKind, DisturbanceSpec

# The measurement noise uses the key (tick,), so these sources need a second number.
_PROCESS = 0
_DISTURBANCE = 1


@dataclass(frozen=True, eq=False)
class ProcessNoise:
    """Noise that is added to the state at the end of each sample."""

    covariance: ArrayLike
    seed: int


@dataclass(frozen=True, eq=False)
class LoopSetup:
    """Everything that determines a run apart from its start time.

    Attributes:
        plant: Plant with a derivative or a step.
        initial_state: State at the start.
        sample_time: Seconds between two decisions, a whole number of microseconds.
        set_points: One row per decision, which also fixes the length of the run.
        sensor: Noise and delay of the measurements.
        controller: Strategy that requests the actions.
        action_units: Unit of each actuator.
        limits: Actuator limits.
        fallback: Action within the limits that acts when there is no request.
        observer: Estimator of the state, if the controller needs one.
        integration: Integrator, required for a continuous plant only.
        process_noise: Noise of the state.
        disturbances: Disturbances of the channels `action.N` and `output.N`, counted
            from zero. The first is added to the executed action on its way to the
            plant, the second to the output before it is measured.
    """

    plant: ContinuousPlant | DiscretePlant
    initial_state: ArrayLike
    sample_time: float
    set_points: ArrayLike
    sensor: MeasurementModel
    controller: Controller
    action_units: tuple[str, ...]
    limits: Limits
    fallback: ArrayLike
    observer: Observer | None = None
    integration: Integration | None = None
    process_noise: ProcessNoise | None = None
    disturbances: tuple[DisturbanceSpec, ...] = ()


class ClosedLoop:
    """One run of a setup, advanced step by step.

    The caller supplies the times. Only the scorer may read `state` and `output`.
    """

    def __init__(self, setup: LoopSetup, *, timer: Callable[[], float] | None = None) -> None:
        """Check the setup and reset observer and controller.

        Args:
            setup: Configuration of the run.
            timer: Source of seconds for the compute time of a decision. Without it
                the duration stays unknown.

        Raises:
            ValueError: If the setup is inconsistent.
        """
        self._setup = setup
        self._timer = timer
        plant = setup.plant
        self._period = exact_duration("sample_time", setup.sample_time)
        self._advance = sample_step(plant, setup.sample_time, setup.integration)
        self._set_points = _checked_rows("set_points", setup.set_points)
        self._state = checked_array("initial_state", setup.initial_state, (plant.state_size,))

        size = (plant.input_size,)
        self._executed = checked_array("action", np.zeros(size), size)
        self._plant_input = self._executed
        self._low, self._high = checked_limits(setup.limits, size)
        self._fallback = checked_array("fallback", setup.fallback, size)
        if ((self._fallback < self._low) | (self._fallback > self._high)).any():
            raise ValueError("fallback must be within the limits")

        with np.errstate(over="ignore", invalid="ignore"):
            outputs = len(plant.output(self._state, self._executed))
        if len(setup.sensor.units) != outputs:
            raise ValueError(f"sensor has {len(setup.sensor.units)} units for {outputs} outputs")
        if len(checked_units(setup.action_units)) != plant.input_size:
            raise ValueError(f"action_units must name {plant.input_size} units")
        units = {"action": setup.action_units, "output": setup.sensor.units}
        self._channels = [_channel(spec, units) for spec in setup.disturbances]
        self._process_covariance: Matrix | None = None
        if setup.process_noise is not None:
            checked_count("seed", setup.process_noise.seed)
            self._process_covariance = checked_covariance(
                "process_noise", setup.process_noise.covariance, plant.state_size
            )

        self._queue = MeasurementQueue()
        self._start: Timestamp | None = None
        self._tick = 0
        if setup.observer is not None:
            setup.observer.reset()
        setup.controller.reset()

    @property
    def steps(self) -> int:
        """Number of decisions of the whole run."""
        return len(self._set_points)

    @property
    def state(self) -> Vector:
        """Reference state for the scorer. No controller or observer gets it."""
        return self._state

    @property
    def output(self) -> Vector:
        """Output with its disturbances but without sensor noise, for the scorer.

        A feedthrough shows the previous action, as in the measurement.

        Raises:
            FloatingPointError: If the output is not finite.
        """
        with np.errstate(over="ignore", invalid="ignore"):
            exact = self._setup.plant.output(self._state, self._plant_input)
        if not np.isfinite(exact).all():
            raise FloatingPointError(f"the output is not finite in tick {self._tick}")
        elapsed = (self._tick * self._period).total_seconds()
        return exact + self._disturbance("output", len(exact), elapsed)

    def step(self, now: Timestamp, available_at: Timestamp) -> tuple[Information, StepTrace]:
        """Measure, decide, limit and advance the plant by one sample.

        Args:
            now: Time of the sample.
            available_at: Time at which the measurement of this sample can be read.

        Returns:
            What was known at the decision and the record of the decision.

        Raises:
            ValueError: If the run is over, the clock has another sample time or an
                observer or controller returns a wrong size.
            FloatingPointError: If the state or the output stops being finite.
        """
        tick = self._tick
        if tick >= self.steps:
            raise ValueError(f"there is no set point for tick {tick}")
        elapsed = self._elapsed(now)

        self._queue.add(
            self._setup.sensor.measure(
                self.output, tick=tick, observed_at=now, available_at=available_at
            )
        )
        information = Information(
            tick=tick,
            decided_at=now,
            set_point=self._set_points[tick],
            measurement=self._queue.latest(now),
            previous_action=self._executed,
        )
        trace = self._decide(information)

        self._executed = trace.action.executed
        self._plant_input = self._executed + self._disturbance(
            "action", len(self._executed), elapsed
        )
        self._state = self._next_state()
        self._tick += 1
        return information, trace

    def _elapsed(self, now: Timestamp) -> float:
        """Return the seconds since the start and check the time of the sample."""
        if self._start is None:
            self._start = now
        elapsed: timedelta = now.moment - self._start.moment
        if elapsed != self._tick * self._period:
            raise ValueError(f"the clock is at {elapsed} in tick {self._tick} of {self._period}")
        return elapsed.total_seconds()

    def _decide(self, information: Information) -> StepTrace:
        """Ask observer and controller and apply limits or fallback."""
        observer, controller = self._setup.observer, self._setup.controller
        estimate = requested = reason = None
        started = self._timer() if self._timer else 0.0
        try:
            if observer is not None:
                estimate = _finite("estimate", observer.update(information))
            requested = _finite("action", controller.step(information, estimate))
        except NoActionError as error:
            reason = error.reason
        duration = self._timer() - started if self._timer else None
        if requested is None:
            executed = self._fallback
        else:
            checked_array("action", requested, self._executed.shape)
            executed = np.clip(requested, self._low, self._high)
        return StepTrace(
            tick=information.tick,
            decided_at=information.decided_at,
            reference=information.set_point,
            estimate=estimate,
            action=Action(requested=requested, executed=executed),
            duration=duration,
            error_reason=reason,
        )

    def _disturbance(self, signal: str, size: int, elapsed: float) -> Vector:
        """Return the sum of the active disturbances of a signal."""
        total = np.zeros(size)
        for number, (name, index, spec) in enumerate(self._channels):
            if name != signal or not spec.is_active(elapsed):
                continue
            value = spec.intensity.value
            if spec.kind is DisturbanceKind.NOISE and spec.seed is not None:
                key = (self._tick, _DISTURBANCE, number)
                value *= normal_noise(np.eye(1), seed=spec.seed, key=key)[0]
            total[index] += value
        return total

    def _next_state(self) -> Vector:
        with np.errstate(over="ignore", invalid="ignore"):
            state = self._advance(self._state, self._plant_input)
        noise = self._setup.process_noise
        if noise is not None and self._process_covariance is not None:
            key = (self._tick, _PROCESS)
            state = state + normal_noise(self._process_covariance, seed=noise.seed, key=key)
        if not np.isfinite(state).all():
            raise FloatingPointError(f"the state is not finite after step {self._tick}")
        return checked_array("state", state, self._state.shape)


def _finite(name: str, value: ArrayLike) -> Vector:
    """Return a checked copy. A value that is not finite leads to the fallback."""
    if not np.isfinite(np.asarray(value, dtype=np.float64)).all():
        raise NoActionError(f"{name}_not_finite")
    return checked_vector(name, value)


def _checked_rows(name: str, value: ArrayLike) -> Matrix:
    shape = np.shape(value)
    if len(shape) != 2 or 0 in shape:
        raise ValueError(f"{name} must have one row per decision, got the shape {shape}")
    return checked_array(name, value, shape)


def _channel(
    spec: DisturbanceSpec, units: dict[str, tuple[str, ...]]
) -> tuple[str, int, DisturbanceSpec]:
    """Return the signal and the index that the channel of a disturbance names."""
    channels = {
        f"{signal}.{index}": (signal, index, unit)
        for signal, names in units.items()
        for index, unit in enumerate(names)
    }
    if spec.channel not in channels:
        raise ValueError(f"unknown channel {spec.channel}, expected one of {', '.join(channels)}")
    signal, index, unit = channels[spec.channel]
    if spec.intensity.unit != unit:
        raise ValueError(f"{spec.channel} has the unit {unit}, got {spec.intensity.unit}")
    return signal, index, spec
