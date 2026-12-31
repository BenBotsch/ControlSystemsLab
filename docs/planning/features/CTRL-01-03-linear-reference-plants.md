---
id: CTRL-01-03
title: "Reference plants PT2, dead time and spring-mass-damper"
epic: CTRL-01
status: done
priority: p1
owner: unassigned
depends_on: [CTRL-01-02]
created_at: 2026-12-31
updated_at: 2027-01-01
---

# CTRL-01-03 Reference plants PT2, dead time and spring-mass-damper

Epic [CTRL-01](../epics/CTRL-01-modelling-and-numerics.md) Modelling and numerical core

## Goal

Cover the plants of stage A so that overshoot and phase lag can be checked against analytic results.

## Scope

- PT2
- Dead time
- Spring-mass-damper

## Not in scope

Plants of the stages B to E.

## Acceptance

- [x] Each plant is compared with its analytic solution
- [x] Overshoot and phase lag are reported

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `pt2_overshoot`
- `dead_time_shifts_response`
- `mass_spring_damper_analytic`

## Expected artifacts

- `src/controlsystemslab/domain/plants/`
- `src/controlsystemslab/domain/metrics.py` with overshoot and phase lag
- `reports/tables/CTRL-01-03-plant-responses.json`

## Depends on

- [CTRL-01-02](CTRL-01-02-discretisation-and-integrators.md) Exact step, Euler and RK4 for linear plants

## Source

Chapter 1 section CTRL-01, plant table stage A. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Implemented the second order plants in `second_order.py`, the dead time in `dead_time.py` and the two metrics in `domain/metrics.py`. The status is `review` because CI has not run on GitHub yet. CTRL-01-06 extends the same metrics file.

### State of the acceptance criteria

| Criterion | State | Evidence |
|---|---|---|
| Comparison with the analytic solution | Met | `test_pt2_step_response`, `test_mass_spring_damper_analytic` and `test_dead_time_shifts_response` |
| Overshoot and phase lag | Met | `test_pt2_overshoot`, `test_phase_lag_matches_the_frequency_response` and the table below |

### Conventions

The overshoot is the share by which the response from zero exceeds its final value. The phase lag is the lag of the settled output behind the sine of the controller, from zero up to a full turn. The dead time acts at the input of the plant and may lie between two samples. The past actions are part of the state.

### Executed checks

The checks ran on Windows 11 with Python 3.12, NumPy 2.6.0 and SciPy 1.18.1.

| Command | Result |
|---|---|
| `uv run --locked pytest -q tests/unit/test_reference_plants.py` before the implementation | Failed during the import of the new modules, as expected |
| `uv run --locked pytest -q` | 133 passed, 1 deselected, 6 subtests passed |
| `uv run --locked pytest -q -m network` | 1 passed |
| `uv run --locked ruff check .`, `ruff format --check .` and `mypy` | No findings |

Two deliberate errors were detected and reverted. Four tests failed when the part of the dead time between two samples was ignored, and two tests failed when the feedthrough used the wrong past action.

### Measured values

The command `uv run --locked python scripts/plant_responses.py reports/tables/CTRL-01-03-plant-responses.json` wrote the [result file](../../../reports/tables/CTRL-01-03-plant-responses.json) with all parameters. The sample time is 0.01, and the lag belongs to an angular frequency of 2. The step responses deviate from the analytic solution by less than 1e-14.

| Plant | Overshoot | Analytic | Phase lag | Analytic | Analytic with half a sample |
|---|---|---|---|---|---|
| PT1 with a dead time of 0.255 | 0 | 0 | 1.30538 | 1.29540 | 1.30540 |
| PT2 with a damping ratio of 0.3 | 0.37232 | 0.37233 | 1.58080 | 1.57080 | 1.58080 |
| Spring-mass-damper | 0.52661 | 0.52662 | 1.58079 | 1.57080 | 1.58080 |

### Negative findings

The simulated phase lag does not equal the lag of the continuous plant. Holding the action over a sample adds about half a sample of delay, which is 0.01 radians in the table. The first version of the phase test failed for the spring-mass-damper because its transient had not decayed. The damping of that test case was raised, and the tolerance stayed unchanged.

### Limits

The overshoot is read from samples and may miss the peak between them. Whole turns of the phase lag are not visible in a settled oscillation, and the caller has to remove the transient. A plant with dead time exists only as a discrete plant, and its number of states grows with the dead time divided by the sample time. The second order plants have no arguments for noise yet.

### Definition of done

Data rights, a model card, migration and a comparison of controllers are not concerned because this feature has no external data, no trained model, no changed interface and no candidate. Cancellation and memory limit are not concerned because a run has a fixed number of steps.

### CI run

- 2027-01-01: The [CI run 53057334416](https://github.com/BenBotsch/ControlSystemsLab/actions/runs/53057334416) on commit `661a8a9` succeeded. 381 tests passed on `ubuntu-24.04` with Python 3.12.3 and 3.13.14 and on `windows-2025` with Python 3.12.10 and 3.13.17. The status is `done`.
