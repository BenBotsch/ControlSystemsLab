"""Constructed boundary cases of the PI reference loop."""

import runpy
from math import exp, inf, isclose, nan
from pathlib import Path

import pytest

from controlsystemslab.domain.controllers.pi import PiSettings, pi_step
from controlsystemslab.domain.simulation.reference_loop import run_reference_loop

GUIDE_SCRIPT = Path(__file__).resolve().parents[2] / "examples" / "pi_loop.py"


@pytest.mark.parametrize(
    "config",
    [
        {"kp": nan},
        {"ki": inf},
        {"dt": nan},
        {"tau": inf},
        {"dt": 0.0},
        {"dt": -0.1},
        {"tau": 0.0},
        {"steps": 0},
    ],
)
def test_rejects_invalid_config(config: dict[str, float]) -> None:
    with pytest.raises(ValueError, match="config"):
        run_reference_loop(**config)


def test_open_loop_iae() -> None:
    assert isclose(run_reference_loop(kp=0.0, ki=0.0).iae, 20.0)


def test_first_step_is_saturated() -> None:
    result = run_reference_loop(steps=1)

    assert result.actions[0].requested == 1.5
    assert result.actions[0].executed == 1.2
    assert isclose(result.final_output, 1.2 * (1 - exp(-0.05)))


def test_pi_beats_open_loop() -> None:
    closed = run_reference_loop()

    assert abs(closed.final_output - 1.0) < 0.01
    assert closed.iae < run_reference_loop(kp=0.0, ki=0.0).iae


def test_every_executed_action_is_within_the_limits() -> None:
    actions = run_reference_loop().actions

    assert len(actions) == 200
    assert all(0.0 <= action.executed <= 1.2 for action in actions)


@pytest.mark.parametrize(
    ("error", "integral", "expected"),
    [
        (1.0, 1.0, 1.0),  # saturated high and pushing further, the integrator holds
        (-1.0, -1.0, -1.0),  # saturated low and pushing further, the integrator holds
        (-0.1, 2.0, 1.99),  # saturated high and moving back, the integrator follows
        (0.1, -1.0, -0.99),  # saturated low and moving back, the integrator follows
        (0.1, 0.5, 0.51),  # not saturated
    ],
)
def test_anti_windup(error: float, integral: float, expected: float) -> None:
    settings = PiSettings(kp=1.0, ki=1.0, dt=0.1, low=0.0, high=1.2)

    step = pi_step(error, integral, settings)

    assert isclose(step.integral, expected)


def test_matches_the_guide_script() -> None:
    guide = runpy.run_path(str(GUIDE_SCRIPT))["test_loop"]

    result = run_reference_loop()

    assert (result.final_output, result.iae, result.effort) == guide()
