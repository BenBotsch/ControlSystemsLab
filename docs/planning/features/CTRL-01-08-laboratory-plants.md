---
id: CTRL-01-08
title: "Motor, thermal and unstable plants"
epic: CTRL-01
status: planned
priority: p2
owner: unassigned
depends_on: [CTRL-01-07]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-01-08 Motor, thermal and unstable plants

Epic [CTRL-01](../epics/CTRL-01-modelling-and-numerics.md) Modelling and numerical core

## Goal

Add the plants of the stages C and D.

## Scope

- DC motor or TCLab, first emulated, with sensor signal, power limit and sampling
- Inverted pendulum, double pendulum and simulated magnetic levitation for local stabilisation and model uncertainty

## Not in scope

Physical hardware.

## Acceptance

- [ ] Each plant states its region of validity
- [ ] Power limits and sampling are tested

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `motor_power_limit`
- `pendulum_local_stabilisation`

## Expected artifacts

- `src/controlsystemslab/domain/plants/`

## Depends on

- [CTRL-01-07](CTRL-01-07-coupled-tank-plants.md) Nonlinear tank plants

## Source

Chapter 1 section CTRL-01, plant table stages C and D. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
