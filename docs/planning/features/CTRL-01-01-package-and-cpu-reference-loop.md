---
id: CTRL-01-01
title: "Package scaffold and CPU reference loop"
epic: CTRL-01
status: ready
priority: p0
owner: unassigned
depends_on: []
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-01-01 Package scaffold and CPU reference loop

Epic [CTRL-01](../epics/CTRL-01-modelling-and-numerics.md) Modelling and numerical core

## Goal

Turn the CPU example of the guide into a tested package. This is the first of the four planned pull requests.

## Scope

- `pyproject.toml` and `uv.lock` for Python 3.12 with the package `controlsystemslab`
- PI loop on a PT1 plant with actuator limits and anti-windup, taken from `examples/pi_loop.py`
- Constructed boundary cases as pytest tests

## Not in scope

Further plants, solvers and interfaces.

## Acceptance

- [ ] A fresh checkout reproduces the tests without network access after installation
- [ ] Non-finite parameters, a non-positive sample time or time constant and fewer than one step are rejected
- [ ] With both gains at zero the IAE equals 20
- [ ] The first step with default gains reaches 1.2 times (1 - exp(-0.05))
- [ ] With default gains the final value deviates from the set point by less than 0.01 and the IAE is smaller than without control

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `rejects_invalid_config`
- `open_loop_iae`
- `first_step_is_saturated`
- `pi_beats_open_loop`

## Expected artifacts

- `pyproject.toml`, `uv.lock`
- `src/controlsystemslab/domain/`
- `tests/unit/`

## Depends on

None.

## Source

Chapter 1 CPU reference, chapter 7 pull request 1. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
