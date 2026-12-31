---
id: CTRL-01-01
title: "Package scaffold and CPU reference loop"
epic: CTRL-01
status: done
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

- [x] A fresh checkout reproduces the tests without network access after installation
- [x] Non-finite parameters, a non-positive sample time or time constant and fewer than one step are rejected
- [x] With both gains at zero the IAE equals 20
- [x] The first step with default gains reaches 1.2 times (1 - exp(-0.05))
- [x] With default gains the final value deviates from the set point by less than 0.01 and the IAE is smaller than without control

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
- 2026-12-31: Implemented the package with the PI controller, the PT1 plant and the reference loop in `src/controlsystemslab/domain/`, the tests in `tests/unit/`, `pyproject.toml`, `uv.lock` and a CI job for Ubuntu and Windows. The status is `review` because the new CI job has not run on GitHub yet. One line in `tests/test_validate_planning.py` was reformatted for the new formatter.

### Executed checks

The checks ran on Windows 11 with Python 3.12 and uv 0.11.28.

| Command | Result |
|---|---|
| `uv run --locked pytest -q` before the implementation | Failed with `ModuleNotFoundError`, as expected |
| `uv run --locked pytest -q` | 28 passed, 6 subtests passed |
| `uv sync --locked`, then `uv run --offline --locked pytest -q` in a fresh copy of all versioned files | 28 passed, 6 subtests passed |
| `uv build --wheel`, then installation into an empty environment | The reference loop ran from `site-packages` with `py.typed` |
| `uv run --locked ruff check .` and `ruff format --check .` | No findings |
| `uv run --locked mypy` | No issues in 8 source files |
| `python scripts/validate_planning.py` | 0 problems |
| `python -m unittest discover -s tests` | 10 tests passed |

### Measured values

The default run uses `kp=1.5`, `ki=0.8`, `dt=0.1`, `tau=2.0` and 200 steps. The final output is 1.0000033, the IAE is 1.6164 and the effort is 20.918. The actuator is limited in 4 steps and never exceeds 1.2. Without control the IAE is 20. These values describe one constructed case without noise and are no comparison of controllers.

### Definition of done

The package takes no ResearchKit dependency (open point 2). Baseline and candidate, a published study, data rights, migration and rollback and a model card are not concerned because this feature has no candidate, no result of a study, no data, no earlier version and no model. Cancellation, memory limit and version errors are not concerned because the loop has a fixed number of steps and reads no files. The installed wheel was checked by hand on Windows only and joins CI with CTRL-07-01. Architecture diagram, short demo and CITATION.cff did not change.

### Limits

The loop accepts negative gains because the acceptance criteria only require finite values. The set point and the actuator limits are constants. The test against `examples/pi_loop.py` compares exact floating point values and therefore also detects a changed order of operations.

### CI run

- 2026-12-31: The [CI run 53023720585](https://github.com/BenBotsch/ControlSystemsLab/actions/runs/53023720585) on commit `b8271aa` succeeded. 28 tests passed on `ubuntu-24.04` with Python 3.12.3 and on `windows-2025` with Python 3.12.10, and the job `checks` passed. The run was started by hand because the push did not start one. The CI tests the package from the source tree and does not install the built wheel. That part of the definition of done moves to CTRL-07-01. The status is `done`.
