---
id: CTRL-01-02
title: "Exact step, Euler and RK4 for linear plants"
epic: CTRL-01
status: done
priority: p0
owner: unassigned
depends_on: [CTRL-01-01]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-01-02 Exact step, Euler and RK4 for linear plants

Epic [CTRL-01](../epics/CTRL-01-modelling-and-numerics.md) Modelling and numerical core

## Goal

Simulate continuous linear systems with a known accuracy.

## Scope

- State space model with process and measurement noise
- Exact zero-order-hold discretisation that does not require an invertible A
- Euler and RK4 on the same time grid
- Controller sample time and integrator step are configured separately
- A plant implements a continuous derivative or a discrete step

## Not in scope

Nonlinear plants.

## Acceptance

- [x] The exact PT1 step equals a x + (1 - a) K u with a = exp(-Ts/T)
- [x] A singular A matrix such as a pure integrator is discretised correctly
- [x] Halving the step size reports convergence and compute time
- [x] Plants of both kinds run in the same simulation loop

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `pt1_exact_step`
- `integrator_plant_discretises`
- `step_halving_converges`
- `derivative_and_step_plants_run`

## Expected artifacts

- `src/controlsystemslab/domain/plants/`
- `src/controlsystemslab/domain/simulation/`

## Depends on

- [CTRL-01-01](CTRL-01-01-package-and-cpu-reference-loop.md) Package scaffold and CPU reference loop

## Source

Chapter 1 section CTRL-01. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Completed after a second comparison with the guide.
- 2026-12-31: Implemented linear plants with exact discretisation in `domain/plants/`, the integrators, the simulation loop and the comparison by step halving in `domain/simulation/`. The status is `review` because CI has not run on GitHub yet. NumPy and SciPy are the first runtime dependencies, see [ADR-004](../../adr/ADR-004-numerical-dependencies.md). The conventions for noise and sampling are proposed in [ADR-005](../../adr/ADR-005-sampling-and-noise.md).

### State of the acceptance criteria

| Criterion | State | Evidence |
|---|---|---|
| Exact PT1 step | Met | `test_pt1_exact_step` with a relative tolerance of 1e-13 |
| Singular A | Met | `test_integrator_plant_discretises` with a single and a double integrator |
| Convergence and compute time | Met | `test_step_halving_converges` and the table below |
| Both kinds of plants in one loop | Met | `test_derivative_and_step_plants_run` |

### Executed checks

The checks ran on Windows 11 with Python 3.12, uv 0.11.28, NumPy 2.6.0 and SciPy 1.18.1.

| Command | Result |
|---|---|
| `uv run --locked pytest -q` before the implementation | Failed during the import of the new modules, as expected |
| `uv run --locked pytest -q` | 87 passed, 1 deselected, 6 subtests passed |
| `uv run --locked pytest -q -m network` | 1 passed, the wheel installs NumPy and SciPy from its own metadata |
| `uv run --locked ruff check .`, `ruff format --check .` and `mypy` | No findings |

### Measured values

The command `uv run --locked python scripts/step_halving.py reports/tables/CTRL-01-02-step-halving.json` wrote the [result file](../../../reports/tables/CTRL-01-02-step-halving.json), which also names the environment. The case is a constructed oscillator with 100 samples of 0.1 and a constant action. The error is the largest deviation of a state from the exact step on the sample grid. The time is the median of 15 runs in milliseconds and includes the overhead of the loop.

| Integrator step | Euler error | Order | Time | RK4 error | Order | Time |
|---|---|---|---|---|---|---|
| 0.1 | 8.26e-01 |  | 2.4 | 4.98e-05 |  | 4.0 |
| 0.05 | 2.52e-01 | 1.72 | 2.6 | 3.09e-06 | 4.01 | 5.5 |
| 0.025 | 1.06e-01 | 1.25 | 3.5 | 1.92e-07 | 4.00 | 9.4 |
| 0.0125 | 4.93e-02 | 1.10 | 4.8 | 1.20e-08 | 4.00 | 16.9 |
| 0.00625 | 2.38e-02 | 1.05 | 8.0 | 7.49e-10 | 4.00 | 34.6 |
| 0.003125 | 1.17e-02 | 1.02 | 14.7 | 4.68e-11 | 4.00 | 65.9 |
| 0.0015625 | 5.80e-03 | 1.01 | 27.3 | 2.92e-12 | 4.00 | 122.8 |

The errors describe this case only. The times belong to one machine, and the spread is in the result file.

### Negative findings

The usual formula of Van Loan for the process noise contains growing exponentials and fails for a stiff plant whose states share a fast and an integrating mode. It is therefore applied to a short time only and then doubled. `test_process_noise_stays_accurate_for_a_stiff_plant` covers this case and fails without the doubling. A first version of the test used uncoupled states, for which the usual formula is accurate, and proved nothing. Euler with a step far above the time constant diverges, and the loop then stops with a `FloatingPointError`.

### Limits

`run_reference_loop` keeps its own loop because its test compares exact floating point values with the guide. The integrators have a fixed step and no error control. The noise is added per sample and not inside a sample. The trajectory is kept in memory. The loop has no measurement delay, observer or fallback, which belong to CTRL-01-04 and CTRL-01-05.

### Definition of done

Data rights, a model card, migration and a comparison of controllers are not concerned because this feature has no external data, no trained model, no earlier interface and no candidate. Cancellation and memory limit are not concerned because a run has a fixed number of steps.

### CI run

- 2026-12-31: The [CI run 53047046568](https://github.com/BenBotsch/ControlSystemsLab/actions/runs/53047046568) on commit `254739f` succeeded. 87 tests passed on `ubuntu-24.04` with Python 3.12.3 and on `windows-2025` with Python 3.12.10, and the wheel installed its dependencies on both. The maintainer accepted ADR-005. The status is `done`.
