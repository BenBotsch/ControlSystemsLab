---
id: CTRL-03-04
title: "Nonlinear identification"
epic: CTRL-03
status: planned
priority: p2
owner: unassigned
depends_on: [CTRL-03-03]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-03-04 Nonlinear identification

Epic [CTRL-03](../epics/CTRL-03-identification-and-discovery.md) System identification and physics discovery

## Goal

Add nonlinear model classes.

## Scope

- NARX
- Hammerstein-Wiener
- Gaussian processes

## Not in scope

Neural and symbolic models.

## Acceptance

- [ ] Each class is compared with the linear reference under a comparable training budget

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `training_budget_is_logged`

## Expected artifacts

- `src/controlsystemslab/domain/identification/`

## Depends on

- [CTRL-03-03](CTRL-03-03-model-evaluation.md) Rollout, extrapolation and closed-loop evaluation

## Source

Chapter 1 section CTRL-03 step 2. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
