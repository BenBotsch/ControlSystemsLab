---
id: CTRL-04
title: "Sensor fusion and fault-tolerant control"
status: planned
priority: p1
depends_on: [CTRL-01]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-04 Sensor fusion and fault-tolerant control

## Goal

Estimate states from noisy and delayed measurements, detect faults and compare passive and reconfigured control.

## Acceptance

- [ ] Sensor loss, drift and delay are tested alone and combined
- [ ] No cause is claimed that the residuals cannot distinguish

## Not in scope

A universal zero command is not treated as a safe state. The safe state belongs to the concrete laboratory plant.

## Depends on

- [CTRL-01](CTRL-01-modelling-and-numerics.md)

## Features

| Feature | Title | Depends on |
|---|---|---|
| [CTRL-04-01](../features/CTRL-04-01-complementary-and-kalman-filter.md) | Complementary filter and linear Kalman filter | [CTRL-01-05](../features/CTRL-01-05-deterministic-loop-and-replay.md) |
| [CTRL-04-02](../features/CTRL-04-02-advanced-estimators.md) | Nonlinear and advanced estimators | [CTRL-01-07](../features/CTRL-01-07-coupled-tank-plants.md), [CTRL-04-01](../features/CTRL-04-01-complementary-and-kalman-filter.md) |
| [CTRL-04-03](../features/CTRL-04-03-fault-model-and-residuals.md) | Fault model, observer residuals and sensor faults | [CTRL-04-01](../features/CTRL-04-01-complementary-and-kalman-filter.md) |
| [CTRL-04-04](../features/CTRL-04-04-diagnosis-methods.md) | Diagnosis methods and external diagnosis data | [CTRL-04-03](../features/CTRL-04-03-fault-model-and-residuals.md) |
| [CTRL-04-05](../features/CTRL-04-05-fault-tolerant-control.md) | Fault state machine and fault-tolerant control | [CTRL-04-03](../features/CTRL-04-03-fault-model-and-residuals.md), [CTRL-05-01](../features/CTRL-05-01-simplex-safety-monitor.md) |
| [CTRL-04-06](../features/CTRL-04-06-multi-sensor-robotics.md) | Multi-sensor fusion for civil laboratory robotics | [CTRL-04-02](../features/CTRL-04-02-advanced-estimators.md) |
| [CTRL-04-07](../features/CTRL-04-07-calibration-and-uncertainty.md) | Calibration and uncertainty of probabilistic outputs | [CTRL-02-05](../features/CTRL-02-05-paired-comparison-pilot.md), [CTRL-04-04](../features/CTRL-04-04-diagnosis-methods.md) |

## Source

Chapter 1, section CTRL-04. See the [guide](../../source/ControlSystemsLab.md).
