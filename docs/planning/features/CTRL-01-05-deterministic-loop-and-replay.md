---
id: CTRL-01-05
title: "Deterministic simulation loop and replay"
epic: CTRL-01
status: planned
priority: p0
owner: unassigned
depends_on: [CTRL-01-04]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-01-05 Deterministic simulation loop and replay

Epic [CTRL-01](../epics/CTRL-01-modelling-and-numerics.md) Modelling and numerical core

## Goal

Run plant, measurement, observer, controller and limiter in a fixed order and replay the run exactly.

## Scope

- Loop of plant, measurement model with delay, observer, controller and limit with fallback
- The reference state is visible to the scorer only
- Seeds for noise and disturbances
- Recording of a StepTrace per step

## Not in scope

Persistence in a database.

## Acceptance

- [ ] Two replays with the same seed produce identical traces
- [ ] No controller can access the reference state

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `replay_is_identical`
- `reference_state_is_isolated`

## Expected artifacts

- `src/controlsystemslab/domain/simulation/`
- `src/controlsystemslab/application/run_study.py`

## Depends on

- [CTRL-01-04](CTRL-01-04-data-objects-and-measurement-model.md) Data objects, measurement model and reproducible clock

## Source

Chapter 1 leading question and section CTRL-01. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
