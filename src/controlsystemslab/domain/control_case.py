"""Reads a control case such as `examples/data-objects.json` into checked objects."""

from collections.abc import Mapping
from dataclasses import dataclass
from math import inf

import numpy as np
from bb_contracts import Quantity, Timestamp

from controlsystemslab.domain.checks import exact_duration
from controlsystemslab.domain.controllers.pi import PiSettings
from controlsystemslab.domain.measurements import Measurement, Quality
from controlsystemslab.domain.plants.pt1 import pt1
from controlsystemslab.domain.records import Action
from controlsystemslab.domain.specs import IntegratorKind, ParameterSpec, PlantSpec, StateSpec


@dataclass(frozen=True, eq=False)
class ControlCase:
    """Plant, controller and the first step of a loop.

    Attributes:
        plant: Description of the plant, which starts from rest.
        controller: Gains, sample time and actuator limits.
        observation: Measurement on which the action is based.
        action: Requested and executed action.
    """

    plant: PlantSpec
    controller: PiSettings
    observation: Measurement
    action: Action


def control_case_from_json(data: object, *, started_at: Timestamp) -> ControlCase:
    """Check a parsed JSON object and convert it.

    The format names a tick and no times, so the start of the run is an argument. It
    states neither a delay nor a covariance. The measurement is available at once and
    its covariance is unknown.

    Args:
        data: Result of `json.loads`.
        started_at: Time of tick zero.

    Raises:
        ValueError: If a field is missing, unknown or malformed or if the action
            contradicts the limits.
    """
    names = ("plant", "controller", "sample_period_s", "bounds", "observation", "action")
    case = _fields("control case", data, *names)
    controller = _controller(case)
    return ControlCase(
        plant=_plant(case["plant"]),
        controller=controller,
        observation=_observation(case["observation"], controller.dt, started_at),
        action=_action(case["action"], controller),
    )


def _plant(data: object) -> PlantSpec:
    plant = _fields("plant", data, "kind", "gain", "tau_s")
    if plant["kind"] != "pt1":
        raise ValueError(f"unknown plant kind {plant['kind']!r}")
    gain, tau = _number("gain", plant["gain"]), _number("tau_s", plant["tau_s"])
    pt1(gain=gain, tau=tau)  # Rejects values for which the model is not defined.
    return PlantSpec(
        kind="pt1",
        states=(StateSpec("output", Quantity(0.0, "1")),),
        parameters=(
            ParameterSpec("gain", Quantity(gain, "1")),
            ParameterSpec("tau", Quantity(tau, "s"), low=0.0),
        ),
        integrator=IntegratorKind.EXACT,
    )


def _controller(case: Mapping[str, object]) -> PiSettings:
    controller = _fields("controller", case["controller"], "kind", "kp", "ki_per_s")
    if controller["kind"] != "pi":
        raise ValueError(f"unknown controller kind {controller['kind']!r}")
    period = _number("sample_period_s", case["sample_period_s"])
    if not 0 < period < inf:
        raise ValueError(f"sample_period_s must be positive, got {period}")
    bounds = case["bounds"]
    if not isinstance(bounds, list) or len(bounds) != 2:
        raise ValueError("bounds must be a list of the lower and the upper limit")
    low, high = (_number("bounds", bound) for bound in bounds)
    if low > high:
        raise ValueError(f"bounds have a lower limit {low} above the upper limit {high}")
    return PiSettings(
        kp=_number("kp", controller["kp"]),
        ki=_number("ki_per_s", controller["ki_per_s"]),
        dt=period,
        low=low,
        high=high,
    )


def _observation(data: object, period: float, started_at: Timestamp) -> Measurement:
    observation = _fields("observation", data, "tick", "value", "quality")
    tick = observation["tick"]
    if type(tick) is not int:
        raise ValueError(f"tick must be an integer, got {tick!r}")
    try:
        quality = Quality(str(observation["quality"]))
    except ValueError as error:
        raise ValueError(f"unknown quality {observation['quality']!r}") from error
    value = observation["value"]
    duration = exact_duration("sample_period_s", period)
    try:
        observed_at = Timestamp(started_at.moment + tick * duration)
    except OverflowError as error:
        raise ValueError(f"the time of tick {tick} is out of range") from error
    return Measurement(
        tick=tick,
        observed_at=observed_at,
        available_at=observed_at,
        value=None if value is None else np.array([_number("value", value)]),
        units=("1",),
        covariance=None,
        frame_id="plant",
        quality=quality,
    )


def _action(data: object, controller: PiSettings) -> Action:
    fields = _fields("action", data, "requested", "applied", "status")
    requested = _number("requested", fields["requested"])
    applied = _number("applied", fields["applied"])
    if applied != max(controller.low, min(controller.high, requested)):
        raise ValueError(f"applied {applied} is not the requested value within the bounds")
    action = Action(requested=np.array([requested]), executed=np.array([applied]))
    if fields["status"] != action.status:
        raise ValueError(f"status {fields['status']!r} contradicts the values, {action.status}")
    return action


def _fields(name: str, data: object, *names: str) -> Mapping[str, object]:
    if not isinstance(data, dict) or data.keys() != set(names):
        raise ValueError(f"{name} must be an object with exactly the fields {', '.join(names)}")
    return data


def _number(name: str, value: object) -> float:
    if isinstance(value, bool) or not isinstance(value, int | float):
        raise ValueError(f"{name} must be a number, got {value!r}")
    try:
        number = float(value)
    except OverflowError as error:
        raise ValueError(f"{name} is too large") from error
    if not -inf < number < inf:
        raise ValueError(f"{name} must be finite, got {value!r}")
    return number
