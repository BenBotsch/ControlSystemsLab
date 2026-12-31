---
id: CTRL-04-02
title: "Nonlinear and advanced estimators"
epic: CTRL-04
status: planned
priority: p2
owner: unassigned
depends_on: [CTRL-01-07, CTRL-04-01]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-04-02 Nonlinear and advanced estimators

Epic [CTRL-04](../epics/CTRL-04-sensor-fusion-and-fault-tolerance.md) Sensor fusion and fault-tolerant control

## Goal

Compare estimators on nonlinear plants and with unknown correlation.

## Scope

- EKF, UKF, particle filter and information filter
- Factor graphs with GTSAM and covariance intersection
- Neural filters

## Not in scope

Camera and LiDAR pipelines.

## Acceptance

- [ ] Each estimator is compared under the same measurement sequence

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `same_sequence_for_all_estimators`

## Expected artifacts

- `src/controlsystemslab/domain/observers/`

## Depends on

- [CTRL-01-07](CTRL-01-07-coupled-tank-plants.md) Nonlinear tank plants
- [CTRL-04-01](CTRL-04-01-complementary-and-kalman-filter.md) Complementary filter and linear Kalman filter

## Source

Chapter 1 section CTRL-04. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
