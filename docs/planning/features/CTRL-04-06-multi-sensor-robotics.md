---
id: CTRL-04-06
title: "Multi-sensor fusion for civil laboratory robotics"
epic: CTRL-04
status: idea
priority: p3
owner: unassigned
depends_on: [CTRL-04-02]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-04-06 Multi-sensor fusion for civil laboratory robotics

Epic [CTRL-04](../epics/CTRL-04-sensor-fusion-and-fault-tolerance.md) Sensor fusion and fault-tolerant control

## Goal

Fuse camera, IMU, wheel encoder, LiDAR, GNSS and ultrasound data.

## Scope

- KITTI, EuRoC and TUM RGB-D as optional datasets

## Not in scope

Any use outside civil laboratory robotics.

## Acceptance

- [ ] Sensors are fused only with documented temporal and spatial calibration
- [ ] Licences are recorded before use

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `uncalibrated_sensor_is_rejected`

## Expected artifacts

- `data/manifests/`

## Depends on

- [CTRL-04-02](CTRL-04-02-advanced-estimators.md) Nonlinear and advanced estimators

## Source

Chapter 1 section CTRL-04. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
