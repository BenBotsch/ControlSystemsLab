"""Scores a recorded run with a plan that was fixed before the run.

The scorer is the only part that reads the reference values of a run.
"""

from collections.abc import Callable
from dataclasses import dataclass
from functools import partial
from math import inf, isfinite

import numpy as np
from bb_contracts import Quantity, RunId

from controlsystemslab.application.run_study import StudyRun
from controlsystemslab.domain.arrays import Vector
from controlsystemslab.domain.checks import checked_count, exact_duration
from controlsystemslab.domain.metrics import (
    UndefinedMetricError,
    checked_window,
    control_effort,
    integral_absolute_error,
    integral_squared_error,
    integral_time_absolute_error,
    overshoot,
    rise_time,
    settling_time,
    steady_state_error,
)
from controlsystemslab.domain.records import SafetyReport
from controlsystemslab.domain.scores import MetricSpec, Score, ScoreStatus, evaluate
from controlsystemslab.domain.simulation.closed_loop import LoopSetup


@dataclass(frozen=True)
class OutputLimit:
    """Permitted range of an output. A value on the limit is permitted."""

    output: int
    low: float = -inf
    high: float = inf

    def __post_init__(self) -> None:
        checked_count("output", self.output)
        if not self.low <= self.high or not (isfinite(self.low) or isfinite(self.high)):
            raise ValueError(f"the limit from {self.low} to {self.high} is invalid")


@dataclass(frozen=True)
class ScoringPlan:
    """Choices that are fixed before a run.

    Attributes:
        band: Permitted absolute error of a settled output, in the unit of the output.
        hold: Seconds the output has to stay within the band. The steady-state error
            is averaged over the same time at the end of the run.
        output: Index of the scored output.
        set_point: Index of the set point that belongs to the output.
        action: Index of the scored actuator.
        output_limits: Limits that are checked apart from the scores.
    """

    band: float
    hold: float
    output: int = 0
    set_point: int = 0
    action: int = 0
    output_limits: tuple[OutputLimit, ...] = ()

    def __post_init__(self) -> None:
        for field in ("band", "hold"):
            if not 0 < getattr(self, field) < inf:
                raise ValueError(f"{field} must be positive and finite")
        for field in ("output", "set_point", "action"):
            checked_count(field, getattr(self, field))


@dataclass(frozen=True)
class ScoreReport:
    """Limits and scores of a run. The limits come first and are no score.

    Attributes:
        safety: One report per limit of the plan, None if the run was aborted.
        scores: One score per metric, also if it has no value.
    """

    safety: tuple[SafetyReport, ...] | None
    scores: tuple[Score, ...]

    @property
    def within_limits(self) -> bool | None:
        """Whether all limits were kept, None if none was checked.

        Only a run with True may enter a comparison of quality against effort.
        """
        if not self.safety:
            return None
        return not any(report.violated for report in self.safety)


def score_run(setup: LoopSetup, run: StudyRun, plan: ScoringPlan, *, run_id: RunId) -> ScoreReport:
    """Check the limits and compute all metrics of a run.

    The integrals use the samples at which a decision was made. The metrics of the
    step response and the limits also use the output after the last decision.

    Raises:
        ValueError: If the plan does not fit the setup or the run has other set points or
            another sample time.
    """
    specs = _metric_specs(setup, plan)
    if not np.array_equal([known.set_point for known in run.inputs], np.asarray(setup.set_points)):
        raise ValueError("the run has other set points than the setup")
    period = exact_duration("sample_time", setup.sample_time)
    times = [known.decided_at.moment for known in run.inputs]
    if any(time - times[0] != tick * period for tick, time in enumerate(times)):
        raise ValueError(f"the run has another sample time than {setup.sample_time}")
    outputs = run.reference_outputs[:, plan.output]
    set_points = np.asarray(setup.set_points, dtype=np.float64)[:, plan.set_point]
    actions = np.array([trace.action.executed[plan.action] for trace in run.traces])
    error = set_points - outputs[:-1]
    dt = setup.sample_time

    def on_step(metric: Callable[[Vector, float], float]) -> float:
        if (set_points != set_points[0]).any():
            raise UndefinedMetricError("set_point_not_constant")
        return metric(outputs, float(set_points[0]))

    def overshoot_of_step(values: Vector, target: float) -> float:
        start = float(values[0])
        if start == target:
            raise UndefinedMetricError("no_step")
        return overshoot(values - start, final_value=target - start)

    computations: dict[str, Callable[[], float]] = {
        "integral_absolute_error": partial(integral_absolute_error, error, sample_time=dt),
        "integral_squared_error": partial(integral_squared_error, error, sample_time=dt),
        "integral_time_absolute_error": partial(
            integral_time_absolute_error, error, sample_time=dt
        ),
        "control_effort": partial(control_effort, actions, sample_time=dt),
        "rise_time": lambda: on_step(
            lambda y, r: rise_time(y, start=float(y[0]), target=r, sample_time=dt)
        ),
        "overshoot": lambda: on_step(overshoot_of_step),
        "settling_time": lambda: on_step(
            lambda y, r: settling_time(r - y, sample_time=dt, band=plan.band, hold=plan.hold)
        ),
        "steady_state_error": lambda: on_step(
            lambda y, r: steady_state_error(r - y, sample_time=dt, band=plan.band, window=plan.hold)
        ),
    }
    horizon = _horizon(setup)
    return ScoreReport(
        safety=tuple(_check_limit(setup, run, limit) for limit in plan.output_limits),
        scores=tuple(
            evaluate(spec, computations[spec.name], run_id=run_id, horizon=horizon)
            for spec in specs
        ),
    )


def failed_report(
    setup: LoopSetup, plan: ScoringPlan, *, run_id: RunId, reason: str
) -> ScoreReport:
    """Return the report of a run that was aborted by a technical error.

    The run stays visible in a comparison, with the planned horizon.

    Raises:
        ValueError: If the plan does not fit the setup or the reason is no valid name.
    """
    horizon = _horizon(setup)
    return ScoreReport(
        safety=None,
        scores=tuple(
            Score(run_id, spec, horizon, ScoreStatus.FAILED, reason=reason)
            for spec in _metric_specs(setup, plan)
        ),
    )


def _horizon(setup: LoopSetup) -> float:
    """Return the duration without the rounding of 3 * 0.1, so equal ones are equal."""
    period = exact_duration("sample_time", setup.sample_time)
    decisions: int = np.shape(setup.set_points)[0]
    return (decisions * period).total_seconds()


def _metric_specs(setup: LoopSetup, plan: ScoringPlan) -> tuple[MetricSpec, ...]:
    """Return the metrics of a plan in the order of the report and check the plan."""
    decisions, set_points = np.shape(setup.set_points)
    outputs = len(setup.sensor.units)
    sizes = [
        ("output", plan.output, outputs),
        ("set_point", plan.set_point, set_points),
        ("action", plan.action, len(setup.action_units)),
        *(("output", limit.output, outputs) for limit in plan.output_limits),
    ]
    for field, index, size in sizes:
        if index >= size:
            raise ValueError(f"{field} {index} does not exist, there are {size}")
    checked_window("hold", plan.hold, sample_time=setup.sample_time, samples=decisions + 1)

    unit = setup.sensor.units[plan.output]
    # Two channels can have the same unit, but their scores are not comparable.
    channels = (
        ("output", Quantity(float(plan.output), "1")),
        ("set_point", Quantity(float(plan.set_point), "1")),
    )
    actuator = (("action", Quantity(float(plan.action), "1")),)
    band = ("band", Quantity(plan.band, unit))
    settled = (*channels, band, ("hold", Quantity(plan.hold, "s")))
    steady = (*channels, band, ("window", Quantity(plan.hold, "s")))
    effort_unit = _integral_unit(setup.action_units[plan.action], power=2)
    rows = (
        ("integral_absolute_error", _integral_unit(unit), channels),
        ("integral_squared_error", _integral_unit(unit, power=2), channels),
        ("integral_time_absolute_error", _integral_unit(unit, time="s2"), channels),
        ("control_effort", effort_unit, actuator),
        ("rise_time", "s", channels),
        ("overshoot", "1", channels),
        ("settling_time", "s", settled),
        ("steady_state_error", unit, steady),
    )
    return tuple(MetricSpec(name, 1, text, conditions=given) for name, text, given in rows)


def _integral_unit(unit: str, *, power: int = 1, time: str = "s") -> str:
    """Return the unit of an integral over time, for example `K2.s`."""
    if unit == "1":
        return time
    base = unit if unit.isalpha() else f"({unit})"
    return f"{base}{power if power > 1 else ''}.{time}"


def _check_limit(setup: LoopSetup, run: StudyRun, limit: OutputLimit) -> SafetyReport:
    """Return the smallest margin of an output and the first fallback of the run."""
    values = run.reference_outputs[:, limit.output]
    margins = np.minimum(limit.high - values, values - limit.low)
    violations = np.flatnonzero(margins < 0)
    missing = [trace.action.requested is None for trace in run.traces]
    fallback = missing.index(True) if True in missing else None
    restart = None
    if fallback is not None and False in missing[fallback:]:
        restart = missing.index(False, fallback)
    return SafetyReport(
        invariant=f"output.{limit.output}_within_limits",
        smallest_margin=Quantity(float(margins.min()), setup.sensor.units[limit.output]),
        first_violation=int(violations[0]) if violations.size else None,
        fallback=fallback,
        restart=restart,
    )
