"""Cases of a dataset on which strategies are run and compared.

The group of a case is its plant. Groups are never split between partitions, so a
strategy that was tuned on one partition has not seen the plants of another one.
"""

from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass

import numpy as np
from bb_contracts import CaseId, DatasetManifest, GroupId, Quantity, Reference, SplitManifest
from numpy.typing import ArrayLike

from controlsystemslab.domain.arrays import checked_array
from controlsystemslab.domain.checks import exact_duration
from controlsystemslab.domain.json_values import (
    bounds,
    integer,
    items,
    number,
    object_fields,
    text,
)
from controlsystemslab.domain.plants.models import plant_from_json
from controlsystemslab.domain.specs import DisturbanceKind, DisturbanceSpec, PlantSpec

SCHEMA = Reference("controlsystemslab.scenario", 1)
GROUP_KEY = "plant_trial"

# A run is kept in memory, so its length is limited before anything is allocated.
MAX_STEPS = 1_000_000


@dataclass(frozen=True, eq=False)
class Scenario:
    """One case with one actuator and one output, both without a unit.

    A strategy gets none of these fields directly. The seed belongs to the run.

    Attributes:
        case_id: Name of the case in the dataset.
        group: Name of the plant, which must not appear in two partitions.
        plant: Description of the plant, which starts from rest.
        sample_time: Seconds between two decisions.
        set_points: One row per decision.
        low: Lower actuator limit.
        high: Upper actuator limit.
        fallback: Action without a request.
        variance: Variance of the sensor noise.
        delay: Seconds between observation and availability of a measurement.
        disturbances: Disturbances of actuator and output.
    """

    case_id: CaseId
    group: GroupId
    plant: PlantSpec
    sample_time: float
    set_points: ArrayLike
    low: float
    high: float
    fallback: float
    variance: float
    delay: float
    disturbances: tuple[DisturbanceSpec, ...]

    def __post_init__(self) -> None:
        steps = np.shape(self.set_points)[0]
        object.__setattr__(
            self, "set_points", checked_array("set_points", self.set_points, (steps, 1))
        )
        period = exact_duration("sample_period_s", self.sample_time)
        if not period:
            raise ValueError("sample_period_s must be positive")
        if not self.low <= self.fallback <= self.high:
            raise ValueError(f"fallback must be in [{self.low}, {self.high}], got {self.fallback}")
        if self.variance < 0:
            raise ValueError(f"variance must not be negative, got {self.variance}")
        # A value that nobody can see or that has no effect is an error in the case.
        if exact_duration("delay_s", self.delay) > (steps - 1) * period:
            raise ValueError(f"with a delay of {self.delay} s a measurement is never available")
        for disturbance in self.disturbances:
            if disturbance.start > ((steps - 1) * period).total_seconds():
                raise ValueError(f"the disturbance from {disturbance.start} s on never acts")


def scenarios_from_json(data: object) -> tuple[Scenario, ...]:
    """Check a parsed dataset and convert it.

    Raises:
        ValueError: If a field is missing, unknown or malformed, a case appears twice
            or groups and plants do not belong together one to one.
    """
    fields = object_fields("dataset", data, "schema", "cases")
    if fields["schema"] != str(SCHEMA):
        raise ValueError(f"unknown schema {fields['schema']!r}, expected {SCHEMA}")
    scenarios = tuple(_scenario(case) for case in items("cases", fields["cases"]))
    if not scenarios:
        raise ValueError("the dataset has no cases")
    case_id, count = Counter(scenario.case_id for scenario in scenarios).most_common(1)[0]
    if count > 1:
        raise ValueError(f"the case {case_id} appears twice")
    plants: dict[GroupId, PlantSpec] = {}
    for scenario in scenarios:
        if plants.setdefault(scenario.group, scenario.plant) != scenario.plant:
            raise ValueError(f"the group {scenario.group} has different plants")
    groups = list(plants.items())
    for position, (group, plant) in enumerate(groups):
        for other, other_plant in groups[:position]:
            if plant == other_plant:
                raise ValueError(f"the groups {other} and {group} have the same plant")
    return scenarios


def select_partition(
    scenarios: Iterable[Scenario],
    dataset: DatasetManifest,
    split: SplitManifest,
    *,
    partition: str,
    use: str,
) -> tuple[Scenario, ...]:
    """Return the cases of one partition for a permitted use.

    `SplitManifest` already guarantees that no group is in two partitions.

    Args:
        scenarios: All cases of the dataset.
        dataset: Manifest of the dataset.
        split: Assignment of the groups.
        partition: Name of the partition.
        use: Purpose of the run.

    Raises:
        ValueError: If the use is not permitted, a manifest does not fit the cases, a
            group is not assigned or the partition does not exist.
    """
    scenarios = tuple(scenarios)
    if use not in dataset.allowed_uses:
        permitted = ", ".join(sorted(dataset.allowed_uses))
        raise ValueError(f"the dataset does not permit the use {use!r}, only {permitted}")
    if dataset.schema_rev != SCHEMA:
        raise ValueError(f"schema_rev is {dataset.schema_rev}, expected {SCHEMA}")
    if dataset.group_key != GROUP_KEY:
        raise ValueError(f"group_key is {dataset.group_key}, expected {GROUP_KEY}")
    if split.dataset_digest != dataset.sha256:
        raise ValueError("the split belongs to other data")
    partitions = {item.name: item.groups for item in split.partitions}
    present = {scenario.group for scenario in scenarios}
    assigned = {exclusion.group for exclusion in split.exclusions}.union(*partitions.values())
    for group in sorted(map(str, present - assigned)):
        raise ValueError(f"the split does not assign the group {group}")
    for group in sorted(map(str, assigned - present)):
        raise ValueError(f"the group {group} of the split has no cases")
    if partition not in partitions:
        raise ValueError(f"there is no partition {partition!r}, only {', '.join(partitions)}")
    return tuple(scenario for scenario in scenarios if scenario.group in partitions[partition])


def _scenario(data: object) -> Scenario:
    case = object_fields(
        "case",
        data,
        "case_id",
        GROUP_KEY,
        "plant",
        "sample_period_s",
        "steps",
        "set_points",
        "bounds",
        "fallback",
        "sensor",
        "disturbances",
    )
    sensor = object_fields("sensor", case["sensor"], "variance", "delay_s")
    low, high = bounds(case["bounds"])
    return Scenario(
        case_id=CaseId(text("case_id", case["case_id"])),
        group=GroupId(text(GROUP_KEY, case[GROUP_KEY])),
        plant=plant_from_json(case["plant"]),
        sample_time=number("sample_period_s", case["sample_period_s"]),
        set_points=_set_points(case["set_points"], integer("steps", case["steps"])),
        low=low,
        high=high,
        fallback=number("fallback", case["fallback"]),
        variance=number("variance", sensor["variance"]),
        delay=number("delay_s", sensor["delay_s"]),
        disturbances=tuple(
            _disturbance(item) for item in items("disturbances", case["disturbances"])
        ),
    )


def _set_points(data: object, steps: int) -> ArrayLike:
    """Expand the changes of the set point to one row per decision."""
    if not 1 <= steps <= MAX_STEPS:
        raise ValueError(f"steps must be in [1, {MAX_STEPS}], got {steps}")
    rows = np.empty((steps, 1))
    previous = -1
    for item in items("set_points", data):
        change = object_fields("set point", item, "from_tick", "value")
        tick = integer("from_tick", change["from_tick"])
        if previous < 0 and tick != 0:
            raise ValueError(f"set_points must start in tick 0, got {tick}")
        if tick <= previous:
            raise ValueError(f"from_tick must increase, got {tick} after {previous}")
        if tick >= steps:
            raise ValueError(f"the set point from tick {tick} on is after the end of the run")
        rows[tick:] = number("set point", change["value"])
        previous = tick
    if previous < 0:
        raise ValueError("set_points must have at least one entry")
    return rows


def _disturbance(data: object) -> DisturbanceSpec:
    fields = object_fields("disturbance", data, "channel", "value", "start_s")
    channel = text("channel", fields["channel"])
    if channel not in {"action.0", "output.0"}:
        raise ValueError(f"unknown channel {channel!r}, expected action.0 or output.0")
    return DisturbanceSpec(
        kind=DisturbanceKind.STEP,
        channel=channel,
        intensity=Quantity(number("disturbance", fields["value"]), "1"),
        start=number("start_s", fields["start_s"]),
    )
