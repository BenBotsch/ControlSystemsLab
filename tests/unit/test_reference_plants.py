"""Second order plants and dead time against their analytic solutions."""

from cmath import exp as cexp
from cmath import phase
from math import exp, inf, nan, pi, sin, sqrt

import numpy as np
import pytest
from numpy.testing import assert_allclose, assert_array_equal

from controlsystemslab.domain.metrics import overshoot, phase_lag
from controlsystemslab.domain.plants.dead_time import with_dead_time
from controlsystemslab.domain.plants.linear import discretise, linear_system
from controlsystemslab.domain.plants.pt1 import pt1
from controlsystemslab.domain.plants.second_order import mass_spring_damper, pt2
from controlsystemslab.domain.simulation.integrators import rk4_step
from controlsystemslab.domain.simulation.loop import Integration, simulate


def respond(  # noqa: PLR0913, the options of one simulation
    plant, action, *, sample_time, steps, initial_state=None, integration=None
):
    """Return the times and the outputs without noise."""
    start = np.zeros(plant.state_size) if initial_state is None else initial_state
    run = simulate(
        plant,
        lambda k, _measurement: np.array([action(k * sample_time)]),
        initial_state=start,
        sample_time=sample_time,
        steps=steps,
        integration=integration,
    )
    return run.times[:-1], run.measurements[:, 0]


def pt2_step_response(t, gain, w, zeta):
    """Return the textbook solution for the three cases of damping."""
    if zeta < 1:
        wd = w * sqrt(1 - zeta**2)
        decay = np.exp(-zeta * w * t)
        return gain * (1 - decay * (np.cos(wd * t) + zeta * w / wd * np.sin(wd * t)))
    if zeta == 1:
        return gain * (1 - np.exp(-w * t) * (1 + w * t))
    slow, fast = (w * (zeta - s * sqrt(zeta**2 - 1)) for s in (1, -1))
    return gain * (1 - (fast * np.exp(-slow * t) - slow * np.exp(-fast * t)) / (fast - slow))


@pytest.mark.parametrize("zeta", [0.0, 0.2, 0.7, 1.0, 2.5])
@pytest.mark.parametrize("exact", [True, False])
def test_pt2_step_response(zeta: float, exact: bool) -> None:
    plant = pt2(gain=1.5, natural_frequency=2.0, damping_ratio=zeta)
    integration = None if exact else Integration(rk4_step, 0.005)

    t, y = respond(
        discretise(plant, 0.05) if exact else plant,
        lambda _t: 1.0,
        sample_time=0.05,
        steps=200,
        integration=integration,
    )

    assert_allclose(y, pt2_step_response(t, 1.5, 2.0, zeta), atol=1e-11 if exact else 1e-8)


@pytest.mark.parametrize("zeta", [0.1, 0.4, 0.8])
def test_pt2_overshoot(zeta: float) -> None:
    plant = pt2(gain=-2.0, natural_frequency=3.0, damping_ratio=zeta)

    _, y = respond(discretise(plant, 0.001), lambda _t: 1.0, sample_time=0.001, steps=6000)

    expected = exp(-pi * zeta / sqrt(1 - zeta**2))
    assert overshoot(y, final_value=-2.0) == pytest.approx(expected, abs=1e-5)


def test_mass_spring_damper_analytic() -> None:
    m, c, k = 2.0, 0.6, 8.0
    x0, v0, force = 0.3, -0.5, 4.0
    plant = discretise(mass_spring_damper(mass=m, damping=c, stiffness=k), 0.05)

    t, y = respond(plant, lambda _t: force, sample_time=0.05, steps=400, initial_state=[x0, v0])

    rest, decay = force / k, c / (2 * m)
    wd = sqrt(k / m - decay**2)
    first, second = x0 - rest, (v0 + decay * (x0 - rest)) / wd
    analytic = rest + np.exp(-decay * t) * (first * np.cos(wd * t) + second * np.sin(wd * t))
    assert_allclose(y, analytic, atol=1e-11)


def test_mass_without_spring_and_damper_is_a_double_integrator() -> None:
    plant = discretise(mass_spring_damper(mass=2.0, damping=0.0, stiffness=0.0), 0.5)

    t, y = respond(plant, lambda _t: 4.0, sample_time=0.5, steps=10)

    assert_allclose(y, t**2, atol=1e-12)


# The delays are zero, below one sample, whole samples and between two samples.
@pytest.mark.parametrize("delay", [0.0, 0.03, 0.1, 0.3, 0.37])
def test_dead_time_shifts_response(delay: float) -> None:
    plant = with_dead_time(pt1(gain=2.0, tau=0.5), dead_time=delay, sample_time=0.1)

    t, y = respond(plant, lambda _t: 1.0, sample_time=0.1, steps=60)

    late = np.maximum(t - delay, 0.0)
    assert_allclose(y, 2.0 * (1 - np.exp(-late / 0.5)), atol=1e-13)


@pytest.mark.parametrize("delay", [0.2, 0.25])
def test_dead_time_delays_a_changing_action(delay: float) -> None:
    # The integrator returns the integral of the delayed staircase.
    integrator = linear_system([[0.0]], [[1.0]], [[1.0]])
    plant = with_dead_time(integrator, dead_time=delay, sample_time=0.1)
    levels = np.array([1.0, -2.0, 0.5, 3.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0])

    t, y = respond(plant, lambda now: levels[round(now / 0.1)], sample_time=0.1, steps=10)

    edges = np.arange(11) * 0.1
    area = np.concatenate([[0.0], np.cumsum(levels) * 0.1])
    assert_allclose(y, np.interp(t - delay, edges, area, left=0.0), atol=1e-14)


@pytest.mark.parametrize(("delay", "shift"), [(0.0, 1), (0.2, 3), (0.25, 3)])
def test_dead_time_delays_the_feedthrough(delay: float, shift: int) -> None:
    # A measurement shows the action before the sample, so one sample is always added.
    direct = linear_system([[-1.0]], [[0.0]], [[0.0]], d=[[1.0]])
    plant = with_dead_time(direct, dead_time=delay, sample_time=0.1)

    _, y = respond(plant, lambda now: 1.0 + round(now / 0.1), sample_time=0.1, steps=8)

    assert_array_equal(y, np.maximum(np.arange(8) + 1.0 - shift, 0.0))


def test_dead_time_keeps_the_noise_of_the_plant() -> None:
    noisy = pt1(gain=1.0, tau=0.5, process_noise=0.3, measurement_noise=0.02)

    delayed = with_dead_time(noisy, dead_time=0.25, sample_time=0.1)

    expected = np.zeros((delayed.state_size, delayed.state_size))
    expected[0, 0] = discretise(noisy, 0.1).process_noise[0, 0]
    assert_allclose(delayed.process_noise, expected, rtol=1e-12)
    assert_allclose(delayed.measurement_noise, [[0.02]])


@pytest.mark.parametrize(
    ("plant", "transfer", "delay"),
    [
        (pt1(gain=2.0, tau=0.5), lambda s: 2 / (0.5 * s + 1), 0.0),
        (pt1(gain=2.0, tau=0.5), lambda s: 2 / (0.5 * s + 1), 0.255),
        (
            pt2(gain=1.0, natural_frequency=2.0, damping_ratio=0.3),
            lambda s: 4 / (s**2 + 1.2 * s + 4),
            0.0,
        ),
        (
            mass_spring_damper(mass=2.0, damping=4.0, stiffness=8.0),
            lambda s: 1 / (2 * s**2 + 4 * s + 8),
            0.0,
        ),
    ],
)
def test_phase_lag_matches_the_frequency_response(plant, transfer, delay: float) -> None:
    omega, dt = 3.0, 0.002
    delayed = with_dead_time(plant, dead_time=delay, sample_time=dt)

    t, y = respond(delayed, lambda now: sin(omega * now), sample_time=dt, steps=12000)
    settled = t >= 15.0
    lag = phase_lag(y[settled], times=t[settled], angular_frequency=omega)

    # Holding the action over a sample adds half a sample of delay.
    analytic = -phase(transfer(1j * omega) * cexp(-1j * omega * (delay + dt / 2)))
    assert lag == pytest.approx(analytic % (2 * pi), abs=1e-4)


def test_phase_lag_of_known_signals() -> None:
    t = np.linspace(0.0, 7.0, 500)

    for lag in (0.5, 2.0, 4.0, 6.0):
        signal = 0.7 + 3.0 * np.sin(2.0 * t - lag)
        assert phase_lag(signal, times=t, angular_frequency=2.0) == pytest.approx(lag)


def test_overshoot_of_known_signals() -> None:
    assert overshoot([0.0, 1.0, 1.25, 1.0], final_value=1.0) == 0.25
    assert overshoot([0.0, -2.0, -3.0, -2.0], final_value=-2.0) == 0.5
    assert overshoot([0.0, 0.5, 0.9], final_value=1.0) == 0.0


@pytest.mark.parametrize(
    ("call", "message"),
    [
        (lambda: pt2(gain=1.0, natural_frequency=0.0, damping_ratio=0.5), "natural_frequency"),
        (lambda: pt2(gain=1.0, natural_frequency=1.0, damping_ratio=-0.1), "damping_ratio"),
        (lambda: pt2(gain=nan, natural_frequency=1.0, damping_ratio=0.1), "gain"),
        (lambda: mass_spring_damper(mass=0.0, damping=1.0, stiffness=1.0), "mass"),
        (lambda: mass_spring_damper(mass=1.0, damping=-1.0, stiffness=1.0), "damping"),
        (lambda: mass_spring_damper(mass=1.0, damping=1.0, stiffness=inf), "stiffness"),
        (lambda: with_dead_time(pt1(gain=1, tau=1), dead_time=-0.1, sample_time=0.1), "dead_time"),
        (lambda: with_dead_time(pt1(gain=1, tau=1), dead_time=nan, sample_time=0.1), "dead_time"),
        (lambda: with_dead_time(pt1(gain=1, tau=1), dead_time=0.1, sample_time=0), "sample_time"),
        (lambda: overshoot([0.0, 1.0], final_value=0.0), "final_value"),
        (lambda: overshoot([], final_value=1.0), "response"),
        (lambda: phase_lag([1.0] * 9, times=range(9), angular_frequency=1.0), "oscillation"),
        (lambda: phase_lag([1.0, 2.0], times=[0, 1], angular_frequency=1.0), "period"),
        (lambda: phase_lag([1.0, 2.0], times=[0, 1], angular_frequency=0.0), "angular_frequency"),
    ],
)
def test_rejects_invalid_values(call, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        call()
