"""Measure error and compute time of Euler and RK4 against the exact step.

Usage: uv run --locked python scripts/step_halving.py OUTPUT

The case is a constructed, weakly damped oscillator without noise. The errors are
deterministic. The compute times describe one machine and one run of this script.
"""

import json
import platform
import sys
from dataclasses import asdict
from importlib.metadata import version
from pathlib import Path
from statistics import median

from controlsystemslab.domain.plants.linear import linear_system
from controlsystemslab.domain.simulation.convergence import step_halving
from controlsystemslab.domain.simulation.integrators import euler_step, rk4_step

MODEL = {"a": [[0.0, 1.0], [-4.0, -0.4]], "b": [[0.0], [4.0]], "c": [[1.0, 0.0]]}
CASE = {"initial_state": [1.0, 0.0], "action": [0.5], "sample_time": 0.1, "steps": 100}
HALVINGS = 6
REPEATS = 15


def measure() -> dict[str, object]:
    """Run both integrators and return the table with its environment."""
    methods = {}
    for name, method in (("euler", euler_step), ("rk4", rk4_step)):
        runs = [
            step_halving(linear_system(**MODEL), **CASE, halvings=HALVINGS, method=method)
            for _ in range(REPEATS)
        ]
        methods[name] = [
            {
                **{key: value for key, value in asdict(rows[0]).items() if key != "seconds"},
                "seconds_median": median(row.seconds for row in rows),
                "seconds_min": min(row.seconds for row in rows),
                "seconds_max": max(row.seconds for row in rows),
            }
            for rows in zip(*runs, strict=True)
        ]
    return {
        "model": MODEL,
        "case": CASE,
        "repeats": REPEATS,
        "environment": {
            "system": platform.system(),
            "machine": platform.machine(),
            "processor": platform.processor(),
            "python": platform.python_version(),
            "numpy": version("numpy"),
            "scipy": version("scipy"),
        },
        "methods": methods,
    }


def main() -> int:
    """Write the result file."""
    if len(sys.argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    text = json.dumps(measure(), indent=2) + "\n"
    Path(sys.argv[1]).write_text(text, encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
