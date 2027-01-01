"""Registered strategies and the reference strategy `pi_antiwindup`."""

from dataclasses import fields, replace
from pathlib import Path

import numpy as np
import pytest
from bb_contracts import Reference, Timestamp
from numpy.testing import assert_allclose, assert_array_equal

from controlsystemslab.adapters.scenario_files import load_scenarios
from controlsystemslab.adapters.simulated_clock import SimulatedClock
from controlsystemslab.application.run_study import first_difference, run_study
from controlsystemslab.application.scenario_setup import scenario_setup, strategy_task
from controlsystemslab.bootstrap.strategies import STRATEGIES, build_strategy
from controlsystemslab.domain.measurements import Measurement, Quality
from controlsystemslab.domain.simulation.reference_loop import run_reference_loop
from controlsystemslab.domain.simulation.roles import Information, NoActionError
from controlsystemslab.ports.strategy import StrategyTask

DATA = Path(__file__).resolve().parents[2] / "data"
START = Timestamp.from_json("2026-01-05T00:00:00Z")
PI = Reference("pi_antiwindup", 1)
GAINS = {"kp": 1.5, "ki_per_s": 0.8}
TASK = StrategyTask(
    sample_time=0.1, output_units=("1",), action_units=("1",), low=[0.0], high=[1.2]
)
SCENARIOS = {
    str(scenario.case_id): scenario
    for scenario in load_scenarios(
        DATA / "fixtures" / "controlsystemslab-dev.json",
        manifest=DATA / "manifests" / "controlsystemslab-dev.dataset.json",
        split=DATA / "manifests" / "controlsystemslab-dev.split.json",
        partition="development",
        use="development",
    )
}
NOMINAL = SCENARIOS["pt1-gain-1-tau-2.step"]


def run(scenario, *, seed=17, params=GAINS, strategy=None):
    strategy = strategy or build_strategy(PI, strategy_task(scenario), params)
    clock = SimulatedClock(START, sample_time=scenario.sample_time)
    return run_study(scenario_setup(scenario, strategy, seed=seed), clock)


def requests(result) -> np.ndarray:
    return np.array([trace.action.requested[0] for trace in result.traces])


def information(tick: int, *, output=0.0, previous=0.0, quality=Quality.VALID) -> Information:
    value = None if quality is Quality.MISSING else [output]
    now = SimulatedClock(START, sample_time=0.1).available_at(round(tick * 0.1, 1))
    measurement = Measurement(tick, now, now, value, ("1",), None, "plant", quality)
    return Information(tick, now, [1.0], measurement, [previous])


# Integrator at the limits


def test_antiwindup_stops_integration() -> None:
    strategy = build_strategy(PI, TASK, GAINS)
    strategy.reset()

    # The error stays at 1.0. The loop executes less than requested, so nothing is added.
    limited = [strategy.step(information(tick, previous=1.2), None)[0] for tick in range(5)]
    assert_allclose(limited, 1.5)


def test_the_applied_action_decides_and_not_the_limits_of_the_task() -> None:
    strategy = build_strategy(PI, replace(TASK, high=[10.0]), GAINS)
    strategy.reset()
    first = strategy.step(information(0), None)[0]

    # The task permits 10, but a stricter limit in the loop let only 0.4 pass.
    held = strategy.step(information(1, previous=0.4), None)[0]
    # Now the request is executed in full, so its error is integrated.
    free = strategy.step(information(2, previous=held), None)[0]

    assert_allclose([first, held, free], [1.5, 1.5, 1.5 + 0.1 * 0.8])


def test_an_error_that_leads_out_of_the_limit_is_integrated() -> None:
    strategy = build_strategy(PI, TASK, {"kp": 0.0, "ki_per_s": 1.0})
    strategy.reset()
    action = 0.0
    for tick in range(15):  # Raises the integral to 1.4.
        action = strategy.step(information(tick, previous=action), None)[0]
    assert_allclose(action, 1.4)

    # An output above the set point turns the error around while the actuator is limited.
    strategy.step(information(15, output=3.0, previous=action), None)
    assert strategy.step(information(16, output=3.0, previous=1.2), None)[0] < 1.45


def test_the_strategy_leaves_the_limit_as_soon_as_the_set_point_drops() -> None:
    result = run(SCENARIOS["pt1-gain-1-tau-2.saturation"])
    executed = np.array([trace.action.executed[0] for trace in result.traces])

    # The set point 1.5 cannot be reached with the limit 1.2 and drops to 0.5 in tick 150.
    # Conditional integration lets the request swing around the limit by a small amount.
    assert executed[50:150].min() > 1.19
    assert executed[149] == 1.2
    assert executed[150] < 1.2
    # An integrator without anti-windup would request about 1.2 + 10 * 0.8 * 0.3 = 3.6 by then.
    assert requests(result)[50:150].max() < 1.25
    assert_allclose(result.reference_outputs[-1], 0.5, atol=0.01)


def test_the_strategy_agrees_with_the_reference_loop() -> None:
    scenario = replace(NOMINAL, set_points=np.ones((200, 1)))
    reference = run_reference_loop()
    result = run(scenario)

    assert_allclose(requests(result), [a.requested for a in reference.actions], atol=1e-12)
    assert_allclose(result.reference_outputs[-1], reference.final_output, atol=1e-12)


# Missing measurements


def test_a_missing_measurement_leads_to_the_fallback_and_holds_the_integrator() -> None:
    strategy = build_strategy(PI, TASK, GAINS)
    strategy.reset()
    strategy.step(information(0, output=0.5), None)
    with pytest.raises(NoActionError, match="no_measurement"):
        strategy.step(information(1, previous=0.75, quality=Quality.MISSING), None)
    for tick in (2, 3):
        with pytest.raises(NoActionError):
            strategy.step(replace(information(tick, previous=0.75), measurement=None), None)

    # Only the error of tick 0 was executed, so exactly one sample is integrated.
    after = strategy.step(information(4, output=0.5, previous=0.75), None)[0]
    assert_allclose(after, 0.75 + 0.1 * 0.8 * 0.5)


# Information


class Spy:
    """Strategy that keeps everything it is given."""

    def __init__(self, task) -> None:
        self.task = task

    def reset(self) -> None:
        self.seen = []

    def step(self, info, estimate):
        self.seen.append((info, estimate))
        return [0.5]


def test_no_access_to_labels() -> None:
    scenario = SCENARIOS["pt1-gain-1-tau-2.noise-and-delay"]
    spy = Spy(strategy_task(scenario))
    result = run(scenario, strategy=spy)

    # Neither the case, its plant, its group nor its partition is part of the task.
    assert {field.name for field in fields(spy.task)} == {
        "sample_time",
        "output_units",
        "action_units",
        "low",
        "high",
    }
    outputs = set(result.reference_outputs[1:].ravel())
    assert len(outputs) > 250
    for info, estimate in spy.seen:
        assert estimate is None
        if info.measurement is not None:
            assert not outputs & set(info.measurement.value)


def test_no_measurement_is_used_before_it_is_available() -> None:
    result = run(SCENARIOS["pt1-gain-1-tau-2.noise-and-delay"])

    assert [info.measurement for info in result.inputs[:2]] == [None, None]
    assert [trace.error_reason for trace in result.traces[:3]] == ["no_measurement"] * 2 + [None]
    for info in result.inputs[2:]:
        assert info.measurement.available_at.moment <= info.decided_at.moment
        assert info.measurement.tick == info.tick - 2


def test_the_future_of_a_case_does_not_change_earlier_actions() -> None:
    plain, load = run(NOMINAL), run(SCENARIOS["pt1-gain-1-tau-2.load"])

    # The load acts from tick 150 on and is measured one sample later.
    assert_array_equal(requests(plain)[:151], requests(load)[:151])
    assert requests(plain)[151] != requests(load)[151]


@pytest.mark.parametrize("name", SCENARIOS)
def test_every_development_case_runs_and_replays(name: str) -> None:
    scenario = SCENARIOS[name]
    strategy = build_strategy(PI, strategy_task(scenario), GAINS)

    first, again = run(scenario, strategy=strategy), run(scenario, strategy=strategy)

    assert len(first.traces) == len(scenario.set_points)
    assert first_difference(first, again) is None


def test_the_seed_changes_noisy_cases_only() -> None:
    noisy = SCENARIOS["pt1-gain-1-tau-2.noise-and-delay"]

    assert first_difference(run(noisy, seed=17), run(noisy, seed=29)) == 2
    assert first_difference(run(NOMINAL, seed=17), run(NOMINAL, seed=29)) is None


# Registry


def test_the_registry_cannot_be_changed() -> None:
    with pytest.raises(TypeError):
        STRATEGIES[PI] = None


@pytest.mark.parametrize("name", ["pid", "pi_antiwindup"])
def test_an_unknown_strategy_or_version_is_rejected(name: str) -> None:
    with pytest.raises(ValueError, match="unknown strategy"):
        build_strategy(Reference(name, 2), TASK, GAINS)


@pytest.mark.parametrize(
    "params",
    [
        {},
        {"kp": 1.5},
        GAINS | {"kd": 1.0},
        GAINS | {"kp": float("nan")},
        GAINS | {"kp": True},
        GAINS | {"ki_per_s": "0.8"},
    ],
)
def test_wrong_parameters_are_rejected(params) -> None:
    with pytest.raises(ValueError, match=r"parameters|kp|ki_per_s"):
        build_strategy(PI, TASK, params)


def test_a_task_with_two_outputs_is_rejected() -> None:
    with pytest.raises(ValueError, match="one output"):
        build_strategy(PI, replace(TASK, output_units=("1", "1")), GAINS)


@pytest.mark.parametrize(
    "changes",
    [
        {"sample_time": 0.0},
        {"low": [2.0]},
        {"low": [0.0, 0.0]},
        {"action_units": ()},
        {"output_units": ()},
    ],
)
def test_an_inconsistent_task_is_rejected(changes) -> None:
    with pytest.raises(ValueError, match=r"sample_time|limit|low|units"):
        replace(TASK, **changes)
