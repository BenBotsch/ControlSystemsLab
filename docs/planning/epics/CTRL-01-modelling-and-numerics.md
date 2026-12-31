---
id: CTRL-01
title: "Modelling and numerical core"
status: planned
priority: p0
depends_on: []
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-01 Modelling and numerical core

## Goal

Provide plants, discretisation, measurement model and replay so that every control decision can be recalculated from the values that were available at that time.

## Acceptance

- [ ] The PT1 plant matches its analytic solution within a stated tolerance
- [ ] Replays are identical
- [ ] An input with wrong dimensions is rejected

## Not in scope

Controllers beyond the reference loop belong to CTRL-02. Ideal reference states are never used as measurements without saying so.

## Depends on

None.

## Features

| Feature | Title | Depends on |
|---|---|---|
| [CTRL-01-01](../features/CTRL-01-01-package-and-cpu-reference-loop.md) | Package scaffold and CPU reference loop | none |
| [CTRL-01-02](../features/CTRL-01-02-discretisation-and-integrators.md) | Exact step, Euler and RK4 for linear plants | [CTRL-01-01](../features/CTRL-01-01-package-and-cpu-reference-loop.md) |
| [CTRL-01-03](../features/CTRL-01-03-linear-reference-plants.md) | Reference plants PT2, dead time and spring-mass-damper | [CTRL-01-02](../features/CTRL-01-02-discretisation-and-integrators.md) |
| [CTRL-01-04](../features/CTRL-01-04-data-objects-and-measurement-model.md) | Data objects, measurement model and reproducible clock | [CTRL-01-02](../features/CTRL-01-02-discretisation-and-integrators.md), [RK-01-02](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-01-02-identity-and-digest.md) |
| [CTRL-01-05](../features/CTRL-01-05-deterministic-loop-and-replay.md) | Deterministic simulation loop and replay | [CTRL-01-04](../features/CTRL-01-04-data-objects-and-measurement-model.md) |
| [CTRL-01-06](../features/CTRL-01-06-control-metrics.md) | Control quality metrics and limit violations | [CTRL-01-05](../features/CTRL-01-05-deterministic-loop-and-replay.md) |
| [CTRL-01-07](../features/CTRL-01-07-coupled-tank-plants.md) | Nonlinear tank plants | [CTRL-01-05](../features/CTRL-01-05-deterministic-loop-and-replay.md) |
| [CTRL-01-08](../features/CTRL-01-08-laboratory-plants.md) | Motor, thermal and unstable plants | [CTRL-01-07](../features/CTRL-01-07-coupled-tank-plants.md) |
| [CTRL-01-09](../features/CTRL-01-09-battery-and-building-plants.md) | Battery, chemical process and building plants | [CTRL-01-06](../features/CTRL-01-06-control-metrics.md), [CTRL-01-07](../features/CTRL-01-07-coupled-tank-plants.md) |

## Source

Chapter 1, sections CTRL-01, CPU reference and metrics, data objects. See the [guide](../../source/ControlSystemsLab.md).
