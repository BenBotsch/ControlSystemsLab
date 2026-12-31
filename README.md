# ControlSystemsLab

**Reproducible control engineering from system identification and sensor fusion to fault-tolerant C++ controllers.**

ControlSystemsLab asks when a more complex controller pays off against a well tuned PI controller. From the analytic plant to the real-time measurement every control decision stays reproducible with the values available at that time.

> **Status.** This repository contains the plan, a first package with a PI loop on a PT1 plant, two reference scripts and example records. There is no controller library yet, and no study has been run.

## Try the reference loop

```sh
python examples/pi_loop.py
python examples/check_artifact.py
python -m unittest discover -s tests
```

The two examples run their assertions and print nothing when they hold. These three commands need Python 3.12 and no further packages.

The package `controlsystemslab` is managed with [uv](https://docs.astral.sh/uv/). The first command installs the locked environment and needs network access once. The tests then run without it.

```sh
uv sync --locked
uv run --offline --locked pytest
```

## First demo

The first demo shows a PT1 process with a limited actuator. A nonlinear two-tank process follows. The pilot study then compares PI and MPC under measurement noise and model error. The plot shows set point, actual value, estimate, residual and limits.

## Limits

All plants are simulated or emulated. The public project never connects to real actuators, and a finite test without failures is no proof of safety.

## Documentation

- [Architecture](docs/architecture/overview.md), [contracts](docs/architecture/contracts.md), [cooperation between repositories](docs/architecture/collaboration.md) and [operations and security](docs/architecture/security-and-operations.md)
- [Experiments](docs/research/experiments.md), [benchmark](docs/research/benchmark.md) and [research register](docs/research/register.md)
- [Data card](DATA_CARD.md)
- [Backlog](docs/planning/backlog.md) with 7 epics and 60 features and the [roadmap](docs/planning/roadmap.md)
- [Decisions](docs/adr/README.md)
- [All documents](docs/README.md)

Contracts, benchmark rules and shared statistics come from [ResearchKit](https://github.com/BenBotsch/ResearchKit).

## Licence

The code is available under the [MIT licence](LICENSE). Datasets, models and papers keep their own terms.
