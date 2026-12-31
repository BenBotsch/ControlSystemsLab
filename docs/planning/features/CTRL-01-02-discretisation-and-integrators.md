---
id: CTRL-01-02
title: "Exact step, Euler and RK4 for linear plants"
epic: CTRL-01
status: planned
priority: p0
owner: unassigned
depends_on: [CTRL-01-01]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-01-02 Exact step, Euler and RK4 for linear plants

Epic [CTRL-01](../epics/CTRL-01-modelling-and-numerics.md) Modelling and numerical core

## Goal

Simulate continuous linear systems with a known accuracy.

## Scope

- State space model with process and measurement noise
- Exact zero-order-hold discretisation that does not require an invertible A
- Euler and RK4 on the same time grid
- Controller sample time and integrator step are configured separately
- A plant implements a continuous derivative or a discrete step

## Not in scope

Nonlinear plants.

## Acceptance

- [ ] The exact PT1 step equals a x + (1 - a) K u with a = exp(-Ts/T)
- [ ] A singular A matrix such as a pure integrator is discretised correctly
- [ ] Halving the step size reports convergence and compute time
- [ ] Plants of both kinds run in the same simulation loop

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `pt1_exact_step`
- `integrator_plant_discretises`
- `step_halving_converges`
- `derivative_and_step_plants_run`

## Expected artifacts

- `src/controlsystemslab/domain/plants/`
- `src/controlsystemslab/domain/simulation/`

## Depends on

- [CTRL-01-01](CTRL-01-01-package-and-cpu-reference-loop.md) Package scaffold and CPU reference loop

## Source

Chapter 1 section CTRL-01. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Completed after a second comparison with the guide.
