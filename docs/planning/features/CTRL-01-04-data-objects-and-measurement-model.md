---
id: CTRL-01-04
title: "Data objects, measurement model and reproducible clock"
epic: CTRL-01
status: ready
priority: p0
owner: unassigned
depends_on: [CTRL-01-02, RK-01-02]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-01-04 Data objects, measurement model and reproducible clock

Epic [CTRL-01](../epics/CTRL-01-modelling-and-numerics.md) Modelling and numerical core

## Goal

Describe plants, measurements, controller states, disturbances, traces and safety results with checked fields.

## Scope

- PlantSpec with state names, units, start value, integrator and parameter limits
- Measurement with tick, observed_at, available_at, covariance, frame_id and quality
- ControllerState with integrator, last valid value, mode, solver revision and warm start
- DisturbanceSpec with seed, start, end, channel, unit, type and intensity
- StepTrace with reference, estimate, requested and applied action, duration and error reason
- SafetyReport with invariant, smallest margin, first violation, fallback and restart
- Measurement model with noise and delay, clock port with `now` and `available_at`

## Not in scope

State estimation.

## Acceptance

- [ ] The example in `examples/data-objects.json` loads and validates
- [ ] A dimensionally wrong input is rejected
- [ ] A measurement cannot be read before its available_at

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `example_objects_validate`
- `wrong_dimension_rejected`
- `late_measurement_is_hidden`

## Expected artifacts

- `src/controlsystemslab/domain/`
- `src/controlsystemslab/ports/clock.py`

## Depends on

- [CTRL-01-02](CTRL-01-02-discretisation-and-integrators.md) Exact step, Euler and RK4 for linear plants
- [RK-01-02](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-01-02-identity-and-digest.md) Identifiers, time values and canonical digests (ResearchKit)

## Source

Chapter 1 data objects, chapter 3 common development contracts. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Both dependencies are done, so the status is `ready`. The implementation starts after the decision on [ADR-006](../../adr/ADR-006-researchkit-dependency.md), which proposes how ResearchKit is included.
