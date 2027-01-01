"""Plants that a file may name, all with one actuator and one output without a unit."""

from bb_contracts import Quantity

from controlsystemslab.domain.json_values import number, object_fields
from controlsystemslab.domain.plants.linear import LinearSystem
from controlsystemslab.domain.plants.pt1 import pt1
from controlsystemslab.domain.plants.second_order import pt2
from controlsystemslab.domain.specs import IntegratorKind, ParameterSpec, PlantSpec, StateSpec


def plant_from_json(data: object) -> PlantSpec:
    """Read the description of a plant that starts from rest.

    Raises:
        ValueError: If the kind is unknown, a field is missing or unknown or the model
            is not defined for a value.
    """
    kind = data.get("kind") if isinstance(data, dict) else None
    states: tuple[StateSpec, ...]
    if kind == "pt1":
        names = {"gain": ("gain", "1"), "tau_s": ("tau", "s")}
        states = (StateSpec("output", Quantity(0.0, "1")),)
    elif kind == "pt2":
        names = {
            "gain": ("gain", "1"),
            "natural_frequency_rad_per_s": ("natural_frequency", "rad/s"),
            "damping_ratio": ("damping_ratio", "1"),
        }
        states = (
            StateSpec("output", Quantity(0.0, "1")),
            StateSpec("output_rate", Quantity(0.0, "1/s")),
        )
    else:
        raise ValueError(f"unknown plant kind {kind!r}")
    fields = object_fields("plant", data, "kind", *names)
    # Every parameter except the gain has zero as its lower limit.
    parameters = tuple(
        ParameterSpec(name, Quantity(number(field, fields[field]), unit))
        if name == "gain"
        else ParameterSpec(name, Quantity(number(field, fields[field]), unit), low=0.0)
        for field, (name, unit) in names.items()
    )
    spec = PlantSpec(kind, states, parameters, IntegratorKind.EXACT)
    linear_plant(spec)  # Rejects values for which the model is not defined.
    return spec


def linear_plant(spec: PlantSpec) -> LinearSystem:
    """Create the continuous model of a description.

    Raises:
        ValueError: If the kind is unknown or the model is not defined for a value.
    """
    if spec.kind == "pt1":
        return pt1(gain=spec.parameter("gain", unit="1"), tau=spec.parameter("tau", unit="s"))
    if spec.kind == "pt2":
        return pt2(
            gain=spec.parameter("gain", unit="1"),
            natural_frequency=spec.parameter("natural_frequency", unit="rad/s"),
            damping_ratio=spec.parameter("damping_ratio", unit="1"),
        )
    raise ValueError(f"unknown plant kind {spec.kind!r}")
