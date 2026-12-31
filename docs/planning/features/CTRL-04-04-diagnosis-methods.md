---
id: CTRL-04-04
title: "Diagnosis methods and external diagnosis data"
epic: CTRL-04
status: planned
priority: p2
owner: unassigned
depends_on: [CTRL-04-03]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-04-04 Diagnosis methods and external diagnosis data

Epic [CTRL-04](../epics/CTRL-04-sensor-fusion-and-fault-tolerance.md) Sensor fusion and fault-tolerant control

## Goal

Compare model-based and data-based diagnosis.

## Scope

- Parity space, unknown input observer, PCA, ICA, change points, Bayesian networks and autoencoders
- NASA ADAPT as a separate diagnosis track

## Not in scope

Mixing the ADAPT results with the simulated faults.

## Acceptance

- [ ] Each method is tested on simulated sensor and actuator faults
- [ ] The dataset has a manifest before use

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `diagnosis_on_simulated_faults`

## Expected artifacts

- `research/findings/`
- `data/manifests/`

## Depends on

- [CTRL-04-03](CTRL-04-03-fault-model-and-residuals.md) Fault model, observer residuals and sensor faults

## Source

Chapter 1 section CTRL-04 fault model. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
