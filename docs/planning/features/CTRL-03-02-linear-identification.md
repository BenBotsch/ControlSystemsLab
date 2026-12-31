---
id: CTRL-03-02
title: "Linear identification references"
epic: CTRL-03
status: planned
priority: p1
owner: unassigned
depends_on: [CTRL-03-01]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-03-02 Linear identification references

Epic [CTRL-03](../epics/CTRL-03-identification-and-discovery.md) System identification and physics discovery

## Goal

Establish linear reference models.

## Scope

- Least squares and recursive least squares
- ARX, ARMAX, Box-Jenkins and N4SID

## Not in scope

Nonlinear and neural models.

## Acceptance

- [ ] A synthetic system with known parameters is recovered within a tolerance

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `arx_recovers_parameters`

## Expected artifacts

- `src/controlsystemslab/domain/identification/`

## Depends on

- [CTRL-03-01](CTRL-03-01-trial-data-and-splits.md) Trial data analysis and splits by trial

## Source

Chapter 1 section CTRL-03 step 2. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
