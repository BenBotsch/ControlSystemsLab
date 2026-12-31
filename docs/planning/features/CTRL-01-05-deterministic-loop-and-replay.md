---
id: CTRL-01-05
title: "Deterministic simulation loop and replay"
epic: CTRL-01
status: done
priority: p0
owner: unassigned
depends_on: [CTRL-01-04]
created_at: 2026-12-31
updated_at: 2027-01-01
---

# CTRL-01-05 Deterministic simulation loop and replay

Epic [CTRL-01](../epics/CTRL-01-modelling-and-numerics.md) Modelling and numerical core

## Goal

Run plant, measurement, observer, controller and limiter in a fixed order and replay the run exactly.

## Scope

- Loop of plant, measurement model with delay, observer, controller and limit with fallback
- The reference state is visible to the scorer only
- Seeds for noise and disturbances
- Recording of a StepTrace per step

## Not in scope

Persistence in a database.

## Acceptance

- [x] Two replays with the same seed produce identical traces
- [x] No controller can access the reference state

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `replay_is_identical`
- `reference_state_is_isolated`

## Expected artifacts

- `src/controlsystemslab/domain/simulation/`
- `src/controlsystemslab/application/run_study.py`

## Depends on

- [CTRL-01-04](CTRL-01-04-data-objects-and-measurement-model.md) Data objects, measurement model and reproducible clock

## Source

Chapter 1 leading question and section CTRL-01. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Implemented the loop in `closed_loop.py`, the interfaces of observer and controller in `roles.py` and the use case with the comparison of two runs in `run_study.py`. The status stays `planned`, because the planning check permits `review` only after CTRL-01-04 is done. CI has not run on GitHub yet.
- 2027-01-01: The maintainer accepted [ADR-001](../../adr/ADR-001-available-information.md) and [ADR-008](../../adr/ADR-008-closed-loop-and-replay.md).

### State of the acceptance criteria

| Criterion | State | Evidence |
|---|---|---|
| Two replays with the same seed are identical | Met on one computer | `test_replay_is_identical` with delay, observer, process noise and two disturbances, and `test_the_same_objects_can_run_again` |
| No controller can access the reference state | Met for everything the loop hands over | `test_reference_state_is_isolated` searches all objects that the controller can reach, and `test_an_unobservable_state_does_not_reach_the_controller` compares two runs |

### Executed checks

The checks ran on Windows 11 with Python 3.12, NumPy 2.6.0 and SciPy 1.18.1.

| Command | Result |
|---|---|
| `uv run --locked pytest -q tests/unit/test_closed_loop.py` before the implementation | Failed during the import of the new modules, as expected |
| `uv run --locked pytest -q`, run in two parallel parts | 284 passed, 1 deselected, 6 subtests passed |
| `uv run --locked pytest -q -m network` | 1 passed |
| `uv run --locked ruff check .`, `ruff format --check .` and `mypy` | No findings |

Two separate processes with different hash seeds gave the same states, actions and estimates. This was tried once and is no permanent test. With the PI controller the loop agrees with the reference loop of CTRL-01-01 within 1e-12 over 200 steps.

Nine deliberate errors were detected in copies of the source. They ignored the delay, handed the state to the controller, shared a noise stream between sensor and process, shared one between two disturbances, drew noise without a seed, skipped the reset, computed times in binary fractions, gave the plant the action without limits and ignored the last state in the comparison.

### Negative findings

The first version of the tests missed two of the nine errors. The test for independent noise used a covariance in which a shared stream could not show, and no test covered the state after the last decision. Both tests were corrected.

### Changes of shared interfaces

`StepTrace.duration` may be None if the compute time was not measured. The port for the clock has the additional protocol `SteppedClock` with `advance`. No published version contains the earlier form, so there is no migration.

### Limits

Python cannot stop a controller that inspects the interpreter stack on purpose. The isolation holds for the objects that the loop hands over. A controller whose `reset` is incomplete breaks the replay, and `first_difference` reports it. The queue shows only the newest measurement, so an observer misses an older one that becomes available in the same sample. The loop has no observer and no registered strategy yet, they belong to CTRL-04-01 and CTRL-02-01. Fallback without latching is no safety monitor, and no SafetyReport is written. ControllerState is not used yet. A run is kept in memory and cannot be resumed after a cancellation. Compute times and memory are unmeasured.

### Definition of done

Data rights, a model card and a comparison of controllers are not concerned because this feature has no external data, no trained model and no candidate. No result is published.

### CI run

- 2027-01-01: The [CI run 53057334416](https://github.com/BenBotsch/ControlSystemsLab/actions/runs/53057334416) on commit `661a8a9` succeeded. 381 tests passed on `ubuntu-24.04` with Python 3.12.3 and 3.13.14 and on `windows-2025` with Python 3.12.10 and 3.13.17. The status is `done`.
