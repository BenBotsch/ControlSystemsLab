---
id: CTRL-02-10
title: "Nonlinear, economic and distributed MPC"
epic: CTRL-02
status: planned
priority: p2
owner: unassigned
depends_on: [CTRL-01-07, CTRL-02-04]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-02-10 Nonlinear, economic and distributed MPC

Epic [CTRL-02](../epics/CTRL-02-algorithms-and-tuning.md) Algorithm families and tuning

## Goal

Extend the MPC reference to nonlinear models, operating cost and several subsystems.

## Scope

- NMPC
- Economic MPC
- Distributed MPC

## Not in scope

The process application ProcessControlAI, which the guide names but does not describe.

## Acceptance

- [ ] Preview, deadline overruns and fallback actions are reported as for the linear MPC

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `nmpc_fallback`
- `distributed_mpc_same_preview`

## Expected artifacts

- `src/controlsystemslab/domain/controllers/`

## Depends on

- [CTRL-01-07](CTRL-01-07-coupled-tank-plants.md) Nonlinear tank plants
- [CTRL-02-04](CTRL-02-04-constrained-mpc.md) Constrained MPC with solver budget and fallback

## Source

Chapter 1 section CTRL-02. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
