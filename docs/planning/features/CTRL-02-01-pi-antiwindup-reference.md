---
id: CTRL-02-01
title: "Loader, data manifest and reference strategy pi_antiwindup"
epic: CTRL-02
status: review
priority: p0
owner: unassigned
depends_on: [CTRL-01-05, RK-01-06]
created_at: 2026-12-31
updated_at: 2027-01-01
---

# CTRL-02-01 Loader, data manifest and reference strategy pi_antiwindup

Epic [CTRL-02](../epics/CTRL-02-algorithms-and-tuning.md) Algorithm families and tuning

## Goal

Provide the reference strategy of the pilot study. This is the second planned pull request.

## Scope

- First loader and data manifest for the development cases
- Strategy port with a registered `pi_antiwindup`
- Anti-windup by conditional integration or back-calculation, fed with the applied action

## Not in scope

Other controller families.

## Acceptance

- [x] Groups and time availability are checked
- [x] The strategy has no access to reference labels
- [x] Integrator behaviour at saturation is tested

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `antiwindup_stops_integration`
- `no_access_to_labels`
- `group_in_one_partition`

## Expected artifacts

- `src/controlsystemslab/ports/strategy.py`
- `src/controlsystemslab/domain/controllers/`
- `data/manifests/`

## Depends on

- [CTRL-01-05](CTRL-01-05-deterministic-loop-and-replay.md) Deterministic simulation loop and replay
- [RK-01-06](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-01-06-schema-export-and-compatibility.md) Schema export with valid, invalid and older examples (ResearchKit)

## Source

Chapter 1 section CTRL-02, chapter 7 pull request 2. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2027-01-01: Implemented the loader, 12 constructed cases with manifests, the strategy port, the registry and `pi_antiwindup@1`. The conventions are in [ADR-010](../../adr/ADR-010-cases-and-strategies.md) with the status `proposed`. The status is `review`, because CI has not run on GitHub yet.
- 2027-01-01: The maintainer accepted [ADR-010](../../adr/ADR-010-cases-and-strategies.md).

### State of the acceptance criteria

| Criterion | State | Evidence |
|---|---|---|
| Groups and time availability are checked | Met | `test_group_in_one_partition`, `test_one_plant_under_two_groups_blocks`, `test_a_case_with_an_error_blocks` and `test_no_measurement_is_used_before_it_is_available` |
| No access to reference labels | Met | `test_no_access_to_labels` and `test_the_future_of_a_case_does_not_change_earlier_actions` |
| Integrator behaviour at saturation | Met | `test_antiwindup_stops_integration`, `test_the_applied_action_decides_and_not_the_limits_of_the_task`, `test_an_error_that_leads_out_of_the_limit_is_integrated` and `test_the_strategy_leaves_the_limit_as_soon_as_the_set_point_drops` |

### Executed checks

The checks ran on Windows 11 with Python 3.12, NumPy 2.6.0 and SciPy 1.18.1.

| Command | Result |
|---|---|
| `uv run --locked pytest -q` on the two new test files before the implementation | Failed during the import of the new modules, as expected |
| `uv run --locked pytest -q` | 469 passed, 1 deselected, 6 subtests passed |
| The same tests with Python 3.13.14 in a separate environment | 469 passed, 1 deselected, 6 subtests passed |
| `uv run --locked pytest -q -m network` | 1 passed |
| `python -m unittest discover -s tests` | 10 passed |
| `uv run --locked ruff check .`, `ruff format --check .` and `mypy` | No findings |

The requests of the strategy agree with the reference loop of CTRL-01-01 within 1e-12.

### Negative findings

One expectation was wrong when it was written. The test demanded that the action stays exactly on the limit while the set point cannot be reached. Conditional integration lets the request swing around the limit, and the executed action fell to 1.193 with a limit of 1.2 after tick 50. The test now permits this, and the control law was not changed.

Of 27 deliberate errors in copies of the source, 26 were detected at first. The remaining one integrated an old error again while measurements were missing. The test had reported an action that hid this. After a correction of the test this error is detected as well.

### Changes of shared interfaces

The checks of JSON values and the reader of a plant moved from `control_case.py` to `json_values.py` and `plants/models.py`. A control case still accepts the plant kind `pt1` only, and a test covers this. The rule for the integrator is a function of its own that `pi_step` and the strategy share. The folder `bootstrap/` has a rule in the import test.

### Limits

The gains in the tests are not tuned, and the quality of control on the cases is unmeasured. All cases have one actuator and one output without a unit, and their plants are linear. There is no test set. The task has no operation for learning or tuning, because no strategy needs it yet. The loader reads the whole file, so the cases of other partitions are in memory during the check and are not returned. ComponentSpec with a digest of the resolved configuration is not implemented. An actuator that rounds its values never executes a request exactly, and the rule would then treat every sample as limited. The simulated actuator does not round.

### Definition of done

The cases are constructed, so no foreign rights are concerned. A model card and a comparison are not concerned, because there is no trained model and no candidate. No result is published.
