---
id: CTRL-01-03
title: "Reference plants PT2, dead time and spring-mass-damper"
epic: CTRL-01
status: planned
priority: p1
owner: unassigned
depends_on: [CTRL-01-02]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-01-03 Reference plants PT2, dead time and spring-mass-damper

Epic [CTRL-01](../epics/CTRL-01-modelling-and-numerics.md) Modelling and numerical core

## Goal

Cover the plants of stage A so that overshoot and phase lag can be checked against analytic results.

## Scope

- PT2
- Dead time
- Spring-mass-damper

## Not in scope

Plants of the stages B to E.

## Acceptance

- [ ] Each plant is compared with its analytic solution
- [ ] Overshoot and phase lag are reported

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `pt2_overshoot`
- `dead_time_shifts_response`
- `mass_spring_damper_analytic`

## Expected artifacts

- `src/controlsystemslab/domain/plants/`

## Depends on

- [CTRL-01-02](CTRL-01-02-discretisation-and-integrators.md) Exact step, Euler and RK4 for linear plants

## Source

Chapter 1 section CTRL-01, plant table stage A. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
