---
id: CTRL-02-09
title: "Nonlinear control methods"
epic: CTRL-02
status: planned
priority: p2
owner: unassigned
depends_on: [CTRL-01-07, CTRL-02-04]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-02-09 Nonlinear control methods

Epic [CTRL-02](../epics/CTRL-02-algorithms-and-tuning.md) Algorithm families and tuning

## Goal

Compare nonlinear methods on the nonlinear plants.

## Scope

- Feedback linearisation
- Backstepping
- Sliding mode
- Differential dynamic programming

## Not in scope

Claims outside the stated region of validity.

## Acceptance

- [ ] Region of validity, chattering and control effort are reported

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `sliding_mode_chattering_is_measured`

## Expected artifacts

- `src/controlsystemslab/domain/controllers/`

## Depends on

- [CTRL-01-07](CTRL-01-07-coupled-tank-plants.md) Nonlinear tank plants
- [CTRL-02-04](CTRL-02-04-constrained-mpc.md) Constrained MPC with solver budget and fallback

## Source

Chapter 1 section CTRL-02. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
