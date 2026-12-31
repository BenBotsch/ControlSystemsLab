"""Report overshoot and phase lag of the linear reference plants.

Usage: uv run --locked python scripts/plant_responses.py OUTPUT

Each value stands next to its analytic counterpart. The plants are constructed and
free of noise, so the result is deterministic up to rounding.
"""

import json
import sys
from cmath import exp as complex_exp
from cmath import phase
from importlib.metadata import version
from math import exp, pi, sin, sqrt
from pathlib import Path

import numpy as np

from controlsystemslab.domain.metrics import overshoot, phase_lag
from controlsystemslab.domain.plants.dead_time import with_dead_time
from controlsystemslab.domain.plants.pt1 import pt1
from controlsystemslab.domain.plants.second_order import mass_spring_damper, pt2
from controlsystemslab.domain.simulation.loop import simulate

SAMPLE_TIME = 0.01
STEPS = 4000
SETTLED_AFTER = 25.0
FREQUENCIES = (0.5, 2.0, 5.0)


def second_order_step(t, *, gain, frequency, damping_ratio):
    """Return the step response of an underdamped second order lag."""
    damped = frequency * sqrt(1 - damping_ratio**2)
    decay = np.exp(-damping_ratio * frequency * t)
    ratio = damping_ratio * frequency / damped
    return gain * (1 - decay * (np.cos(damped * t) + ratio * np.sin(damped * t)))


def cases():
    """Return each plant with its analytic step response and transfer function."""
    mass, damping, stiffness = 2.0, 1.6, 8.0
    ratio = damping / (2 * sqrt(mass * stiffness))
    return [
        {
            "plant": "pt1_with_dead_time",
            "parameters": {"gain": 2.0, "tau": 0.5, "dead_time": 0.255},
            "system": pt1(gain=2.0, tau=0.5),
            "dead_time": 0.255,
            "final_value": 2.0,
            "step": lambda t: 2.0 * (1 - np.exp(-np.maximum(t - 0.255, 0.0) / 0.5)),
            "overshoot": 0.0,
            "transfer": lambda s: 2.0 / (0.5 * s + 1),
        },
        {
            "plant": "pt2",
            "parameters": {"gain": 1.0, "natural_frequency": 2.0, "damping_ratio": 0.3},
            "system": pt2(gain=1.0, natural_frequency=2.0, damping_ratio=0.3),
            "dead_time": 0.0,
            "final_value": 1.0,
            "step": lambda t: second_order_step(t, gain=1.0, frequency=2.0, damping_ratio=0.3),
            "overshoot": exp(-pi * 0.3 / sqrt(1 - 0.3**2)),
            "transfer": lambda s: 4.0 / (s**2 + 1.2 * s + 4.0),
        },
        {
            "plant": "mass_spring_damper",
            "parameters": {"mass": mass, "damping": damping, "stiffness": stiffness},
            "system": mass_spring_damper(mass=mass, damping=damping, stiffness=stiffness),
            "dead_time": 0.0,
            "final_value": 1 / stiffness,
            "step": lambda t: second_order_step(
                t, gain=1 / stiffness, frequency=sqrt(stiffness / mass), damping_ratio=ratio
            ),
            "overshoot": exp(-pi * ratio / sqrt(1 - ratio**2)),
            "transfer": lambda s: 1 / (mass * s**2 + damping * s + stiffness),
        },
    ]


def respond(plant, action):
    """Return times and outputs of a run from rest."""
    run = simulate(
        plant,
        lambda k, _measurement: np.array([action(k * SAMPLE_TIME)]),
        initial_state=np.zeros(plant.state_size),
        sample_time=SAMPLE_TIME,
        steps=STEPS,
    )
    return run.times[:-1], run.measurements[:, 0]


def report(case):
    """Simulate one plant and return its values next to the analytic ones."""
    plant = with_dead_time(case["system"], dead_time=case["dead_time"], sample_time=SAMPLE_TIME)
    t, y = respond(plant, lambda _t: 1.0)
    lags = []
    for omega in FREQUENCIES:
        times, wave = respond(plant, lambda now, omega=omega: sin(omega * now))
        settled = times >= SETTLED_AFTER
        response = case["transfer"](1j * omega) * complex_exp(-1j * omega * case["dead_time"])
        continuous = -phase(response) % (2 * pi)
        lags.append(
            {
                "angular_frequency": omega,
                "simulated": phase_lag(
                    wave[settled], times=times[settled], angular_frequency=omega
                ),
                "analytic_continuous": continuous,
                "analytic_with_half_sample": (continuous + omega * SAMPLE_TIME / 2) % (2 * pi),
            }
        )
    return {
        "plant": case["plant"],
        "parameters": case["parameters"],
        "largest_step_response_error": float(np.abs(y - case["step"](t)).max()),
        "overshoot": {
            "simulated": overshoot(y, final_value=case["final_value"]),
            "analytic": case["overshoot"],
        },
        "phase_lag_radians": lags,
    }


def main() -> int:
    """Write the result file."""
    if len(sys.argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    result = {
        "sample_time": SAMPLE_TIME,
        "steps": STEPS,
        "settled_after": SETTLED_AFTER,
        "environment": {"numpy": version("numpy"), "scipy": version("scipy")},
        "plants": [report(case) for case in cases()],
    }
    text = json.dumps(result, indent=2) + "\n"
    Path(sys.argv[1]).write_text(text, encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
