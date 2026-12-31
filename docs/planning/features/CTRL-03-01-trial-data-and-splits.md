---
id: CTRL-03-01
title: "Trial data analysis and splits by trial"
epic: CTRL-03
status: planned
priority: p1
owner: unassigned
depends_on: [CTRL-01-05]
created_at: 2026-12-31
updated_at: 2026-12-31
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

- [ ] No trial appears in two partitions
- [ ] Test data does not influence scaling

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
