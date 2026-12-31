---
id: CTRL-04-05
title: "Fault state machine and fault-tolerant control"
epic: CTRL-04
status: planned
priority: p1
owner: unassigned
depends_on: [CTRL-04-03, CTRL-05-01]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-04-05 Fault state machine and fault-tolerant control

Epic [CTRL-04](../epics/CTRL-04-sensor-fusion-and-fault-tolerance.md) Sensor fusion and fault-tolerant control

## Goal

React to a detected fault with defined state changes.

## Scope

- States Nominal, Suspicious, Degraded, RecoveryTest and SafeStop
- Comparison of passively robust and actively reconfigured control
- Fallback controller and safe state bound to the concrete plant

## Not in scope

A universal safe command.

## Acceptance

- [ ] Every transition of the state diagram has a test
- [ ] An invalid transition is rejected

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `state_transitions`
- `invalid_transition_rejected`

## Expected artifacts

- `src/controlsystemslab/domain/monitor/`

## Depends on

- [CTRL-04-03](CTRL-04-03-fault-model-and-residuals.md) Fault model, observer residuals and sensor faults
- [CTRL-05-01](CTRL-05-01-simplex-safety-monitor.md) Simplex monitor and fallback controller

## Source

Chapter 1 section CTRL-04, FaultTolerantControl. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
