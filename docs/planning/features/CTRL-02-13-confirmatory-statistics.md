---
id: CTRL-02-13
title: "Confirmatory statistics of controller studies"
epic: CTRL-02
status: planned
priority: p2
owner: unassigned
depends_on: [CTRL-02-05, RK-02-04]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-02-13 Confirmatory statistics of controller studies

Epic [CTRL-02](../epics/CTRL-02-algorithms-and-tuning.md) Algorithm families and tuning

## Goal

Apply the shared statistics of ResearchKit to studies with several comparisons or dependent data.

## Scope

- Block bootstrap for temporal dependence and McNemar for paired binary results
- Holm correction for several confirmatory comparisons
- Full recomputation of non-additive metrics on each draw
- Technical aborts, abstentions and wrong results reported separately with coverage
- Effect size, interval and number of cases, and single results when groups are few
- Sample size planned from the spread of a pilot with several seeds and the smallest relevant difference

## Not in scope

An own implementation of methods that ResearchKit provides.

## Acceptance

- [ ] Planned cases stay in the denominator
- [ ] A study with several confirmatory comparisons reports corrected values
- [ ] Dependent time series are resampled in blocks
- [ ] A confirmatory study states its sample size and what the size rests on

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `holm_applied_to_confirmatory_set`
- `blocks_used_for_time_series`
- `sample_size_plan_recorded`

## Expected artifacts

- `src/controlsystemslab/application/compare.py`, `reports/`

## Depends on

- [CTRL-02-05](CTRL-02-05-paired-comparison-pilot.md) Paired pilot study of PI and MPC
- [RK-02-04](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-02-04-paired-statistics.md) Paired group statistics (ResearchKit)

## Source

Chapter 5 statistics. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Added after a comparison of the guide with the backlog. No implementation and no measurement yet.
- 2026-12-31: Completed after a second comparison with the guide.
