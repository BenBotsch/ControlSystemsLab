---
id: CTRL-02-05
title: "Paired pilot study of PI and MPC"
epic: CTRL-02
status: planned
priority: p0
owner: unassigned
depends_on: [CTRL-02-04, CTRL-01-06, RK-02-04]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-02-05 Paired pilot study of PI and MPC

Epic [CTRL-02](../epics/CTRL-02-algorithms-and-tuning.md) Algorithm families and tuning

## Goal

Answer the leading question for the first time. This is the second half of the third planned pull request.

## Scope

- Study `controlsystemslab-pilot-01` from `examples/study.json` with metric integral_absolute_error@1 and seeds 17, 29 and 43
- Same plant, start values, set points and disturbances per strategy
- Protocol, metrics and splits under `protocols/primary/v1/`
- Hypothesis, exclusions, minimum improvement and maximum acceptable harm fixed before the first result
- A run with model error, so that the plant differs from the model the controller was designed for

## Not in scope

A release claim on a sealed holdout.

## Acceptance

- [ ] Hard limits are checked before the metric
- [ ] Aborted episodes stay in the denominator
- [ ] Paired difference, confidence interval, failures, run time and limits are reported
- [ ] An unclear result leaves the reference in place
- [ ] Unresolvable resources block the run
- [ ] Deterministic strategies count independent scenarios only
- [ ] The model error is stated and both strategies are scored with and without it

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `aborted_episode_stays_in_denominator`
- `unresolved_digest_blocks_run`
- `paired_resampling_uses_same_groups`

## Expected artifacts

- `protocols/primary/v1/`
- `src/controlsystemslab/application/compare.py`
- `reports/`

## Depends on

- [CTRL-02-04](CTRL-02-04-constrained-mpc.md) Constrained MPC with solver budget and fallback
- [CTRL-01-06](CTRL-01-06-control-metrics.md) Control quality metrics and limit violations
- [RK-02-04](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-02-04-paired-statistics.md) Paired group statistics (ResearchKit)

## Source

Chapter 5, chapter 7 pull request 3. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Added the model error of the leading question to the scope.
