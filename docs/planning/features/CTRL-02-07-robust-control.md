---
id: CTRL-02-07
title: "Robust control laboratory"
epic: CTRL-02
status: planned
priority: p2
owner: unassigned
depends_on: [CTRL-02-04]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-02-07 Robust control laboratory

Epic [CTRL-02](../epics/CTRL-02-algorithms-and-tuning.md) Algorithm families and tuning

## Goal

Compare robust methods under defined uncertainty sets.

## Scope

- H2 and H-infinity
- Tube MPC and robust MPC
- Disturbance observer and ADRC

## Not in scope

Guarantees outside the stated uncertainty set.

## Acceptance

- [ ] The uncertainty sets are defined before the run
- [ ] Worst case and conservative cost are reported

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `worst_case_inside_uncertainty_set`

## Expected artifacts

- `src/controlsystemslab/domain/controllers/`

## Depends on

- [CTRL-02-04](CTRL-02-04-constrained-mpc.md) Constrained MPC with solver budget and fallback

## Source

Chapter 1 section CTRL-02, RobustControlLab. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
