---
id: CTRL-03-01
title: "Trial data analysis and splits by trial"
epic: CTRL-03
status: review
priority: p1
owner: unassigned
depends_on: [CTRL-01-05]
created_at: 2026-12-31
updated_at: 2027-01-01
---

# CTRL-03-01 Trial data analysis and splits by trial

Epic [CTRL-03](../epics/CTRL-03-identification-and-discovery.md) System identification and physics discovery

## Goal

Prepare input and output data so that no information leaks into the test data.

## Scope

- Analysis of units, dead time, excitation, saturation and known measurement errors
- Time windows are split by trial series
- Scaling and parameter search use training data only

## Not in scope

Model fitting.

## Acceptance

- [x] No trial appears in two partitions
- [x] Test data does not influence scaling

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `trial_in_one_partition`
- `scaling_uses_train_only`

## Expected artifacts

- `src/controlsystemslab/domain/identification/`
- `protocols/identification/v1/`

## Depends on

- [CTRL-01-05](CTRL-01-05-deterministic-loop-and-replay.md) Deterministic simulation loop and replay

## Source

Chapter 1 section CTRL-03 step 1. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2027-01-01: Implemented the recordings, the split by trial, the analysis, windows, scaling, folds and the draft of the protocol. The conventions are in [ADR-011](../../adr/ADR-011-identification-data.md) with the status `proposed`. The status is `review`, because CI has not run on GitHub yet.
- 2027-01-01: The maintainer accepted [ADR-011](../../adr/ADR-011-identification-data.md).

### State of the acceptance criteria

| Criterion | State | Evidence |
|---|---|---|
| No trial appears in two partitions | Met | `test_trial_in_one_partition`, `test_all_recordings_of_a_trial_stay_together` and `test_folds_for_the_parameter_search_keep_trials_together` |
| Test data does not influence scaling | Met | `test_scaling_uses_train_only` multiplies all test outputs by 1000 and gets the same scaling. `test_nothing_is_learned_from_another_partition` covers the other functions that learn |

### Executed checks

The checks ran on Windows 11 with Python 3.12, NumPy 2.6.0 and SciPy 1.18.1.

| Command | Result |
|---|---|
| `uv run --locked pytest -q` on the new test file before the implementation | Failed during the import of the new modules, as expected |
| `uv run --locked pytest -q` | 542 passed, 1 deselected, 6 subtests passed |
| The same tests with Python 3.13.14 in a separate environment | 542 passed, 1 deselected, 6 subtests passed |
| `uv run --locked pytest -q -m network` | 1 passed |
| `python -m unittest discover -s tests` | 10 passed |
| `uv run --locked ruff check .`, `ruff format --check .` and `mypy` | No findings |

The estimate on the training partition gives a dead time from 1.5 s up to but without 2.0 s. The constructed plant has 1.5 s. `test_the_protocol_fits_the_dataset` checks this.

### Negative findings

The first version of the dead time estimate reported a reaction at lag zero for a binary input that holds each value for three samples, although the true lag was seven. The first explanation was an unequal variance of the samples. A simulation with 200 seeds per case refuted it, because a statistic for unequal variance made the same mistake. The cause was a filter of too low order, which left a correlation in the input. The estimate now refuses such an input. The simulation was not stored, and `test_an_input_that_is_not_whitened_is_rejected` keeps the case.

The order in the draft of the protocol was raised from 8 to 16 before any use. Order 8 passes the new check on the stored data, but the orders 10, 12 and 14 do not. Every checked order from 16 to 24 passes. The estimate is the same for all orders that pass.

Of 30 deliberate errors in copies of the source, 25 were detected at first. One of the remaining five changed nothing, because the order of the columns has no effect, and the needless reversal was removed. The other four showed gaps in the tests. One test compared digests that contain the seed itself and therefore proved nothing about the split. After the corrections all four are detected.

### Changes of shared interfaces

The checks of files and manifests moved from `scenario_files.py` to `dataset_files.py`, and the choice of a partition moved from `scenarios.py` to `partitions.py`. Both loaders use them. The behaviour of `load_scenarios` is unchanged, and `MAX_BYTES` is now imported from `dataset_files.py`.

### Limits

A recording has one input and one output. All data come from one simulated plant that is linear and runs in an open loop. The estimate of the dead time is not valid for data from a closed loop, and the code cannot recognise such data. The excitation is reported, but no threshold decides whether it is sufficient. The quality of a model is unmeasured, because no model is fitted. The test partition is public and no sealed test set.

### Definition of done

The recordings are constructed, so no foreign rights are concerned. A model card and a comparison are not concerned, because there is no model. No result is published.
