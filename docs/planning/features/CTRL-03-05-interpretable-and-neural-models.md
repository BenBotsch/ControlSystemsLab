---
id: CTRL-03-05
title: "Sparse, symbolic and neural models"
epic: CTRL-03
status: planned
priority: p2
owner: unassigned
depends_on: [CTRL-03-03]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-03-05 Sparse, symbolic and neural models

Epic [CTRL-03](../epics/CTRL-03-identification-and-discovery.md) System identification and physics discovery

## Goal

Discover interpretable equations and compare them with neural models.

## Scope

- PySINDy with sparse regression of dX against a library, and PySR
- Neural ODE, neural state space models, Koopman approaches, PINNs and operator learning
- Smoothing is fitted per training window

## Not in scope

Physical laws claimed from a fit alone.

## Acceptance

- [ ] Sensitivity to the choice of derivative is reported
- [ ] All models get comparable training budgets

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `smoothing_fitted_per_window`
- `derivative_sensitivity_reported`

## Expected artifacts

- `src/controlsystemslab/adapters/`
- `research/findings/`

## Depends on

- [CTRL-03-03](CTRL-03-03-model-evaluation.md) Rollout, extrapolation and closed-loop evaluation

## Source

Chapter 1 section CTRL-03 steps 3 and 4. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
