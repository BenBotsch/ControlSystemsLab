---
id: CTRL-02-08
title: "Adaptive control laboratory"
epic: CTRL-02
status: planned
priority: p2
owner: unassigned
depends_on: [CTRL-02-04, CTRL-03-02]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-02-08 Adaptive control laboratory

Epic [CTRL-02](../epics/CTRL-02-algorithms-and-tuning.md) Algorithm families and tuning

## Goal

Find out what adaptation gains when parameters change over time.

## Scope

- Gain scheduling
- MRAC and self-tuning
- Adaptive MPC

## Not in scope

Adaptation on real actuators.

## Acceptance

- [ ] Each method runs with and without tracking of the changing parameters

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `with_and_without_adaptation`

## Expected artifacts

- `src/controlsystemslab/domain/controllers/`

## Depends on

- [CTRL-02-04](CTRL-02-04-constrained-mpc.md) Constrained MPC with solver budget and fallback
- [CTRL-03-02](CTRL-03-02-linear-identification.md) Linear identification references

## Source

Chapter 1 section CTRL-02, AdaptiveControlLab. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
