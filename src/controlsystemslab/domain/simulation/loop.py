"""Simulation loop for plants with a continuous derivative or a discrete step."""

from collections.abc import Callable
from dataclasses import dataclass
from math import inf, isclose

import numpy as np
from numpy.typing import ArrayLike

from controlsystemslab.domain.arrays import Matrix, Vector, checked_array, checked_covariance
from controlsystemslab.domain.plants.plant import ContinuousPlant, DiscretePlant, SampledNoise
from controlsystemslab.domain.simulation.integrators import Integrator

type Policy = Callable[[int, Vector], Vector]


@dataclass(frozen=True)
class Integration:
    """How a continuous plant is integrated between two controller samples.

    Attributes:
        method: Integrator for one step.
        step: Integrator step. The sample time must be a multiple of it.
    """

    method: Integrator
    step: float


@dataclass(frozen=True, eq=False)
class Limits:
    """Lower and upper limit of each actuator."""

    low: ArrayLike
    high: ArrayLike


@dataclass(frozen=True, eq=False)
class Trajectory:
    """Record of one run.

    The states are reference values for the scorer. A controller never gets them.

    Attributes:
        times: Time of each state, one more than the number of steps.
        states: State at each time.
        measurements: Measurement the controller got in each step.
        requested: Action the controller asked for in each step.
        executed: Requested action after the actuator limits.
    """

    times: Vector
    states: Matrix
    measurements: Matrix
    requested: Matrix
    executed: Matrix


def simulate(  # noqa: PLR0913, all options are keywords
    plant: ContinuousPlant | DiscretePlant,
    policy: Policy,
    *,
    initial_state: ArrayLike,
    sample_time: float,
    steps: int,
    integration: Integration | None = None,
    limits: Limits | None = None,
    noise: SampledNoise | None = None,
    seed: int | None = None,
) -> Trajectory:
    """Run a controller on a plant.

    Each step measures the plant, asks the controller, applies the limits and
    advances the plant with the executed action held constant. The measurement
    is taken before the action changes, so a feedthrough shows the previous
    action, which is zero at the start.

    Args:
        plant: Plant with a derivative or a step.
        policy: Controller that gets the number of the step and the measurement.
        initial_state: State at time zero.
        sample_time: Time between two decisions of the controller.
        steps: Number of decisions.
        integration: Integrator, required for a continuous plant only.
        limits: Actuator limits.
        noise: Covariances per sample.
        seed: Seed of the noise, required together with noise.

    Returns:
        The states, measurements and actions of the run.

    Raises:
        ValueError: If the configuration is inconsistent or the controller
            returns an action with a wrong shape or a value that is not finite.
        FloatingPointError: If the state stops being finite, for example
            because the integrator step is too long.
    """
    if not 0 < sample_time < inf:
        raise ValueError(f"sample_time must be positive and finite, got {sample_time}")
    if steps < 1:
        raise ValueError(f"steps must be at least 1, got {steps}")
    if (noise is None) != (seed is None):
        raise ValueError("noise and seed must be given together")
    advance = sample_step(plant, sample_time, integration)
    size = (plant.input_size,)
    low, high = checked_limits(limits, size)
    state = checked_array("initial_state", initial_state, (plant.state_size,))
    executed = np.zeros(size)
    outputs = len(plant.output(state, executed))
    process, disturbance = _noise_samples(noise, seed, steps, plant.state_size, outputs)

    states = [state]
    measurements, requests, actions = [], [], []
    for k in range(steps):
        measurement = plant.output(state, executed) + disturbance[k]
        # The controller gets a copy, so it cannot change the record.
        requested = checked_array("action", policy(k, measurement.copy()), size)
        executed = np.clip(requested, low, high)
        with np.errstate(over="ignore", invalid="ignore"):
            state = advance(state, executed) + process[k]
        if not np.isfinite(state).all():
            raise FloatingPointError(f"the state is not finite after step {k}")
        states.append(state)
        measurements.append(measurement)
        requests.append(requested)
        actions.append(executed)
    return Trajectory(
        times=np.arange(steps + 1) * sample_time,
        states=np.array(states),
        measurements=np.array(measurements),
        requested=np.array(requests),
        executed=np.array(actions),
    )


def sample_step(
    plant: ContinuousPlant | DiscretePlant, sample_time: float, integration: Integration | None
) -> Callable[[Vector, Vector], Vector]:
    """Return the function that advances the plant by one sample.

    Raises:
        ValueError: If the sample time or the integration does not fit the plant.
    """
    if isinstance(plant, DiscretePlant):
        if integration is not None:
            raise ValueError("integration has no effect on a discrete plant")
        if not isclose(plant.sample_time, sample_time):
            raise ValueError(f"sample_time {sample_time} differs from {plant.sample_time}")
        return plant.step
    if integration is None:
        raise ValueError("integration is required for a continuous plant")
    if not 0 < integration.step < inf:
        raise ValueError(f"the integration step must be positive, got {integration.step}")
    count = round(sample_time / integration.step)
    if count < 1 or not isclose(count * integration.step, sample_time):
        raise ValueError(f"sample_time {sample_time} is no multiple of {integration.step}")
    step = sample_time / count

    def advance(state: Vector, action: Vector) -> Vector:
        for _ in range(count):
            state = integration.method(plant.derivative, state, action, step)
        return state

    return advance


def checked_limits(limits: Limits | None, size: tuple[int]) -> tuple[Vector, Vector]:
    """Return both limits per actuator. Without limits they are infinite.

    Raises:
        ValueError: If a size is wrong or a lower limit is above the upper one.
    """
    if limits is None:
        return np.full(size, -inf), np.full(size, inf)
    low = checked_array("limits", limits.low, size)
    high = checked_array("limits", limits.high, size)
    if (low > high).any():
        raise ValueError("limits have a lower value above the upper value")
    return low, high


def _noise_samples(
    noise: SampledNoise | None, seed: int | None, steps: int, states: int, outputs: int
) -> tuple[Matrix, Matrix]:
    """Draw process and measurement noise from separate streams of one seed."""
    if noise is None:
        return np.zeros((steps, states)), np.zeros((steps, outputs))
    streams = np.random.SeedSequence(seed).spawn(2)
    covariances = (
        checked_covariance("process", noise.process, states),
        checked_covariance("measurement", noise.measurement, outputs),
    )
    process, measurement = (
        # A covariance may be singular, which rules out the Cholesky method.
        np.random.default_rng(stream).multivariate_normal(
            np.zeros(len(covariance)), covariance, size=steps, method="eigh"
        )
        for stream, covariance in zip(streams, covariances, strict=True)
    )
    return process, measurement
