<div align="center">

# ControlSystemsLab

**Reproducible control engineering from system identification and sensor fusion to fault-tolerant C++ controllers.**

[![CI](https://github.com/BenBotsch/ControlSystemsLab/actions/workflows/ci.yml/badge.svg?branch=develop)](https://github.com/BenBotsch/ControlSystemsLab/actions/workflows/ci.yml)
![Python 3.12](https://img.shields.io/badge/Python-3.12-3776ab?logo=python&logoColor=white)
![Control engineering](https://img.shields.io/badge/scope-control_engineering-4b5563)
![Simulation only](https://img.shields.io/badge/plants-simulated_only-4b5563)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

[Results](#results) · [Limits](#limits) · [Documentation](docs/README.md) · [Portfolio](https://portfolio.bennybotsch.workers.dev/en/)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/banner-dark.svg">
  <img alt="The reference loop in five steps: a set point step from rest, a PI controller with anti-windup, an actuator limited to values from 0 to 1.2, a first order plant and the metrics IAE and effort" src="docs/readme/banner.svg">
</picture>

</div>

ControlSystemsLab asks when a more complex controller pays off against a well tuned PI controller.
From the analytic plant to the real-time measurement every control decision stays reproducible with
the values available at that time.

> **Status.** This repository contains the plan, a package with a PI loop on a PT1 plant, linear
> plants with their exact discretisation, the integrators Euler and RK4, a simulation loop, two
> reference scripts, example records and split recordings for a later identification. The only
> registered strategy is `pi_antiwindup`. No model has been identified, and no study of controllers
> has been run.

## Contents

- [Overview](#overview)
- [How it works](#how-it-works)
- [Installation](#installation)
- [Usage](#usage)
- [Results](#results)
- [Limits](#limits)
- [Project layout](#project-layout)
- [Development](#development)
- [License](#license)

## Overview

- **The same information for every controller.** A controller sees only values that were available at
  the time of its decision. Reference states belong to the scorer.
- **Requested and executed.** Limits are enforced before the step, and the executed actuator value is
  recorded next to the requested one.
- **Simulated plants.** The project never connects to real actuators.
- **No proof from finite tests.** An observed maximum is never presented as a worst-case time.

| Part | Where |
|---|---|
| PI controller with limits and anti-windup | `src/controlsystemslab/domain/controllers/pi.py` |
| PT1 plant with an exact step | `src/controlsystemslab/domain/plants/pt1.py` |
| Reference loop with IAE and effort | `src/controlsystemslab/domain/simulation/reference_loop.py` |
| Linear plants with their exact discretisation | `src/controlsystemslab/domain/plants/linear.py` |
| Simulation loop with limits and seeded noise | `src/controlsystemslab/domain/simulation/loop.py` |
| Registered strategy `pi_antiwindup` | `src/controlsystemslab/bootstrap/strategies.py` |
| Constructed development cases and recordings with manifests | `data/` |
| Analysis, windows and scaling of recorded trials | `src/controlsystemslab/domain/identification/` |
| Integrators Euler and RK4 | `src/controlsystemslab/domain/simulation/integrators.py` |
| Reference scripts and example records | `examples/` |
| Planned pilot study, PI against MPC | `examples/study.json` |

## How it works

The reference loop simulates a set point step from rest for 200 samples of 0.1 s. The plant is a
first order lag with unit gain and a time constant of 2 s. It is advanced exactly for a held input,
$y_{k+1} = a\,y_k + (1-a)\,u_k$ with $a = e^{-\Delta t/\tau}$.

```mermaid
flowchart TD
    S["Set point 1.0"] --> E["Error from the current output"]
    E --> C["PI step: requested value"]
    C --> L["Limits 0 to 1.2: executed value"]
    L --> P["PT1 plant"]
    P -->|output| E
    E --> M["Metrics: IAE and effort"]
    L --> M
```

The integrator holds while the actuator is limited and the error would push the requested value
further beyond the limit. IAE is the integral of the absolute control error, and effort is the
integral of the squared executed value.

The general loop in `domain/simulation/loop.py` serves plants with a derivative or a discrete step.
It measures the plant, asks the controller, clips the action to the limits and holds it for one
sample. A plant with a derivative needs Euler or RK4, and noise needs a seed.

### Planned first demo

The first demo shows a PT1 process with a limited actuator. A nonlinear two-tank process follows. The
pilot study then compares PI and MPC under measurement noise and model error. The plot shows set
point, actual value, estimate, residual and limits.

## Installation

The reference scripts need Python 3.12 and no further packages. The package `controlsystemslab` is
managed with [uv](https://docs.astral.sh/uv/). The first `uv sync` installs the locked environment
and needs network access once. The tests then run without it.

```sh
git clone https://github.com/BenBotsch/ControlSystemsLab.git
cd ControlSystemsLab
uv sync --locked
```

## Usage

**Reference scripts.** The two examples run their assertions and print nothing when they hold.

```sh
python examples/pi_loop.py
python examples/check_artifact.py
python -m unittest discover -s tests
```

**Tests of the package.**

```sh
uv run --offline --locked pytest
```

**Run the reference loop in code.**

```python
from controlsystemslab.domain.simulation.reference_loop import run_reference_loop

result = run_reference_loop()  # kp=1.5, ki=0.8, dt=0.1, tau=2.0, steps=200
print(round(result.final_output, 4), round(result.iae, 4), round(result.effort, 4))
```

```text
1.0 1.6164 20.9181
```

## Results

These values come from the reference loop with fixed gains, an exact model and no noise. They show
how the parts work together and are not a study.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/results-dark.svg">
  <img alt="Step response over the first 10 seconds. The PI controller reaches the set point 1.0, the proportional controller settles at 0.6. Only in the first samples the requested actuator value of up to 1.5 exceeds the limit of 1.2" src="docs/readme/results.svg">
</picture>

| Controller | Gains | Output after 20 s | IAE | Effort |
|---|---|---:|---:|---:|
| PI with anti-windup | kp 1.5, ki 0.8 | 1.000 | 1.62 | 20.92 |
| P only | kp 1.5, ki 0 | 0.600 | 8.52 | 8.34 |
| no control | kp 0, ki 0 | 0.000 | 20.00 | 0.00 |

**What the numbers say.**

- The proportional controller alone settles at kp / (1 + kp) = 0.6. The integral part removes this
  remaining error.
- The lower IAE comes with more effort, because the actuator has to hold 1.0 instead of 0.6.
- The limit of 1.2 acts only in the first four samples. The integrator holds during this time, so
  both controllers behave identically until then.

The values are stored in [docs/readme/results.json](docs/readme/results.json). This command runs the
loop again and redraws the figure.

```sh
uv run --with "figurekit @ git+https://github.com/BenBotsch/FigureKit@d3040f8" python docs/readme/figures.py
```

`scripts/step_halving.py` measures the error of Euler and RK4 against the exact step on a damped
oscillator. The [stored report](reports/tables/CTRL-01-02-step-halving.json) holds the errors and
the compute times of one machine.

## Limits

All plants are simulated or emulated. The public project never connects to real actuators, and a
finite test without failures is no proof of safety. The gains of the reference loop are not tuned, so
the figure says nothing about a well tuned PI controller.

## Project layout

```text
src/controlsystemslab/   controllers, plants and simulation loops
data/                    constructed cases and recordings with their manifests
protocols/               settings of a study, so far a draft for the identification
examples/                reference scripts and example records
tests/                   tests of the package, its import boundaries and its wheel
scripts/                 planning check, step halving study and creation of the recordings
reports/                 measured tables
docs/                    architecture, decisions, planning, research and this README's figures
```

## Development

```sh
python scripts/validate_planning.py
python -m unittest discover -s tests
uv run --locked pytest
uv run --locked ruff check . && uv run --locked ruff format --check . && uv run --locked mypy
uv run --locked pytest -m network
```

The last command builds the wheel, installs it in a fresh environment and needs network access.
Work happens on `develop`, `main` receives releases. The documentation covers the
[architecture](docs/architecture/overview.md), the [contracts](docs/architecture/contracts.md), the
[cooperation between repositories](docs/architecture/collaboration.md),
[operations and security](docs/architecture/security-and-operations.md), the
[experiments](docs/research/experiments.md), the [benchmark](docs/research/benchmark.md), the
[research register](docs/research/register.md), the [data card](DATA_CARD.md), the
[backlog](docs/planning/backlog.md) with 7 epics and 60 features, the
[roadmap](docs/planning/roadmap.md) and the [decisions](docs/adr/README.md). Contracts, benchmark
rules and shared statistics come from [ResearchKit](https://github.com/BenBotsch/ResearchKit). Rules
for contributors and coding agents are in [AGENTS.md](AGENTS.md).

## License

The code is available under the [MIT license](LICENSE). Datasets, models and papers keep their own
terms.
