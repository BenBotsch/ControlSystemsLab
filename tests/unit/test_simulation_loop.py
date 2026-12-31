"""The simulation loop with plants of both kinds, limits, noise and integrators."""

from dataclasses import dataclass
from itertools import pairwise
from math import nan

import numpy as np
import pytest
from numpy.testing import assert_allclose, assert_array_equal

from controlsystemslab.domain.plants.linear import discretise, linear_system
from controlsystemslab.domain.plants.pt1 import pt1
from controlsystemslab.domain.simulation.convergence import step_halving
from controlsystemslab.domain.simulation.integrators import euler_step, rk4_step
from controlsystemslab.domain.simulation.loop import Integration, Limits, simulate

PLANT = pt1(gain=1.0, tau=2.0)
RK4 = Integration(rk4_step, 0.01)


def constant(value: float):
    return lambda step, measurement: np.array([value])


def proportional(step: int, measurement: np.ndarray) -> np.ndarray:
    return 2.0 * (1.0 - measurement)


def run(plant, policy=proportional, **options):
    options = {"initial_state": [0.0], "sample_time": 0.1, "steps": 50, **options}
    return simulate(plant, policy, **options)


def test_derivative_and_step_plants_run() -> None:
    continuous = run(PLANT, integration=RK4)
    discrete = run(discretise(PLANT, 0.1))

    assert continuous.states.shape == discrete.states.shape == (51, 1)
    assert_allclose(continuous.states, discrete.states, atol=1e-10)
    assert_allclose(continuous.executed, discrete.executed, atol=1e-10)


def test_own_plants_need_no_base_class() -> None:
    @dataclass
    class Decay:
        state_size: int = 1
        input_size: int = 1

        def derivative(self, state, action):
            return -(state**3) + action

        def output(self, state, action):
            return state

    result = run(Decay(), constant(0.0), initial_state=[1.0], integration=RK4)

    assert_allclose(result.states[-1], [1 / np.sqrt(1 + 2 * 5.0)], rtol=1e-8)


def test_controller_sample_time_and_integrator_step_are_separate() -> None:
    seen = []

    def policy(step, measurement):
        seen.append(step)
        return np.array([1.0])

    coarse = run(PLANT, policy, steps=5, integration=Integration(euler_step, 0.1))
    fine = run(PLANT, policy, steps=5, integration=Integration(euler_step, 0.001))

    assert seen == [0, 1, 2, 3, 4] * 2
    assert_array_equal(coarse.times, fine.times)
    exact = 1 - np.exp(-0.5 / 2.0)
    assert abs(fine.states[-1, 0] - exact) < abs(coarse.states[-1, 0] - exact) / 50


@pytest.mark.parametrize(("method", "order"), [(euler_step, 1), (rk4_step, 4)])
def test_step_halving_converges(method, order: int) -> None:
    oscillator = linear_system([[0, 1], [-4, -0.4]], [[0], [4]], [[1, 0]])
    ticks = iter(range(100))

    rows = step_halving(
        oscillator,
        [1.0, 0.0],
        [0.5],
        sample_time=0.1,
        steps=20,
        halvings=4,
        method=method,
        timer=lambda: float(next(ticks)),
    )

    assert [row.integrator_step for row in rows] == [0.1, 0.05, 0.025, 0.0125, 0.00625]
    assert all(after.error < before.error for before, after in pairwise(rows))
    assert rows[0].observed_order is None
    assert rows[-1].observed_order == pytest.approx(order, abs=0.1)
    assert [row.seconds for row in rows] == [1.0] * 5


def test_limits_apply_before_the_step_and_both_actions_are_recorded() -> None:
    result = run(discretise(PLANT, 0.1), constant(5.0), limits=Limits([0.0], [1.2]))

    assert_array_equal(result.requested, np.full((50, 1), 5.0))
    assert_array_equal(result.executed, np.full((50, 1), 1.2))
    assert result.states.max() < 1.2


def test_controller_sees_the_measurement_and_not_the_state() -> None:
    seen = []

    def policy(step, measurement):
        seen.append(measurement.copy())
        measurement[:] = 99.0  # must not reach the plant or the record
        return np.array([1.0])

    plant = discretise(pt1(gain=1.0, tau=2.0, measurement_noise=0.01), 0.1)
    result = run(plant, policy, noise=plant.noise, seed=1)

    assert_array_equal(np.array(seen), result.measurements)
    assert not np.any(result.measurements == result.states[:-1])


def test_feedthrough_uses_the_action_before_the_sample() -> None:
    plant = discretise(linear_system([[-1.0]], [[0.0]], [[0.0]], d=[[1.0]]), 0.1)

    result = run(plant, lambda step, measurement: np.array([step + 1.0]), steps=3)

    assert_array_equal(result.measurements, [[0.0], [1.0], [2.0]])


def test_noise_is_reproducible_and_equal_for_both_kinds() -> None:
    noisy = pt1(gain=1.0, tau=2.0, process_noise=0.1, measurement_noise=0.01)
    exact = discretise(noisy, 0.1)

    first = run(exact, noise=exact.noise, seed=7)
    again = run(exact, noise=exact.noise, seed=7)
    other = run(exact, noise=exact.noise, seed=8)
    continuous = run(noisy, noise=exact.noise, seed=7, integration=RK4)

    assert_array_equal(first.states, again.states)
    assert_array_equal(first.measurements, again.measurements)
    assert not np.array_equal(first.states, other.states)
    assert_allclose(continuous.states, first.states, atol=1e-10)


def test_noise_has_the_stated_covariance() -> None:
    noisy = discretise(pt1(gain=1.0, tau=2.0, process_noise=0.4, measurement_noise=0.09), 1.0)

    result = run(noisy, constant(0.0), sample_time=1.0, steps=20000, noise=noisy.noise, seed=3)

    # The stationary variance of the lag is q * tau / 2.
    assert np.var(result.states[100:]) == pytest.approx(0.4, rel=0.05)
    assert np.var(result.measurements - result.states[:-1]) == pytest.approx(0.09, rel=0.05)


def test_unstable_integration_is_reported() -> None:
    with pytest.raises(FloatingPointError, match="step"):
        run(
            pt1(gain=1.0, tau=0.001),
            steps=2000,
            integration=Integration(euler_step, 0.1),
        )


@pytest.mark.parametrize(
    ("plant", "options", "message"),
    [
        (PLANT, {}, "integration"),
        (discretise(PLANT, 0.1), {"integration": RK4}, "integration"),
        (discretise(PLANT, 0.2), {}, "sample_time"),
        (PLANT, {"integration": Integration(rk4_step, 0.03)}, "multiple"),
        (PLANT, {"integration": Integration(rk4_step, 0.2)}, "multiple"),
        (PLANT, {"integration": Integration(rk4_step, 0.0)}, "integration step"),
        (discretise(PLANT, 0.1), {"steps": 0}, "steps"),
        (discretise(PLANT, 0.1), {"initial_state": [0.0, 0.0]}, "initial_state"),
        (discretise(PLANT, 0.1), {"policy": lambda s, m: np.zeros(2)}, "action"),
        (discretise(PLANT, 0.1), {"policy": constant(nan)}, "action"),
        (discretise(PLANT, 0.1), {"limits": Limits([1.0], [0.0])}, "limits"),
        (discretise(PLANT, 0.1), {"noise": discretise(PLANT, 0.1).noise}, "seed"),
        (discretise(PLANT, 0.1), {"seed": 1}, "seed"),
    ],
)
def test_rejects_an_invalid_run(plant, options, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        run(plant, **options)
