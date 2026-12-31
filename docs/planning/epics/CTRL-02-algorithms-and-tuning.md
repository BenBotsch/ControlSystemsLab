---
id: CTRL-02
title: "Algorithm families and tuning"
status: planned
priority: p0
depends_on: [CTRL-01]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-02 Algorithm families and tuning

## Goal

Compare classical, optimising, robust, adaptive, nonlinear and learned controllers on the same plant with the same information and a documented tuning cost.

## Acceptance

- [ ] PI, LQR and MPC run on the same suitable plant
- [ ] The tuning cost of every strategy is documented

## Not in scope

No tuned configuration is transferred to hardware automatically.

## Depends on

- [CTRL-01](CTRL-01-modelling-and-numerics.md)

## Features

| Feature | Title | Depends on |
|---|---|---|
| [CTRL-02-01](../features/CTRL-02-01-pi-antiwindup-reference.md) | Loader, data manifest and reference strategy pi_antiwindup | [CTRL-01-05](../features/CTRL-01-05-deterministic-loop-and-replay.md), [RK-01-06](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-01-06-schema-export-and-compatibility.md) |
| [CTRL-02-02](../features/CTRL-02-02-pid-family-and-classic-structures.md) | PID family and classic control structures | [CTRL-02-01](../features/CTRL-02-01-pi-antiwindup-reference.md) |
| [CTRL-02-03](../features/CTRL-02-03-state-feedback-lqr-lqg.md) | State feedback, LQR and LQG | [CTRL-02-01](../features/CTRL-02-01-pi-antiwindup-reference.md), [CTRL-04-01](../features/CTRL-04-01-complementary-and-kalman-filter.md) |
| [CTRL-02-04](../features/CTRL-02-04-constrained-mpc.md) | Constrained MPC with solver budget and fallback | [CTRL-02-01](../features/CTRL-02-01-pi-antiwindup-reference.md) |
| [CTRL-02-05](../features/CTRL-02-05-paired-comparison-pilot.md) | Paired pilot study of PI and MPC | [CTRL-02-04](../features/CTRL-02-04-constrained-mpc.md), [CTRL-01-06](../features/CTRL-01-06-control-metrics.md), [RK-02-04](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-02-04-paired-statistics.md) |
| [CTRL-02-06](../features/CTRL-02-06-tuning-study.md) | Tuning methods under equal budgets | [CTRL-02-05](../features/CTRL-02-05-paired-comparison-pilot.md) |
| [CTRL-02-07](../features/CTRL-02-07-robust-control.md) | Robust control laboratory | [CTRL-02-04](../features/CTRL-02-04-constrained-mpc.md) |
| [CTRL-02-08](../features/CTRL-02-08-adaptive-control.md) | Adaptive control laboratory | [CTRL-02-04](../features/CTRL-02-04-constrained-mpc.md), [CTRL-03-02](../features/CTRL-03-02-linear-identification.md) |
| [CTRL-02-09](../features/CTRL-02-09-nonlinear-control.md) | Nonlinear control methods | [CTRL-01-07](../features/CTRL-01-07-coupled-tank-plants.md), [CTRL-02-04](../features/CTRL-02-04-constrained-mpc.md) |
| [CTRL-02-10](../features/CTRL-02-10-advanced-mpc.md) | Nonlinear, economic and distributed MPC | [CTRL-01-07](../features/CTRL-01-07-coupled-tank-plants.md), [CTRL-02-04](../features/CTRL-02-04-constrained-mpc.md) |
| [CTRL-02-11](../features/CTRL-02-11-learned-controllers.md) | Learned and fuzzy controllers | [CTRL-02-05](../features/CTRL-02-05-paired-comparison-pilot.md) |
| [CTRL-02-12](../features/CTRL-02-12-generated-controller-configurations.md) | Study of generated controller configurations | [CTRL-02-06](../features/CTRL-02-06-tuning-study.md) |
| [CTRL-02-13](../features/CTRL-02-13-confirmatory-statistics.md) | Confirmatory statistics of controller studies | [CTRL-02-05](../features/CTRL-02-05-paired-comparison-pilot.md), [RK-02-04](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-02-04-paired-statistics.md) |

## Source

Chapter 1, section CTRL-02. See the [guide](../../source/ControlSystemsLab.md).
