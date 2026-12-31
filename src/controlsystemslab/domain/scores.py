"""Records of metric values and their comparison."""

import re
from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum
from math import inf, isfinite

from bb_contracts import Quantity, RunId

from controlsystemslab.domain.checks import checked_count, checked_name
from controlsystemslab.domain.metrics import UndefinedMetricError

_METRIC_NAME = re.compile(r"[a-z_]+")


@dataclass(frozen=True)
class MetricSpec:
    """Definition of a metric.

    Attributes:
        name: Name of lower case letters and underscores.
        version: Version of the definition, which changes with the formula.
        unit: Unit of the value.
        low: Smallest possible value.
        high: Largest possible value.
        conditions: Values that were fixed before the run, for example the band.
    """

    name: str
    version: int
    unit: str
    low: float = 0.0
    high: float = inf
    conditions: tuple[tuple[str, Quantity], ...] = ()

    def __post_init__(self) -> None:
        if not _METRIC_NAME.fullmatch(self.name):
            raise ValueError(f"name must have lower case letters and underscores: {self.name!r}")
        if checked_count("version", self.version) < 1:
            raise ValueError("version must be at least 1")
        Quantity(0.0, self.unit)
        if not self.low <= self.high:
            raise ValueError(f"the range from {self.low} to {self.high} is empty")
        for name, _ in self.conditions:
            checked_name("condition", name)

    @property
    def ref(self) -> str:
        """Name and version."""
        return f"{self.name}@{self.version}"


@dataclass(frozen=True)
class Interval:
    """Uncertainty of an estimate and the method that gave it."""

    lower: float
    upper: float
    method: str

    def __post_init__(self) -> None:
        if not (isfinite(self.lower) and isfinite(self.upper) and self.lower <= self.upper):
            raise ValueError(f"the interval from {self.lower} to {self.upper} is invalid")
        checked_name("method", self.method)


class ScoreStatus(StrEnum):
    """Whether a metric has a value."""

    OK = "ok"
    UNDEFINED = "undefined"
    FAILED = "failed"


@dataclass(frozen=True)
class Score:
    """Value of a metric, or the reason why there is none.

    Attributes:
        run_id: Run that was scored.
        metric: Definition of the metric.
        horizon: Duration of the run in seconds.
        status: `undefined` is a property of a valid run, `failed` a technical error.
        estimate: Value, given exactly if the status is `ok`.
        reason: Why there is no value, given exactly if the status is not `ok`.
        n: Number of cases behind the value. A single run is one case.
        stratum: Part of the population.
        interval: Uncertainty, None if it was not determined.
    """

    run_id: RunId
    metric: MetricSpec
    horizon: float
    status: ScoreStatus
    estimate: float | None = None
    reason: str | None = None
    n: int = 1
    stratum: str = "all"
    interval: Interval | None = None

    def __post_init__(self) -> None:
        if not 0 < self.horizon < inf:
            raise ValueError(f"horizon must be positive and finite, got {self.horizon}")
        checked_name("stratum", self.stratum)
        valid = self.status is ScoreStatus.OK
        if valid != (self.estimate is not None):
            raise ValueError("an estimate must be given exactly if the status is ok")
        if valid == (self.reason is not None):
            raise ValueError("a reason must be given exactly if the status is not ok")
        if self.reason is not None:
            checked_name("reason", self.reason)
        if checked_count("n", self.n) < 1 and valid:
            raise ValueError("n must be at least 1 for an estimate")
        if self.interval is not None and not valid:
            raise ValueError("an interval needs an estimate")
        if self.estimate is not None and not (
            isfinite(self.estimate) and self.metric.low <= self.estimate <= self.metric.high
        ):
            raise ValueError(f"{self.estimate} is outside the range of {self.metric.ref}")

    def minimal_form(self) -> dict[str, str | int | float | None]:
        """Return the fields of `examples/metric-record.schema.json`.

        The form has no reason, unit, horizon, stratum or interval.
        """
        return {
            "run_id": str(self.run_id),
            "metric": self.metric.ref,
            "n": self.n,
            "estimate": self.estimate,
            "status": self.status.value,
        }


def evaluate(
    metric: MetricSpec, compute: Callable[[], float], *, run_id: RunId, horizon: float
) -> Score:
    """Compute a metric of one run and record a missing value with its reason.

    A value that is not finite is recorded as failed. Exceptions other than
    UndefinedMetricError are errors of the program or its input and pass through.

    Raises:
        ValueError: If the value is outside the range of the metric.
    """
    try:
        value = compute()
    except UndefinedMetricError as error:
        return Score(run_id, metric, horizon, ScoreStatus.UNDEFINED, reason=error.reason)
    if not isfinite(value):
        return Score(run_id, metric, horizon, ScoreStatus.FAILED, reason="not_finite")
    return Score(run_id, metric, horizon, ScoreStatus.OK, estimate=value)


def difference(candidate: Score, baseline: Score) -> float | None:
    """Return candidate minus baseline, or None if one of them has no value.

    Raises:
        ValueError: If metric, version, unit, conditions, horizon or stratum differ.
    """
    for field in ("metric", "horizon", "stratum"):
        one, other = getattr(candidate, field), getattr(baseline, field)
        if one != other:
            raise ValueError(f"scores with a different {field} are not compared: {one}, {other}")
    if candidate.estimate is None or baseline.estimate is None:
        return None
    return candidate.estimate - baseline.estimate
