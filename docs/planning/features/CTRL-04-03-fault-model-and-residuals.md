---
id: CTRL-04-03
title: "Fault model, observer residuals and sensor faults"
epic: CTRL-04
status: planned
priority: p1
owner: unassigned
depends_on: [CTRL-04-01]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-04-03 Fault model, observer residuals and sensor faults

Epic [CTRL-04](../epics/CTRL-04-sensor-fusion-and-fault-tolerance.md) Sensor fusion and fault-tolerant control

## Goal

Simulate sensor and actuator faults and detect them.

## Scope

- Fault model with the matrices E and F
- Luenberger observer and residuals
- Sensor loss, drift and delay, alone and combined, and actuator faults

## Not in scope

Advanced diagnosis methods.

## Acceptance

- [ ] Every fault case is tested alone and combined
- [ ] Faults that cannot be told apart are reported as a set of possible causes

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `sensor_loss`
- `drift_and_delay_combined`
- `ambiguous_fault_returns_set`

## Expected artifacts

- `src/controlsystemslab/domain/observers/`
- `data/fixtures/`

## Depends on

- [CTRL-04-01](CTRL-04-01-complementary-and-kalman-filter.md) Complementary filter and linear Kalman filter

## Source

Chapter 1 section CTRL-04 fault model. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
