---
id: CTRL-01-07
title: "Nonlinear tank plants"
epic: CTRL-01
status: planned
priority: p1
owner: unassigned
depends_on: [CTRL-01-05]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-01-07 Nonlinear tank plants

Epic [CTRL-01](../epics/CTRL-01-modelling-and-numerics.md) Modelling and numerical core

## Goal

Add the coupled nonlinear plants of stage B.

## Scope

- Two-tank process
- Cascaded Tanks and a four-tank simulation with overflow and MIMO behaviour

## Not in scope

Judging an alternative controller on a fixed recorded trace of the real Cascaded Tanks data.

## Acceptance

- [ ] Overflow and coupling are covered by tests
- [ ] Model deviations against recorded data are reported separately
- [ ] The licence of the external data is recorded before it is used

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `tank_overflow`
- `four_tank_coupling`

## Expected artifacts

- `src/controlsystemslab/domain/plants/`
- `data/manifests/`

## Depends on

- [CTRL-01-05](CTRL-01-05-deterministic-loop-and-replay.md) Deterministic simulation loop and replay

## Source

Chapter 1 section CTRL-01, plant table stage B. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
