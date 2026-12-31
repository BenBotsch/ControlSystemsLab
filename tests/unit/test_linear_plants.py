"""Discretisation of linear plants against analytic solutions."""

from math import exp, inf, nan

import numpy as np
import pytest
from numpy.testing import assert_allclose

from controlsystemslab.domain.plants.linear import discretise, linear_system
from controlsystemslab.domain.plants.pt1 import pt1, pt1_step


@pytest.mark.parametrize(
    ("gain", "tau", "dt"), [(1.0, 2.0, 0.1), (3.5, 0.4, 1.0), (-2.0, 9.0, 0.01)]
)
def test_pt1_exact_step(gain: float, tau: float, dt: float) -> None:
    decay = exp(-dt / tau)

    step = discretise(pt1(gain=gain, tau=tau), dt).step(np.array([0.7]), np.array([1.2]))

    assert_allclose(step, [decay * 0.7 + (1 - decay) * gain * 1.2], rtol=1e-13)


def test_pt1_agrees_with_the_reference_loop() -> None:
    step = discretise(pt1(gain=1.0, tau=2.0), 0.1).step(np.array([0.7]), np.array([1.2]))

    assert_allclose(step, [pt1_step(0.7, 1.2, dt=0.1, tau=2.0)], rtol=1e-13)


def test_integrator_plant_discretises() -> None:
    integrator = discretise(linear_system([[0.0]], [[2.0]], [[1.0]]), 0.25)
    double = discretise(linear_system([[0, 1], [0, 0]], [[0], [1]], [[1, 0]]), 0.5)

    assert_allclose(integrator.a, [[1.0]])
    assert_allclose(integrator.b, [[0.5]])
    assert_allclose(double.a, [[1.0, 0.5], [0.0, 1.0]])
    assert_allclose(double.b, [[0.125], [0.5]])


def test_process_noise_matches_the_analytic_covariance() -> None:
    lag = pt1(gain=1.0, tau=2.0, process_noise=0.3)
    double = linear_system([[0, 1], [0, 0]], [[0], [1]], [[1, 0]], process_noise=[[0, 0], [0, 3.0]])

    assert_allclose(discretise(lag, 0.5).process_noise, [[0.3 * (1 - exp(-0.5))]], rtol=1e-12)
    assert_allclose(discretise(double, 0.5).process_noise, [[0.125, 0.375], [0.375, 1.5]])


def test_process_noise_stays_accurate_for_a_stiff_plant() -> None:
    # The eigenvalues are -100 and 0 and both states contain both modes. Van Loan's formula
    # for the whole sample at once has a relative error far above 1 here.
    modes = np.array([[1.0, 1.0], [1.0, -1.0]]) / np.sqrt(2)
    stiff = linear_system(
        [[-50.0, -50.0], [-50.0, -50.0]],
        [[1], [1]],
        [[1, 0]],
        process_noise=[[2.0, 0.0], [0.0, 0.0]],
    )

    noise = discretise(stiff, 1.0).process_noise

    in_modes = np.array([[1 / 200, 1 / 100], [1 / 100, 1.0]])
    assert_allclose(noise, modes @ in_modes @ modes.T, rtol=1e-10)


def test_measurement_noise_is_kept_per_sample() -> None:
    plant = pt1(gain=1.0, tau=2.0, measurement_noise=0.04)

    assert_allclose(discretise(plant, 0.1).measurement_noise, [[0.04]])
    assert_allclose(discretise(plant, 5.0).measurement_noise, [[0.04]])


@pytest.mark.parametrize(
    ("change", "name"),
    [
        ({"a": [[1.0, 0.0]]}, "a"),
        ({"b": [[1.0], [1.0], [1.0]]}, "b"),
        ({"c": [[1.0]]}, "c"),
        ({"d": [[1.0, 1.0]]}, "d"),
        ({"a": [[nan, 0], [0, 0]]}, "a"),
        ({"process_noise": [[1.0]]}, "process_noise"),
        ({"process_noise": [[1.0, 0.5], [0.0, 1.0]]}, "process_noise"),
        ({"process_noise": [[1.0, 2.0], [2.0, 1.0]]}, "process_noise"),
        ({"measurement_noise": [[-1.0]]}, "measurement_noise"),
    ],
)
def test_rejects_an_invalid_model(change: dict[str, object], name: str) -> None:
    valid = {"a": [[0, 1], [0, 0]], "b": [[0], [1]], "c": [[1, 0]]}

    with pytest.raises(ValueError, match=rf"^{name} "):
        linear_system(**{**valid, **change})


@pytest.mark.parametrize("dt", [0.0, -0.1, nan, inf])
def test_rejects_an_invalid_sample_time(dt: float) -> None:
    with pytest.raises(ValueError, match="sample_time"):
        discretise(pt1(gain=1.0, tau=2.0), dt)


@pytest.mark.parametrize("tau", [0.0, -1.0, nan, inf])
def test_rejects_an_invalid_time_constant(tau: float) -> None:
    with pytest.raises(ValueError, match="tau"):
        pt1(gain=1.0, tau=tau)


def test_model_does_not_change_with_its_input() -> None:
    a = np.array([[-1.0]])
    plant = linear_system(a, [[1.0]], [[1.0]])
    a[0, 0] = 5.0

    assert plant.a[0, 0] == -1.0
    with pytest.raises(ValueError, match="read-only"):
        plant.a[0, 0] = 5.0
