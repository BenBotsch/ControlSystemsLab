"""Registered strategies."""

from collections.abc import Mapping
from types import MappingProxyType

from bb_contracts import Reference

from controlsystemslab.domain.controllers.pi import PiAntiWindup
from controlsystemslab.domain.json_values import number, object_fields
from controlsystemslab.domain.simulation.roles import Controller
from controlsystemslab.ports.strategy import StrategyFactory, StrategyTask


def _pi_antiwindup(task: StrategyTask, params: Mapping[str, object]) -> Controller:
    if len(task.output_units) != 1 or len(task.action_units) != 1:
        raise ValueError("pi_antiwindup needs exactly one output and one actuator")
    gains = object_fields("parameters", dict(params), "kp", "ki_per_s")
    return PiAntiWindup(
        kp=number("kp", gains["kp"]),
        ki=number("ki_per_s", gains["ki_per_s"]),
        dt=task.sample_time,
        output_unit=task.output_units[0],
    )


# A changed control law gets a new version, so earlier results keep their meaning.
STRATEGIES: Mapping[Reference, StrategyFactory] = MappingProxyType(
    {Reference("pi_antiwindup", 1): _pi_antiwindup}
)


def build_strategy(
    reference: Reference, task: StrategyTask, params: Mapping[str, object]
) -> Controller:
    """Create a registered strategy.

    Raises:
        ValueError: If the name or the version is not registered or the strategy
            rejects the task or a parameter.
    """
    if reference not in STRATEGIES:
        known = ", ".join(map(str, STRATEGIES))
        raise ValueError(f"unknown strategy {reference}, registered are {known}")
    return STRATEGIES[reference](task, params)
