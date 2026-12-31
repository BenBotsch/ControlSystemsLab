---
id: CTRL-03-03
title: "Rollout, extrapolation and closed-loop evaluation"
epic: CTRL-03
status: planned
priority: p1
owner: unassigned
depends_on: [CTRL-03-02]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-03-03 Rollout, extrapolation and closed-loop evaluation

Epic [CTRL-03](../epics/CTRL-03-identification-and-discovery.md) System identification and physics discovery

## Goal

Judge models by what they are used for.

## Scope

- One-step error, free rollout, extrapolation and closed loop are scored separately

## Not in scope

A single combined score.

## Acceptance

- [ ] A model with a small one-step error that diverges in the free rollout is visible in the report
- [ ] Results come from unseen trial series

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `divergence_is_reported`

## Expected artifacts

- `src/controlsystemslab/application/compare.py`
- `reports/`

## Depends on

- [CTRL-03-02](CTRL-03-02-linear-identification.md) Linear identification references

## Source

Chapter 1 section CTRL-03 step 5. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
