"""Control quality with hand-calculated values, undefined cases and comparisons."""

import json
import re
from dataclasses import replace
from math import inf, nan
from pathlib import Path

import numpy as np
import pytest
from bb_contracts import Quantity, RunId, Timestamp

from controlsystemslab.adapters.simulated_clock import SimulatedClock
from controlsystemslab.application.run_study import first_difference, run_study
from controlsystemslab.application.score_run import (
    OutputLimit,
    ScoringPlan,
    failed_report,
    score_run,
)
from controlsystemslab.domain.controllers.pi import PiSettings, pi_step
from controlsystemslab.domain.measurements import MeasurementModel
from controlsystemslab.domain.metrics import (
    UndefinedMetricError,
    control_effort,
    integral_absolute_error,
    integral_squared_error,
    integral_time_absolute_error,
    rise_time,
    settling_time,
    steady_state_error,
)
from controlsystemslab.domain.plants.linear import discretise, linear_system
from controlsystemslab.domain.plants.pt1 import pt1
from controlsystemslab.domain.scores import (
    Interval,
    MetricSpec,
    Score,
    ScoreStatus,
    difference,
    evaluate,
)
from controlsystemslab.domain.simulation.closed_loop import LoopSetup
from controlsystemslab.domain.simulation.loop import Limits
from controlsystemslab.domain.simulation.reference_loop import run_reference_loop
from controlsystemslab.domain.simulation.roles import NoActionError
from controlsystemslab.domain.specs import DisturbanceKind, DisturbanceSpec

SCHEMA = Path(__file__).resolve().parents[2] / "examples" / "metric-record.schema.json"
START = Timestamp.from_json("2026-01-05T00:00:00Z")
RUN = RunId("run-1")

# Integrals. The sample time is 0.5 s, so the samples are at 0, 0.5, 1 and 1.5 s.

ERROR = [2.0, -1.0, 1.0, 0.0]


def test_iae_hand_value() -> None:
    assert integral_absolute_error(ERROR, sample_time=0.5) == (2 + 1 + 1 + 0) * 0.5


def test_ise_hand_value() -> None:
    assert integral_squared_error(ERROR, sample_time=0.5) == (4 + 1 + 1 + 0) * 0.5


def test_itae_hand_value() -> None:
    expected = (0 * 2 + 0.5 * 1 + 1 * 1 + 1.5 * 0) * 0.5
    assert integral_time_absolute_error(ERROR, sample_time=0.5) == expected


def test_control_effort_hand_value() -> None:
    assert control_effort([1.0, -2.0, 0.0, 3.0], sample_time=0.5) == (1 + 4 + 0 + 9) * 0.5


# Step response


def test_rise_time_hand_value() -> None:
    # The response passes 2 at 0.5 s and 10 at 3.5 s.
    assert rise_time([1, 3, 7, 9, 11], start=1.0, target=11.0, sample_time=1.0) == 3.0
    # A step downwards has the same rise time.
    assert rise_time([11, 9, 5, 3, 1], start=11.0, target=1.0, sample_time=1.0) == 3.0


def test_rise_time_of_a_jump_is_the_share_of_one_sample() -> None:
    assert rise_time([0, 1, 1], start=0.0, target=1.0, sample_time=1.0) == pytest.approx(0.8)


def test_rise_time_counts_the_first_passage() -> None:
    values = [0, 1, 0, 1]
    assert rise_time(values, start=0.0, target=1.0, sample_time=1.0) == pytest.approx(0.8)


@pytest.mark.parametrize(
    ("values", "target", "reason"),
    [([0, 0.5, 0.89], 1.0, "level_not_reached"), ([0, 0, 0], 0.0, "no_step")],
)
def test_rise_time_can_be_undefined(values, target: float, reason: str) -> None:
    with pytest.raises(UndefinedMetricError, match=reason):
        rise_time(values, start=0.0, target=target, sample_time=1.0)


def test_leaving_the_band_is_not_settled() -> None:
    # The error enters the band at 1 s, leaves it and stays inside from 2 s.
    error = [10, 3, 0.5, -3, 0.5, 0.2, 0.1]
    assert settling_time(error, sample_time=0.5, band=1.0, hold=1.0) == 2.0


def test_settling_includes_the_edge_of_the_band() -> None:
    assert settling_time([2, 1, -1, 1], sample_time=1.0, band=1.0, hold=2.0) == 1.0
    assert settling_time([0, 0, 0], sample_time=1.0, band=1.0, hold=2.0) == 0.0


@pytest.mark.parametrize(
    "error",
    [
        [10, 5, 3, 2],  # never inside
        [10, 0.5, 0.5, 2],  # outside at the end
        [10, 5, 3, 0.5],  # inside for less than the hold time
    ],
)
def test_never_settled_is_flagged(error) -> None:
    with pytest.raises(UndefinedMetricError, match="not_settled"):
        settling_time(error, sample_time=1.0, band=1.0, hold=1.0)


def test_steady_state_error_hand_value() -> None:
    # The last second has the samples 0.4, 0.2 and 0.3.
    error = [9, 5, 0.4, 0.2, 0.3]
    result = steady_state_error(error, sample_time=0.5, band=0.1, window=1.0)
    assert result == pytest.approx(0.3)
    negative = [-value for value in error]
    assert steady_state_error(negative, sample_time=0.5, band=0.1, window=1.0) == result


def test_steady_state_error_is_defined_outside_the_band() -> None:
    assert steady_state_error([9, 5, 5, 5], sample_time=1.0, band=0.1, window=2.0) == 5.0


def test_steady_state_error_of_a_moving_response_is_undefined() -> None:
    with pytest.raises(UndefinedMetricError, match="not_steady"):
        steady_state_error([9, 5, 4, 3], sample_time=1.0, band=0.9, window=2.0)


@pytest.mark.parametrize(
    ("compute", "message"),
    [
        (lambda: integral_absolute_error([], sample_time=1.0), "error"),
        (lambda: integral_absolute_error([nan], sample_time=1.0), "error"),
        (lambda: integral_absolute_error([[1.0]], sample_time=1.0), "error"),
        (lambda: integral_squared_error([1.0], sample_time=0.0), "sample_time"),
        (lambda: integral_time_absolute_error([1.0], sample_time=inf), "sample_time"),
        (lambda: control_effort([1.0], sample_time=nan), "sample_time"),
        (lambda: rise_time([1.0], start=0.0, target=nan, sample_time=1.0), "target"),
        (lambda: settling_time([1.0, 1.0], sample_time=1.0, band=0.0, hold=1.0), "band"),
        (lambda: settling_time([1.0, 1.0], sample_time=1.0, band=1.0, hold=0.5), "hold"),
        (lambda: settling_time([1.0, 1.0], sample_time=1.0, band=1.0, hold=0.0), "hold"),
        (lambda: settling_time([1.0, 1.0], sample_time=1.0, band=1.0, hold=2.0), "hold"),
        (lambda: steady_state_error([1.0], sample_time=1.0, band=1.0, window=1.0), "window"),
    ],
)
def test_invalid_input_is_an_error_and_not_undefined(compute, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        compute()


# Metric records

IAE = MetricSpec("integral_absolute_error", 1, "K.s")


def score(value: float = 2.0, **changes) -> Score:
    options = {
        "run_id": RUN,
        "metric": IAE,
        "horizon": 20.0,
        "status": ScoreStatus.OK,
        "estimate": value,
    }
    return Score(**(options | changes))


def undefined() -> float:
    raise UndefinedMetricError("not_settled")


def test_undefined_differs_from_error() -> None:
    missing = evaluate(IAE, undefined, run_id=RUN, horizon=20.0)
    broken = evaluate(IAE, lambda: inf, run_id=RUN, horizon=20.0)

    assert (missing.status, missing.reason) == (ScoreStatus.UNDEFINED, "not_settled")
    assert (broken.status, broken.reason) == (ScoreStatus.FAILED, "not_finite")
    assert missing.estimate is broken.estimate is None
    # A programming error is no result.
    with pytest.raises(ZeroDivisionError):
        evaluate(IAE, lambda: 1 / 0, run_id=RUN, horizon=20.0)


@pytest.mark.parametrize(
    ("build", "message"),
    [
        (lambda: score(None), "estimate"),
        (lambda: score(status=ScoreStatus.FAILED, reason="x"), "estimate"),
        (lambda: score(None, status=ScoreStatus.UNDEFINED), "reason"),
        (lambda: score(reason="not_settled"), "reason"),
        (lambda: score(nan), "range"),
        (lambda: score(-0.1), "range"),
        (lambda: score(2.0, metric=replace(IAE, high=1.0)), "range"),
        (lambda: score(horizon=0.0), "horizon"),
        (lambda: score(n=0), "n must"),
        (lambda: score(n=-1), "n must"),
        (lambda: score(stratum=""), "stratum"),
        (
            lambda: score(
                None,
                status=ScoreStatus.UNDEFINED,
                reason="not_settled",
                interval=Interval(3.0, 4.0, "bootstrap"),
            ),
            "interval",
        ),
        (lambda: Interval(2.0, 1.0, "bootstrap"), "interval"),
        (lambda: Interval(1.0, nan, "bootstrap"), "interval"),
        (lambda: Interval(1.0, 2.0, ""), "method"),
        (lambda: replace(IAE, name="IAE"), "name"),
        (lambda: replace(IAE, version=0), "version"),
        (lambda: replace(IAE, unit=""), "unit"),
        (lambda: replace(IAE, low=2.0, high=1.0), "range"),
    ],
)
def test_inconsistent_records_are_rejected(build, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        build()


def test_minimal_form_follows_the_schema() -> None:
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    records = [
        score(interval=Interval(1.0, 3.0, "bootstrap")).minimal_form(),
        evaluate(IAE, undefined, run_id=RUN, horizon=20.0).minimal_form(),
        evaluate(IAE, lambda: inf, run_id=RUN, horizon=20.0).minimal_form(),
    ]

    for record in records:
        assert set(record) == set(schema["required"]) == set(schema["properties"])
        assert re.fullmatch(schema["properties"]["metric"]["pattern"], record["metric"])
        assert (record["status"] == "ok") == (record["estimate"] is not None)
    assert [record["status"] for record in records] == schema["properties"]["status"]["enum"]
    assert json.loads(json.dumps(records[0])) == {
        "run_id": "run-1",
        "metric": "integral_absolute_error@1",
        "n": 1,
        "estimate": 2.0,
        "status": "ok",
    }


def test_difference_is_candidate_minus_reference() -> None:
    assert difference(score(1.5), score(2.0, run_id=RunId("run-2"))) == -0.5


@pytest.mark.parametrize(
    "changes",
    [
        {"horizon": 10.0},
        {"metric": replace(IAE, unit="mK.s")},
        {"metric": replace(IAE, name="integral_squared_error")},
        {"metric": replace(IAE, version=2)},
        {"metric": replace(IAE, conditions=(("band", Quantity(0.1, "K")),))},
        {"stratum": "winter"},
    ],
)
def test_incompatible_horizon_rejected(changes) -> None:
    with pytest.raises(ValueError, match="compared"):
        difference(score(), score(**changes))


def test_a_missing_value_has_no_difference() -> None:
    missing = evaluate(IAE, undefined, run_id=RUN, horizon=20.0)

    assert difference(missing, score()) is None
    assert difference(score(), missing) is None


# Score of a run


class Pi:
    def __init__(self, settings: PiSettings, failures: tuple[int, ...] = ()) -> None:
        self.settings, self.failures = settings, failures

    def reset(self) -> None:
        self.integral = 0.0

    def step(self, information, estimate):
        if information.tick in self.failures:
            raise NoActionError("infeasible")
        output = information.measurement.value[0]
        result = pi_step(float(information.set_point[0] - output), self.integral, self.settings)
        self.integral = result.integral
        return [result.requested]


def setup(*, kp: float = 1.5, ki: float = 0.8, failures=(), **changes) -> LoopSetup:
    options = {
        "plant": discretise(pt1(gain=1.0, tau=2.0), 0.1),
        "initial_state": [0.0],
        "sample_time": 0.1,
        "set_points": np.ones((200, 1)),
        "sensor": MeasurementModel(("K",), [[0.0]], 0.0, "plant", 1),
        "controller": Pi(PiSettings(kp, ki, 0.1, 0.0, 1.2), failures),
        "action_units": ("kW",),
        "limits": Limits([0.0], [1.2]),
        "fallback": [0.0],
    }
    return LoopSetup(**(options | changes))


PLAN = ScoringPlan(band=0.02, hold=1.0)


def report(configuration: LoopSetup, plan: ScoringPlan = PLAN):
    run = run_study(configuration, SimulatedClock(START, sample_time=0.1))
    return score_run(configuration, run, plan, run_id=RUN)


def by_name(result) -> dict[str, Score]:
    return {item.metric.name: item for item in result.scores}


def test_scores_of_a_run_match_the_reference_loop() -> None:
    scores = by_name(report(setup()))
    reference = run_reference_loop()

    assert scores["integral_absolute_error"].estimate == pytest.approx(reference.iae, abs=1e-12)
    assert scores["control_effort"].estimate == pytest.approx(reference.effort, abs=1e-12)
    assert all(item.status is ScoreStatus.OK for item in scores.values())
    assert {item.horizon for item in scores.values()} == {20.0}
    assert {name: item.metric.unit for name, item in scores.items()} == {
        "integral_absolute_error": "K.s",
        "integral_squared_error": "K2.s",
        "integral_time_absolute_error": "K.s2",
        "control_effort": "kW2.s",
        "rise_time": "s",
        "overshoot": "1",
        "settling_time": "s",
        "steady_state_error": "K",
    }


def test_a_run_uses_the_true_output_and_not_the_noisy_measurement() -> None:
    noisy = MeasurementModel(("K",), [[0.5]], 0.0, "plant", 1)
    configuration = setup(sensor=noisy)
    run = run_study(configuration, SimulatedClock(START, sample_time=0.1))
    scores = by_name(score_run(configuration, run, PLAN, run_id=RUN))

    expected = np.abs(1.0 - run.reference_states[:-1, 0]).sum() * 0.1
    assert scores["integral_absolute_error"].estimate == pytest.approx(expected)


def test_an_output_disturbance_belongs_to_the_scored_output() -> None:
    offset = DisturbanceSpec(
        kind=DisturbanceKind.STEP,
        channel="output.0",
        start=1.0,
        end=2.0,
        intensity=Quantity(0.5, "K"),
    )
    configuration = setup(disturbances=(offset,))
    run = run_study(configuration, SimulatedClock(START, sample_time=0.1))
    shift = run.reference_outputs[:, 0] - run.reference_states[:, 0]

    assert np.flatnonzero(shift).tolist() == list(range(10, 20))
    measured = [known.measurement.value[0] for known in run.inputs]
    assert run.reference_outputs[:-1, 0].tolist() == measured


def test_a_different_last_output_is_a_difference() -> None:
    run = run_study(setup(), SimulatedClock(START, sample_time=0.1))
    outputs = run.reference_outputs.copy()
    outputs[-1] += 1.0

    assert first_difference(run, replace(run, reference_outputs=outputs)) == 200


def test_scores_of_different_channels_are_not_compared() -> None:
    first = by_name(report(setup()))["control_effort"]
    other = replace(first.metric, conditions=(("action", Quantity(1.0, "1")),))

    with pytest.raises(ValueError, match="compared"):
        difference(first, replace(first, metric=other))


def test_a_run_that_never_reaches_the_band_is_marked() -> None:
    # A proportional controller leaves an error of 1 / (1 + 1).
    scores = by_name(report(setup(kp=1.0, ki=0.0)))

    assert scores["settling_time"].status is ScoreStatus.UNDEFINED
    assert scores["settling_time"].reason == "not_settled"
    assert scores["rise_time"].reason == "level_not_reached"
    assert scores["overshoot"].estimate == 0.0
    assert scores["steady_state_error"].estimate == pytest.approx(0.5, abs=1e-6)


def test_a_moving_set_point_has_no_step_metrics() -> None:
    set_points = np.vstack([np.ones((100, 1)), np.full((100, 1), 0.5)])
    scores = by_name(report(setup(set_points=set_points)))

    names = {"rise_time", "overshoot", "settling_time", "steady_state_error"}
    assert {name for name, item in scores.items() if item.status is ScoreStatus.UNDEFINED} == names
    assert {scores[name].reason for name in names} == {"set_point_not_constant"}


def test_a_start_at_the_set_point_has_no_step() -> None:
    scores = by_name(report(setup(initial_state=[1.0])))

    assert scores["rise_time"].reason == scores["overshoot"].reason == "no_step"
    assert scores["settling_time"].status is ScoreStatus.OK


def test_limit_violations_are_listed_apart_from_the_scores() -> None:
    limits = (OutputLimit(0, high=0.5), OutputLimit(0, low=0.0))
    result = report(setup(), replace(PLAN, output_limits=limits))

    broken, kept = result.safety
    assert broken.invariant == "output.0_within_limits"
    assert broken.violated
    assert broken.smallest_margin.value < -0.4
    assert broken.smallest_margin.unit == "K"
    assert not kept.violated
    # The state starts exactly on the limit, which is permitted.
    assert kept.smallest_margin.value == 0.0
    assert result.within_limits is False
    assert report(setup(), replace(PLAN, output_limits=limits[1:])).within_limits is True
    # Without a limit nothing was checked, which is no approval.
    assert report(setup()).within_limits is None
    # The scores do not hide the violation, and the violation does not change them.
    assert result.scores == report(setup()).scores


def test_a_violation_after_the_last_decision_is_found() -> None:
    configuration = setup(set_points=np.ones((10, 1)))
    run = run_study(configuration, SimulatedClock(START, sample_time=0.1))
    limit = OutputLimit(0, high=float(run.reference_outputs[-2, 0]))
    plan = replace(PLAN, output_limits=(limit,))

    assert score_run(configuration, run, plan, run_id=RUN).safety[0].first_violation == 10


def test_fallback_and_restart_appear_in_the_safety_report() -> None:
    plan = replace(PLAN, output_limits=(OutputLimit(0, high=2.0),))

    first = report(setup(failures=(3, 4, 9)), plan).safety[0]
    assert (first.fallback, first.restart) == (3, 5)
    last = report(setup(failures=(199,)), plan).safety[0]
    assert (last.fallback, last.restart) == (199, None)
    none = report(setup(), plan).safety[0]
    assert (none.fallback, none.restart) == (None, None)


def test_an_aborted_run_keeps_its_place_in_the_report() -> None:
    plan = replace(PLAN, output_limits=(OutputLimit(0, high=2.0),))
    result = failed_report(setup(), plan, run_id=RUN, reason="state_not_finite")

    complete = report(setup(), plan)
    assert [item.metric for item in result.scores] == [item.metric for item in complete.scores]
    assert {item.status for item in result.scores} == {ScoreStatus.FAILED}
    assert {item.reason for item in result.scores} == {"state_not_finite"}
    # Nothing is known about the limits, which differs from a run without a violation.
    assert result.safety is None
    assert result.within_limits is None


def test_an_overflow_is_a_technical_error() -> None:
    plant = discretise(linear_system([[0.0]], [[1.0]], [[1.0]]), 0.1)
    result = by_name(report(setup(plant=plant, initial_state=[1e200])))

    assert result["integral_squared_error"].reason == "not_finite"
    assert result["integral_squared_error"].status is ScoreStatus.FAILED
    assert result["integral_absolute_error"].status is ScoreStatus.OK


def test_composed_units_are_kept_apart_by_parentheses() -> None:
    sensor = MeasurementModel(("m/s",), [[0.0]], 0.0, "plant", 1)
    units = {name: item.metric.unit for name, item in by_name(report(setup(sensor=sensor))).items()}

    assert units["integral_absolute_error"] == "(m/s).s"
    assert units["integral_squared_error"] == "(m/s)2.s"


@pytest.mark.parametrize(
    ("build", "message"),
    [
        (lambda: ScoringPlan(band=0.0, hold=1.0), "band"),
        (lambda: ScoringPlan(band=1.0, hold=nan), "hold"),
        (lambda: ScoringPlan(band=1.0, hold=1.0, output=-1), "output"),
        (lambda: OutputLimit(0), "limit"),
        (lambda: OutputLimit(0, low=2.0, high=1.0), "limit"),
        (lambda: OutputLimit(0, low=nan), "limit"),
        (lambda: report(setup(), replace(PLAN, output=1)), "output"),
        (lambda: report(setup(), replace(PLAN, set_point=1)), "set_point"),
        (lambda: report(setup(), replace(PLAN, action=1)), "action"),
        (lambda: report(setup(), replace(PLAN, output_limits=(OutputLimit(1, high=1.0),))), "out"),
        (lambda: report(setup(), replace(PLAN, hold=0.05)), "hold"),
        (lambda: report(setup(), replace(PLAN, hold=30.0)), "hold"),
        (lambda: failed_report(setup(), PLAN, run_id=RUN, reason=""), "reason"),
    ],
)
def test_invalid_plans_are_rejected(build, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        build()


def test_setup_and_run_must_belong_together() -> None:
    run = run_study(setup(), SimulatedClock(START, sample_time=0.1))

    with pytest.raises(ValueError, match="set points"):
        score_run(setup(set_points=np.ones((100, 1))), run, PLAN, run_id=RUN)


def test_the_same_duration_is_comparable_for_another_sample_time() -> None:
    # In binary fractions 3 * 0.1 differs from 30 * 0.01.
    scores = []
    for sample_time, steps in ((0.1, 3), (0.01, 30)):
        configuration = setup(
            plant=discretise(pt1(gain=1.0, tau=2.0), sample_time),
            sample_time=sample_time,
            set_points=np.ones((steps, 1)),
        )
        run = run_study(configuration, SimulatedClock(START, sample_time=sample_time))
        plan = ScoringPlan(band=0.02, hold=0.1)
        scores.append(score_run(configuration, run, plan, run_id=RUN).scores[0])
        assert failed_report(configuration, plan, run_id=RUN, reason="x").scores[0].horizon == 0.3

    assert difference(*scores) is not None


def test_a_run_with_another_sample_time_is_rejected() -> None:
    run = run_study(setup(), SimulatedClock(START, sample_time=0.1))
    other = setup(plant=discretise(pt1(gain=1.0, tau=2.0), 0.05), sample_time=0.05)

    with pytest.raises(ValueError, match="sample time"):
        score_run(other, run, PLAN, run_id=RUN)
