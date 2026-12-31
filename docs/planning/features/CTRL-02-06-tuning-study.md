---
id: CTRL-02-06
title: "Tuning methods under equal budgets"
epic: CTRL-02
status: planned
priority: p1
owner: unassigned
depends_on: [CTRL-02-05]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-02-06 Tuning methods under equal budgets

Epic [CTRL-02](../epics/CTRL-02-algorithms-and-tuning.md) Algorithm families and tuning

## Goal

Measure which tuning method finds better controllers for the same effort.

## Scope

- Grid and random search against Bayesian optimisation with Optuna, CMA-ES, differential evolution, particle swarm and NSGA-II
- Equal number of simulation evaluations and additionally equal wall time

## Not in scope

Automatic transfer of tuned parameters to hardware.

## Acceptance

- [ ] The budget of each method is logged and equal
- [ ] Tuning cost appears in the report

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `equal_evaluation_budget`

## Expected artifacts

- `research/findings/`

## Depends on

- [CTRL-02-05](CTRL-02-05-paired-comparison-pilot.md) Paired pilot study of PI and MPC

## Source

Chapter 1 section CTRL-02 tuning. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
