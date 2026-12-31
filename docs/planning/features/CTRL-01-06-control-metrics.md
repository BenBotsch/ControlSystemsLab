---
id: CTRL-01-06
title: "Control quality metrics and limit violations"
epic: CTRL-01
status: done
priority: p0
owner: unassigned
depends_on: [CTRL-01-05]
created_at: 2026-12-31
updated_at: 2027-01-01
---

# CTRL-01-06 Control quality metrics and limit violations

Epic [CTRL-01](../epics/CTRL-01-modelling-and-numerics.md) Modelling and numerical core

## Goal

Report control quality with defined formulas and units.

## Scope

- IAE, ISE, ITAE and control effort J_u
- Rise time from 10 to 90 percent, overshoot, steady-state error and lasting settling within a band fixed in advance
- Limit violations listed separately and before any Pareto plot
- Metric records with value range, strata, interval method and error reasons

## Not in scope

Energy in physical units without a power model. J_u is control effort only.

## Acceptance

- [x] Each metric has a test with a hand-calculated value
- [x] A run that never reaches the band is marked as not settled
- [x] Metrics of different horizons or units are not compared
- [x] A signal that enters the band and leaves it again has not settled at the first entry
- [x] An undefined metric, for example without positive cases, differs from a technical error

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `iae_hand_value`
- `never_settled_is_flagged`
- `incompatible_horizon_rejected`
- `leaving_the_band_is_not_settled`
- `undefined_differs_from_error`

## Expected artifacts

- `src/controlsystemslab/domain/metrics.py`

## Depends on

- [CTRL-01-05](CTRL-01-05-deterministic-loop-and-replay.md) Deterministic simulation loop and replay

## Source

Chapter 1 CPU reference and metrics. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Completed after a second comparison with the guide.
- 2027-01-01: Implemented the formulas in `metrics.py`, the metric records and their comparison in `scores.py` and the scorer in `score_run.py`. The conventions are in [ADR-009](../../adr/ADR-009-control-metrics.md). The status stays `planned`, because the planning check permits `review` only after CTRL-01-05 is done. CI has not run on GitHub yet.
- 2027-01-01: The maintainer accepted [ADR-009](../../adr/ADR-009-control-metrics.md).

### State of the acceptance criteria

| Criterion | State | Evidence |
|---|---|---|
| Each metric has a hand-calculated value | Met | `test_iae_hand_value` and the tests of ISE, ITAE, effort, rise time, settling time and steady-state error in `test_control_metrics.py`. Overshoot is tested in `test_reference_plants.py` |
| A run that never reaches the band is marked | Met | `test_never_settled_is_flagged` and `test_a_run_that_never_reaches_the_band_is_marked` |
| Different horizons or units are not compared | Met | `test_incompatible_horizon_rejected`, also for version, conditions and stratum |
| Leaving the band again is not settled | Met | `test_leaving_the_band_is_not_settled` |
| Undefined differs from a technical error | Met | `test_undefined_differs_from_error`, `test_an_overflow_is_a_technical_error` and `test_an_aborted_run_keeps_its_place_in_the_report` |

### Executed checks

The checks ran on Windows 11 with Python 3.12, NumPy 2.6.0 and SciPy 1.18.1.

| Command | Result |
|---|---|
| `uv run --locked pytest -q tests/unit/test_control_metrics.py` before the implementation | Failed during the import of the new modules, as expected |
| `uv run --locked pytest -q`, run in two parallel parts | 373 passed, 1 deselected, 6 subtests passed |
| The same tests with Python 3.13.14 in a separate environment | 373 passed, 1 deselected, 6 subtests passed |
| `uv run --locked pytest -q -m network` | 1 passed |
| `uv run --locked ruff check .`, `ruff format --check .` and `mypy` | No findings |

IAE and effort of a run agree with the reference loop of CTRL-01-01 within 1e-12. Sixteen deliberate errors in copies of the source were detected. They concerned the formulas, the band, the hold time, the comparison, the status, the limits and the reference output.

### Negative findings

A review before the first push found three errors, and each has a regression test now. The horizon was a product of binary fractions, so runs of 0.3 seconds with different sample times were not comparable. A run was scored with the sample time of another setup without a warning, which halved its IAE in the example. An output that is not finite ended a run with a ValueError instead of the FloatingPointError of a state. The same agent wrote and reviewed the code, so this was no independent review.

### Changes of shared interfaces

`StudyRun` has the additional field `reference_outputs`, and `first_difference` compares it. One expected value in `test_closed_loop.py` changed from tick 4 to tick 2 for this reason. The disturbance of the output starts at tick 2 and was visible only after the delay of the sensor before.

### Limits

The records hold single runs. Strata and intervals have fields and checks, but no method computes an interval and nothing aggregates runs. The minimal form was compared with the fields of the example schema and not validated by a schema library. It has no reason, so `failed_report` and `Score` are needed to see why a value is missing. The caller has to turn an aborted run into a failed report. There is no Pareto plot yet, the report offers `within_limits` for it. Limits are checked for outputs only and at the samples only. Every limit report repeats the first fallback and restart of the run.

### Definition of done

Data rights, a model card and a comparison of controllers are not concerned because this feature has no external data, no trained model and no candidate. No result is published.

### CI run

- 2027-01-01: The [CI run 53057334416](https://github.com/BenBotsch/ControlSystemsLab/actions/runs/53057334416) on commit `661a8a9` succeeded. 381 tests passed on `ubuntu-24.04` with Python 3.12.3 and 3.13.14 and on `windows-2025` with Python 3.12.10 and 3.13.17. The status is `done`.
