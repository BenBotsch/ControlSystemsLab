"""Checked data objects, measurement model and reproducible clock."""

import copy
import json
from math import inf, nan
from pathlib import Path

import numpy as np
import pytest
from bb_contracts import Quantity, Timestamp
from numpy.testing import assert_allclose, assert_array_equal

from controlsystemslab.adapters.simulated_clock import SimulatedClock
from controlsystemslab.domain.control_case import control_case_from_json
from controlsystemslab.domain.measurements import (
    Measurement,
    MeasurementModel,
    MeasurementQueue,
    Quality,
)
from controlsystemslab.domain.records import (
    Action,
    ActionStatus,
    ControllerMode,
    ControllerState,
    SafetyReport,
    StepTrace,
)
from controlsystemslab.domain.specs import (
    DisturbanceKind,
    DisturbanceSpec,
    IntegratorKind,
    ParameterSpec,
    PlantSpec,
    StateSpec,
)
from controlsystemslab.ports.clock import Clock

EXAMPLE = Path(__file__).resolve().parents[2] / "examples" / "data-objects.json"
START = Timestamp.from_json("2026-01-05T00:00:00Z")


def after(seconds: str) -> Timestamp:
    """Return a time in the first minute of the run, for example `00.2`."""
    return Timestamp.from_json(f"2026-01-05T00:00:{seconds}Z")


def measurement(**changes) -> Measurement:
    fields = {
        "tick": 0,
        "observed_at": START,
        "available_at": START,
        "value": [20.0, 1.5],
        "units": ("Cel", "m"),
        "covariance": [[0.1, 0.0], [0.0, 0.2]],
        "frame_id": "tank",
        "quality": Quality.VALID,
    }
    return Measurement(**(fields | changes))


def example() -> dict:
    return json.loads(EXAMPLE.read_text(encoding="utf-8"))


# Example objects


def test_example_objects_validate() -> None:
    case = control_case_from_json(example(), started_at=START)

    assert case.plant.kind == "pt1"
    assert case.plant.integrator is IntegratorKind.EXACT
    assert case.plant.parameter("gain", unit="1") == 1.0
    assert case.plant.parameter("tau", unit="s") == 2.0
    controller = case.controller
    assert (controller.kp, controller.ki, controller.dt) == (1.5, 0.8, 0.1)
    assert (controller.low, controller.high) == (0.0, 1.2)
    assert case.observation.observed_at == START
    assert_array_equal(case.observation.read(units=("1",)), [0.0])
    # The file names no covariance, so it stays unknown instead of zero.
    assert case.observation.covariance is None
    assert_array_equal(case.action.requested, [1.5])
    assert_array_equal(case.action.executed, [1.2])
    assert case.action.status is ActionStatus.LIMITED


@pytest.mark.parametrize(
    ("path", "value", "message"),
    [
        (("plant", "kind"), "pt9", "plant kind"),
        (
            ("plant",),
            {
                "kind": "pt2",
                "gain": 1.0,
                "natural_frequency_rad_per_s": 1.0,
                "damping_ratio": 0.7,
            },
            "plant kind",
        ),
        (("plant", "tau_s"), 0.0, "tau"),
        (("plant", "tau_s"), "2", "tau_s"),
        (("plant", "tau_min"), 2.0, "plant"),
        (("controller", "kind"), "pid", "controller kind"),
        (("controller", "kp"), True, "kp"),
        (("sample_period_s",), 0.0, "sample_period_s"),
        (("bounds",), [0.0], "bounds"),
        (("bounds",), [1.2, 0.0], "bounds"),
        (("observation", "tick"), 0.5, "tick"),
        (("observation", "tick"), 10**18, "out of range"),
        (("sample_period_s",), 1e300, "sample_period_s"),
        (("controller", "kp"), 10**400, "kp"),
        (("observation", "quality"), "good", "quality"),
        (("observation", "value"), nan, "value"),
        (("action", "applied"), 1.3, "applied"),
        (("action", "status"), "unchanged", "status"),
        (("comment",), "x", "fields"),
    ],
)
def test_example_with_an_error_is_rejected(path, value, message: str) -> None:
    data = copy.deepcopy(example())
    target = data
    for key in path[:-1]:
        target = target[key]
    target[path[-1]] = value

    with pytest.raises(ValueError, match=message):
        control_case_from_json(data, started_at=START)


def test_example_with_a_missing_field_is_rejected() -> None:
    data = example()
    del data["observation"]["quality"]

    with pytest.raises(ValueError, match="observation"):
        control_case_from_json(data, started_at=START)


# Dimensions and units


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"value": [20.0]}, "value"),
        ({"value": [[20.0, 1.5]]}, "value"),
        ({"value": [20.0, nan]}, "value"),
        ({"units": ("Cel",)}, "value"),
        ({"units": ()}, "units"),
        ({"units": ("Cel", "")}, "unit"),
        ({"covariance": [[0.1]]}, "covariance"),
        ({"covariance": [[0.1, 0.0], [0.0, -0.2]]}, "covariance"),
        ({"tick": -1}, "tick"),
        ({"tick": True}, "tick"),
        ({"frame_id": ""}, "frame_id"),
        ({"observed_at": after("01"), "available_at": START}, "available_at"),
        ({"value": None}, "missing"),
        ({"quality": Quality.MISSING}, "missing"),
    ],
)
def test_wrong_dimension_rejected(changes, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        measurement(**changes)


def test_a_reader_states_the_expected_units() -> None:
    observed = measurement()

    assert_array_equal(observed.read(units=("Cel", "m")), [20.0, 1.5])
    with pytest.raises(ValueError, match="K"):
        observed.read(units=("K", "m"))
    with pytest.raises(ValueError, match="units"):
        observed.read(units=("Cel",))


def test_a_missing_measurement_is_not_zero() -> None:
    missing = measurement(value=None, covariance=None, quality=Quality.MISSING)

    with pytest.raises(ValueError, match="missing"):
        missing.read(units=("Cel", "m"))


def test_objects_keep_their_own_copy() -> None:
    value = np.array([20.0, 1.5])
    observed = measurement(value=value)
    value[0] = 99.0

    assert_array_equal(observed.value, [20.0, 1.5])
    with pytest.raises(ValueError, match="read-only"):
        observed.value[0] = 99.0


def plant_spec(**changes) -> PlantSpec:
    fields = {
        "kind": "pt1",
        "states": (StateSpec("temperature", Quantity(20, "Cel")),),
        "parameters": (ParameterSpec("tau", Quantity(2, "s"), low=0.1, high=10.0),),
        "integrator": IntegratorKind.RK4,
    }
    return PlantSpec(**(fields | changes))


def test_plant_spec_gives_start_values_and_checked_parameters() -> None:
    spec = plant_spec()

    assert_array_equal(spec.initial_state, [20.0])
    assert spec.parameter("tau", unit="s") == 2.0
    with pytest.raises(ValueError, match="min"):
        spec.parameter("tau", unit="min")
    with pytest.raises(ValueError, match="gain"):
        spec.parameter("gain", unit="1")


@pytest.mark.parametrize(
    ("build", "message"),
    [
        (lambda: ParameterSpec("tau", Quantity(20, "s"), low=0.1, high=10.0), "tau"),
        (lambda: ParameterSpec("tau", Quantity(1, "s"), low=nan), "tau"),
        (lambda: StateSpec("", Quantity(1, "s")), "name"),
        (lambda: plant_spec(states=()), "states"),
        (lambda: plant_spec(states=(StateSpec("x", Quantity(0, "m")),) * 2), "states"),
        (lambda: plant_spec(parameters=(ParameterSpec("k", Quantity(0, "1")),) * 2), "parameters"),
        (lambda: plant_spec(kind="PT 1"), "kind"),
    ],
)
def test_invalid_plant_specs_are_rejected(build, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        build()


def disturbance(**changes) -> DisturbanceSpec:
    fields = {
        "kind": DisturbanceKind.STEP,
        "channel": "load",
        "intensity": Quantity(3, "W"),
        "start": 1.0,
        "end": 2.5,
    }
    return DisturbanceSpec(**(fields | changes))


def test_disturbance_acts_from_its_start_until_before_its_end() -> None:
    spec = disturbance()

    assert [spec.is_active(t) for t in (0.9, 1.0, 2.4, 2.5)] == [False, True, True, False]
    assert disturbance(end=inf).is_active(1e9)


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"end": 1.0}, "end"),
        ({"start": -1.0}, "start"),
        ({"start": nan}, "start"),
        ({"channel": ""}, "channel"),
        ({"kind": DisturbanceKind.NOISE}, "seed"),
        ({"seed": 1}, "seed"),
        ({"kind": DisturbanceKind.NOISE, "seed": -1}, "seed"),
        ({"kind": DisturbanceKind.NOISE, "seed": 1, "intensity": Quantity(-1, "W")}, "intensity"),
    ],
)
def test_invalid_disturbances_are_rejected(changes, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        disturbance(**changes)


# Records of a step


def trace(**changes) -> StepTrace:
    fields = {
        "tick": 3,
        "decided_at": after("00.3"),
        "reference": [1.0],
        "estimate": [0.4, 0.1],
        "action": Action(requested=[1.5], executed=[1.2]),
        "duration": 0.002,
    }
    return StepTrace(**(fields | changes))


def test_action_status_follows_from_the_values() -> None:
    assert Action(requested=[1.5], executed=[1.2]).status is ActionStatus.LIMITED
    assert Action(requested=[1.0], executed=[1.0]).status is ActionStatus.UNCHANGED
    assert Action(requested=None, executed=[0.0]).status is ActionStatus.SUBSTITUTED


@pytest.mark.parametrize(
    ("build", "message"),
    [
        (lambda: Action(requested=[1.0, 2.0], executed=[1.0]), "requested"),
        (lambda: Action(requested=[1.0], executed=[nan]), "executed"),
        (lambda: Action(requested=[1.0], executed=[]), "executed"),
        (lambda: trace(action=Action(requested=None, executed=[0.0])), "error_reason"),
        (lambda: trace(error_reason=""), "error_reason"),
        (lambda: trace(duration=-0.1), "duration"),
        (lambda: trace(tick=-1), "tick"),
        (lambda: trace(reference=[nan]), "reference"),
        (lambda: trace(estimate=[[0.4]]), "estimate"),
        (
            lambda: ControllerState(mode=ControllerMode.AUTOMATIC, integral=[nan]),
            "integral",
        ),
        (
            lambda: ControllerState(mode=ControllerMode.AUTOMATIC, solver_revision=""),
            "solver_revision",
        ),
    ],
)
def test_invalid_records_are_rejected(build, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        build()


def test_failed_step_keeps_its_reason() -> None:
    failed = trace(action=Action(requested=None, executed=[0.0]), error_reason="infeasible")
    late = trace(error_reason="deadline")

    assert failed.action.status is ActionStatus.SUBSTITUTED
    assert late.action.status is ActionStatus.LIMITED


def test_controller_state_tells_unknown_from_zero() -> None:
    state = ControllerState(mode=ControllerMode.AUTOMATIC, integral=[0.0])

    assert_array_equal(state.integral, [0.0])
    assert state.last_valid is None
    assert state.warm_start is None


@pytest.mark.parametrize(
    ("fields", "valid"),
    [
        ({"smallest_margin": 2.0}, True),
        ({"smallest_margin": 0.0}, True),
        ({"smallest_margin": 2.0, "fallback": 4, "restart": 9}, True),
        ({"smallest_margin": -1.0, "first_violation": 3, "fallback": 4, "restart": 9}, True),
        ({"smallest_margin": -1.0}, False),
        ({"smallest_margin": 1.0, "first_violation": 3}, False),
        ({"smallest_margin": 1.0, "restart": 3}, False),
        ({"smallest_margin": 1.0, "fallback": 4, "restart": 4}, False),
        ({"smallest_margin": 1.0, "fallback": -4}, False),
    ],
)
def test_safety_report_is_consistent(fields, valid: bool) -> None:
    fields = fields | {"smallest_margin": Quantity(fields["smallest_margin"], "K")}
    if valid:
        report = SafetyReport(invariant="temperature_below_limit", **fields)
        assert report.violated == ("first_violation" in fields)
    else:
        with pytest.raises(ValueError, match=r"violation|restart|fallback"):
            SafetyReport(invariant="temperature_below_limit", **fields)


# Clock, delay and noise


def test_simulated_clock_is_reproducible() -> None:
    clock = SimulatedClock(START, sample_time=0.1)
    assert isinstance(clock, Clock)

    times = []
    for _ in range(4):
        times.append(clock.now())
        clock.advance()

    assert times == [START, after("00.1"), after("00.2"), after("00.3")]
    assert clock.tick == 4
    assert clock.available_at(0.25) == after("00.65")


@pytest.mark.parametrize("sample_time", [0.0, -0.1, nan, inf, 1 / 3, 1e-7])
def test_clock_rejects_a_sample_time_it_cannot_represent(sample_time: float) -> None:
    with pytest.raises(ValueError, match="sample_time"):
        SimulatedClock(START, sample_time=sample_time)


def model(**changes) -> MeasurementModel:
    fields = {
        "units": ("Cel",),
        "covariance": [[0.0]],
        "delay": 0.2,
        "frame_id": "tank",
        "seed": 17,
    }
    return MeasurementModel(**(fields | changes))


def test_late_measurement_is_hidden() -> None:
    clock = SimulatedClock(START, sample_time=0.1)
    sensor, queue = model(), MeasurementQueue()

    seen = []
    for tick in range(5):
        queue.add(
            sensor.measure(
                [10.0 + tick],
                tick=tick,
                observed_at=clock.now(),
                available_at=clock.available_at(sensor.delay),
            )
        )
        newest = queue.latest(clock.now())
        seen.append(None if newest is None else newest.read(units=("Cel",))[0])
        clock.advance()

    # A delay of two samples shows nothing at first and the value of two samples ago later.
    assert seen == [None, None, 10.0, 11.0, 12.0]


def test_measurement_appears_exactly_at_its_available_time() -> None:
    queue = MeasurementQueue()
    late = measurement(available_at=after("00.200000"))
    queue.add(late)

    assert queue.latest(after("00.199999")) is None
    assert queue.latest(after("00.200000")) is late


def test_an_older_measurement_that_arrives_late_does_not_replace_a_newer_one() -> None:
    queue = MeasurementQueue()
    old = measurement(tick=0, observed_at=START, available_at=after("05"))
    new = measurement(tick=1, observed_at=after("01"), available_at=after("02"))
    queue.add(old)
    queue.add(new)

    assert queue.latest(after("03")) is new
    assert queue.latest(after("06")) is new


def test_queue_rejects_a_time_that_runs_backwards() -> None:
    queue = MeasurementQueue()
    queue.latest(after("02"))

    with pytest.raises(ValueError, match="backwards"):
        queue.latest(after("01"))


def test_noise_depends_only_on_seed_and_tick() -> None:
    noisy = model(covariance=[[0.04]])

    def value(sensor: MeasurementModel, tick: int) -> float:
        times = {"observed_at": START, "available_at": START}
        return float(sensor.measure([20.0], tick=tick, **times).value[0])

    forwards = [value(noisy, tick) for tick in range(5)]
    backwards = [value(noisy, tick) for tick in reversed(range(5))]

    assert forwards == backwards[::-1]
    assert len(set(forwards)) == 5
    assert forwards != [value(model(covariance=[[0.04]], seed=18), tick) for tick in range(5)]


def test_noise_has_the_stated_covariance() -> None:
    covariance = np.array([[0.04, 0.03], [0.03, 0.09]])
    noisy = model(units=("Cel", "m"), covariance=covariance)
    times = {"observed_at": START, "available_at": START}

    values = np.array(
        [noisy.measure([20.0, -1.0], tick=tick, **times).value for tick in range(4000)]
    )

    # Four standard errors of 4000 samples are about 6 percent of the standard deviation.
    assert_allclose(values.mean(axis=0), [20.0, -1.0], atol=0.02)
    assert_allclose(np.cov(values.T), covariance, atol=0.01)


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"covariance": [[0.0, 0.0], [0.0, 0.0]]}, "covariance"),
        ({"delay": -0.1}, "delay"),
        ({"delay": 1e-7}, "delay"),
        ({"seed": -1}, "seed"),
        ({"units": ()}, "units"),
        ({"frame_id": " "}, "frame_id"),
    ],
)
def test_invalid_measurement_models_are_rejected(changes, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        model(**changes)


def test_measurement_model_rejects_an_output_with_a_wrong_size() -> None:
    with pytest.raises(ValueError, match="output"):
        model().measure([1.0, 2.0], tick=0, observed_at=START, available_at=START)
