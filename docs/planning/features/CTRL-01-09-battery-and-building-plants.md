---
id: CTRL-01-09
title: "Battery, chemical process and building plants"
epic: CTRL-01
status: planned
priority: p2
owner: unassigned
depends_on: [CTRL-01-06, CTRL-01-07]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-01-09 Battery, chemical process and building plants

Epic [CTRL-01](../epics/CTRL-01-modelling-and-numerics.md) Modelling and numerical core

## Goal

Add the plants of stage E and judge controllers by intervention rate and operating cost.

## Scope

- Battery of DigitalTwinRL as a consumer of the generic algorithms
- Adapters for PC-Gym and CityLearn that translate their formats at the boundary
- Intervention rate, operating cost and multivariable control

## Not in scope

Energy case, tariff, training of reinforcement learning and cost model of the battery. They stay in DigitalTwinRL. The integration check itself is CTRL-06-04.

## Acceptance

- [ ] Each external environment is recorded with revision and licence before it is used
- [ ] Intervention rate and operating cost are reported next to the control quality
- [ ] The domain imports neither PC-Gym nor CityLearn

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `plant_adapter_contract`
- `intervention_rate_reported`

## Expected artifacts

- `src/controlsystemslab/adapters/`, `data/manifests/`

## Depends on

- [CTRL-01-06](CTRL-01-06-control-metrics.md) Control quality metrics and limit violations
- [CTRL-01-07](CTRL-01-07-coupled-tank-plants.md) Nonlinear tank plants

## Source

Chapter 1 section CTRL-01, plant table stage E. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Added after a comparison of the guide with the backlog. No implementation and no measurement yet.
