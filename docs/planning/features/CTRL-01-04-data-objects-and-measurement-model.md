---
id: CTRL-01-04
title: "Data objects, measurement model and reproducible clock"
epic: CTRL-01
status: done
priority: p0
owner: unassigned
depends_on: [CTRL-01-02, RK-01-02]
created_at: 2026-12-31
updated_at: 2027-01-01
---

# CTRL-01-04 Data objects, measurement model and reproducible clock

Epic [CTRL-01](../epics/CTRL-01-modelling-and-numerics.md) Modelling and numerical core

## Goal

Describe plants, measurements, controller states, disturbances, traces and safety results with checked fields.

## Scope

- PlantSpec with state names, units, start value, integrator and parameter limits
- Measurement with tick, observed_at, available_at, covariance, frame_id and quality
- ControllerState with integrator, last valid value, mode, solver revision and warm start
- DisturbanceSpec with seed, start, end, channel, unit, type and intensity
- StepTrace with reference, estimate, requested and applied action, duration and error reason
- SafetyReport with invariant, smallest margin, first violation, fallback and restart
- Measurement model with noise and delay, clock port with `now` and `available_at`

## Not in scope

State estimation.

## Acceptance

- [x] The example in `examples/data-objects.json` loads and validates
- [x] A dimensionally wrong input is rejected
- [x] A measurement cannot be read before its available_at

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `example_objects_validate`
- `wrong_dimension_rejected`
- `late_measurement_is_hidden`

## Expected artifacts

- `src/controlsystemslab/domain/`
- `src/controlsystemslab/ports/clock.py`
- `src/controlsystemslab/adapters/simulated_clock.py`

## Depends on

- [CTRL-01-02](CTRL-01-02-discretisation-and-integrators.md) Exact step, Euler and RK4 for linear plants
- [RK-01-02](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-01-02-identity-and-digest.md) Identifiers, time values and canonical digests (ResearchKit)

## Source

Chapter 1 data objects, chapter 3 common development contracts. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Both dependencies are done, so the status is `ready`. The maintainer accepted [ADR-006](../../adr/ADR-006-researchkit-dependency.md), and `bb-research-contracts` became a dependency.
- 2026-12-31: Implemented the descriptions in `specs.py`, the measurements in `measurements.py`, the records in `records.py`, the reader of the example in `control_case.py` and the clock as port and simulated adapter. The status is `review` because CI has not run on GitHub yet.
- 2026-12-31: The maintainer accepted [ADR-007](../../adr/ADR-007-time-and-measurements.md).

### State of the acceptance criteria

| Criterion | State | Evidence |
|---|---|---|
| The example loads and validates | Met | `test_example_objects_validate`, and 19 variants with one error are rejected |
| Wrong dimensions are rejected | Met | `test_wrong_dimension_rejected` for sizes and `test_a_reader_states_the_expected_units` for units |
| No reading before `available_at` | Met | `test_late_measurement_is_hidden` and `test_measurement_appears_exactly_at_its_available_time` |

### Executed checks

The checks ran on Windows 11 with Python 3.12, NumPy 2.6.0, SciPy 1.18.1 and `bb-research-contracts` 0.1.0.

| Command | Result |
|---|---|
| `uv run --locked pytest -q tests/unit/test_data_objects.py` before the implementation | Failed during the import of the new modules, as expected |
| `uv run --locked pytest -q` | 230 passed, 1 deselected, 6 subtests passed |
| `uv run --locked pytest -q -m network` | 1 passed, the wheel installs `bb-research-contracts` from its own metadata |
| `uv run --locked ruff check .`, `ruff format --check .` and `mypy` | No findings |

Four deliberate errors were detected and reverted. They ignored the delay, released a measurement one instant too late, let the last arrival win and ignored the unit.

### Negative findings

The first version answered very large numbers in the input with an `OverflowError` instead of a rejection. Three variants of the example cover this. `pip-audit` cannot check the ResearchKit package, see [ADR-006](../../adr/ADR-006-researchkit-dependency.md).

### Limits

The feature runs no experiment and publishes no value. The queue hides a late measurement, but the function `simulate` does not use it yet. The connection belongs to CTRL-01-05. The delay is constant per sensor. Units are compared as text, so `s` and `ms` are different and not convertible. The reader of control cases knows the plant `pt1` and the controller `pi` only. A disturbance is a description, and nothing applies it yet. Its kinds are step and noise. There is no clock for real time.

### Definition of done

Data rights, a model card, migration and a comparison of controllers are not concerned because this feature has no external data, no trained model, no earlier format and no candidate. Cancellation and memory limit are not concerned because the feature starts no run.

### CI run

- 2027-01-01: The [CI run 53057334416](https://github.com/BenBotsch/ControlSystemsLab/actions/runs/53057334416) on commit `661a8a9` succeeded. 381 tests passed on `ubuntu-24.04` with Python 3.12.3 and 3.13.14 and on `windows-2025` with Python 3.12.10 and 3.13.17. The status is `done`.
