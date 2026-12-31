# /// script
# requires-python = ">=3.12"
# dependencies = ["figurekit @ git+https://github.com/BenBotsch/FigureKit@d3040f8"]
# ///
"""Draw the README banner in a light and a dark version, in the style of FigureKit.

Run from the repository root:

    uv run docs/readme/banner.py
"""

from functools import partial
from pathlib import Path

import figkit

STEPS = (
    ("Set point", "step from\nrest"),
    ("Controller", "PI with\nanti-windup"),
    ("Actuator", "limited to\n0 and 1.2"),
    ("Plant", "first order\nlag"),
    ("Metrics", "IAE and\neffort"),
)


if __name__ == "__main__":
    figkit.render(
        Path(__file__).parent,
        "banner",
        partial(figkit.step_banner, STEPS),
        outputs=(figkit.SVG,),
    )
