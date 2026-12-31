---
id: CTRL-02-02
title: "PID family and classic control structures"
epic: CTRL-02
status: planned
priority: p1
owner: unassigned
depends_on: [CTRL-02-01]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-02-02 PID family and classic control structures

Epic [CTRL-02](../epics/CTRL-02-algorithms-and-tuning.md) Algorithm families and tuning

## Goal

Cover P, PI, PD, PID, on-off, cascade, feedforward and Smith predictor.

## Scope

- Filtered derivative on the measurement
- Hysteresis, cascade with separate time scales, feedforward of known disturbances, Smith predictor
- Bumpless mode change and explicit rules for reset, hold and return

## Not in scope

Optimisation-based control.

## Acceptance

- [ ] Direct and reverse action are supported, and a test checks that the sign of the actuator value fits the plant
- [ ] Set point step, load step and saturation are tested
- [ ] Hysteresis lowers the switching frequency
- [ ] The Smith predictor is also tested with a wrong dead time
- [ ] A mode change causes no avoidable jump
- [ ] Reset, hold and return behave by their stated rules

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `derivative_on_measurement`
- `bumpless_transfer`
- `smith_with_dead_time_error`
- `reset_hold_return`

## Expected artifacts

- `src/controlsystemslab/domain/controllers/`

## Depends on

- [CTRL-02-01](CTRL-02-01-pi-antiwindup-reference.md) Loader, data manifest and reference strategy pi_antiwindup

## Source

Chapter 1 section CTRL-02. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Completed after a second comparison with the guide.
- 2026-12-31: The maintainer decided open point 10. "Drehsinn" means the direction of action of the controller.
