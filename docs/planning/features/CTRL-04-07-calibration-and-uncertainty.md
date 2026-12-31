---
id: CTRL-04-07
title: "Calibration and uncertainty of probabilistic outputs"
epic: CTRL-04
status: planned
priority: p2
owner: unassigned
depends_on: [CTRL-02-05, CTRL-04-04]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-04-07 Calibration and uncertainty of probabilistic outputs

Epic [CTRL-04](../epics/CTRL-04-sensor-fusion-and-fault-tolerance.md) Sensor fusion and fault-tolerant control

## Goal

Call a confidence a probability only when it has been calibrated and checked.

## Scope

- Brier score, reliability diagram and expected calibration error with bins fixed in advance
- Temperature scaling, Platt scaling and isotonic regression fitted on separate validation data
- Ensembles, MC dropout and conformal prediction sets as optional strategies

## Not in scope

Calibration claims for outputs without a defined event and reference population.

## Acceptance

- [ ] The calibrator never sees the test data
- [ ] Coverage of conformal sets is measured again after a distribution shift
- [ ] Event, reference population and calibration are stated for every probability

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `calibrator_fitted_on_validation_only`
- `coverage_after_shift`

## Expected artifacts

- `src/controlsystemslab/domain/`, `research/findings/`

## Depends on

- [CTRL-02-05](CTRL-02-05-paired-comparison-pilot.md) Paired pilot study of PI and MPC
- [CTRL-04-04](CTRL-04-04-diagnosis-methods.md) Diagnosis methods and external diagnosis data

## Source

Chapter 5 statistics and chapter 4 conventions. ResearchKit plans no calibration methods as of 31 December 2026. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Added after a comparison of the guide with the backlog. No implementation and no measurement yet.
