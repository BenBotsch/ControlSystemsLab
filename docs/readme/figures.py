r"""Draw the step response of the reference loop and write its metrics.

The script runs `run_reference_loop` with the integral part, without it and without any
control. It replays the executed actions through `pt1_step` to obtain the plant output of
every sample. Run it from the repository root:

    uv run --with "figurekit @ git+https://github.com/BenBotsch/FigureKit@d3040f8" \
        python docs/readme/figures.py
"""

import json
from math import nan
from pathlib import Path

import figkit
import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from controlsystemslab.domain.plants.pt1 import pt1_step
from controlsystemslab.domain.simulation.reference_loop import (
    ACTUATOR_HIGH,
    SET_POINT,
    ReferenceResult,
    run_reference_loop,
)

OUT = Path(__file__).resolve().parent
DT, TAU, STEPS = 0.1, 2.0, 200
SHOWN = 10.0
GAINS = {"pi": (1.5, 0.8), "p_only": (1.5, 0.0), "no_control": (0.0, 0.0)}


def run(name: str) -> ReferenceResult:
    """Run the reference loop with the gains of one controller."""
    kp, ki = GAINS[name]
    return run_reference_loop(kp=kp, ki=ki, dt=DT, tau=TAU, steps=STEPS)


def plant_output(result: ReferenceResult) -> list[float]:
    """Replay the executed actions and return the plant output at every sample."""
    output = [0.0]
    for action in result.actions:
        output.append(pt1_step(output[-1], action.executed, dt=DT, tau=TAU))
    if output[-1] != result.final_output:
        raise RuntimeError("the replay does not match the reference loop")
    return output


def measure() -> dict[str, object]:
    """Return the settings and the metrics of every run."""
    runs = {}
    for name, (kp, ki) in GAINS.items():
        result = run(name)
        runs[name] = {
            "kp": kp,
            "ki": ki,
            "final_output": result.final_output,
            "iae": result.iae,
            "effort": result.effort,
            "limited_samples": sum(a.requested != a.executed for a in result.actions),
        }
    return {
        "set_point": SET_POINT,
        "actuator_high": ACTUATOR_HIGH,
        "dt": DT,
        "tau": TAU,
        "steps": STEPS,
        "runs": runs,
    }


def draw(theme: figkit.Theme) -> Figure:
    """Return the plant output and the actuator value over the first seconds."""
    figure, (top, bottom) = plt.subplots(
        2,
        1,
        figsize=(6.4, 4.6),
        sharex=True,
        gridspec_kw={"height_ratios": [3, 2], "hspace": 0.45},
    )
    pi, p_only = run("pi"), run("p_only")
    time = [sample * DT for sample in range(STEPS + 1)]
    held = time[:-1]
    for result, label, color in (
        (pi, "PI", theme.series[0]),
        (p_only, "P only", theme.series[1]),
    ):
        output = plant_output(result)
        top.plot(time, output, color=color, lw=2, label=label)
        final = output[round(SHOWN / DT)]
        figkit.value(top, SHOWN, final - 0.04, f"{final:.2f}", theme, ha="right", va="top")
        bottom.step(held, [a.executed for a in result.actions], where="post", color=color, lw=2)
    top.axhline(SET_POINT, color=theme.muted, lw=1.2, ls=(0, (5, 3)), label="set point")
    requested = [a.requested if a.requested != a.executed else nan for a in pi.actions]
    bottom.step(held, requested, where="post", color=theme.ink, lw=1.6, ls=":", label="requested")
    bottom.axhline(ACTUATOR_HIGH, color=theme.muted, lw=1.2, label="limit")
    top.set_ylim(0, 1.12)
    bottom.set_ylim(0, 1.65)
    bottom.set_xlim(0, SHOWN)
    for axis in (top, bottom):
        figkit.grid(axis, "y")
    figkit.title(top, "Plant output", theme)
    figkit.legend_top(top)
    figkit.title(bottom, "Actuator value", theme)
    figkit.legend_top(bottom)
    bottom.set_xlabel(f"Time in s, the first {SHOWN:.0f} of {STEPS * DT:.0f} s")
    return figure


def main() -> None:
    """Write `results.json` and the figure in a light and a dark version."""
    (OUT / "results.json").write_text(
        json.dumps(measure(), indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    figkit.render(OUT, "results", draw, outputs=(figkit.SVG,))


if __name__ == "__main__":
    main()
