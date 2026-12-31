---
id: CTRL-04-01
title: "Complementary filter and linear Kalman filter"
epic: CTRL-04
status: planned
priority: p1
owner: unassigned
depends_on: [CTRL-01-05]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-04-01 Complementary filter and linear Kalman filter

Epic [CTRL-04](../epics/CTRL-04-sensor-fusion-and-fault-tolerance.md) Sensor fusion and fault-tolerant control

## Goal

Estimate states from noisy and late measurements.

## Scope

- Measurements carry timestamp, unit, reference frame and covariance
- Complementary filter and linear Kalman filter with direct feedthrough
- Innovations are assigned to the time of their data

## Not in scope

Nonlinear estimators.

## Acceptance

- [ ] The linear system is solved and no explicit inverse is formed
- [ ] The covariance stays symmetric and positive semidefinite
- [ ] NEES is computed only when a reference state exists
- [ ] NIS is recorded

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `covariance_stays_psd`
- `nees_needs_reference`
- `delayed_measurement_assigned_correctly`

## Expected artifacts

- `src/controlsystemslab/domain/observers/`

## Depends on

- [CTRL-01-05](CTRL-01-05-deterministic-loop-and-replay.md) Deterministic simulation loop and replay

## Source

Chapter 1 section CTRL-04. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
