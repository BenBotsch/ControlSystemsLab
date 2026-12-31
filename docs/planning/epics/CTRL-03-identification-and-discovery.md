---
id: CTRL-03
title: "System identification and physics discovery"
status: planned
priority: p1
depends_on: [CTRL-01]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-03 System identification and physics discovery

## Goal

Estimate models from input and output data and judge them on unseen trials, both open loop and closed loop.

## Acceptance

- [ ] Identified models are evaluated on unseen trial series
- [ ] The free rollout is reported separately from the one-step error

## Not in scope

A recorded trace is never used to judge an alternative controller causally. That needs a validated simulation.

## Depends on

- [CTRL-01](CTRL-01-modelling-and-numerics.md)

## Features

| Feature | Title | Depends on |
|---|---|---|
| [CTRL-03-01](../features/CTRL-03-01-trial-data-and-splits.md) | Trial data analysis and splits by trial | [CTRL-01-05](../features/CTRL-01-05-deterministic-loop-and-replay.md) |
| [CTRL-03-02](../features/CTRL-03-02-linear-identification.md) | Linear identification references | [CTRL-03-01](../features/CTRL-03-01-trial-data-and-splits.md) |
| [CTRL-03-03](../features/CTRL-03-03-model-evaluation.md) | Rollout, extrapolation and closed-loop evaluation | [CTRL-03-02](../features/CTRL-03-02-linear-identification.md) |
| [CTRL-03-04](../features/CTRL-03-04-nonlinear-identification.md) | Nonlinear identification | [CTRL-03-03](../features/CTRL-03-03-model-evaluation.md) |
| [CTRL-03-05](../features/CTRL-03-05-interpretable-and-neural-models.md) | Sparse, symbolic and neural models | [CTRL-03-03](../features/CTRL-03-03-model-evaluation.md) |
| [CTRL-03-06](../features/CTRL-03-06-external-identification-benchmarks.md) | External identification benchmarks | [CTRL-03-03](../features/CTRL-03-03-model-evaluation.md) |

## Source

Chapter 1, sections CTRL-01 and CTRL-03. See the [guide](../../source/ControlSystemsLab.md).
