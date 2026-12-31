---
id: CTRL-05
title: "Safety monitor and embedded controllers"
status: planned
priority: p1
depends_on: [CTRL-02]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-05 Safety monitor and embedded controllers

## Goal

Guard an experimental controller with an independent monitor and a conservative fallback, and port the core to C++20 with measured timing.

## Acceptance

- [ ] The safety monitor, the fallback action and a timing test run against the C++ core

## Not in scope

A finite test without failures is not a proof for all reachable states. The observed maximum run time is not a proven worst-case execution time.

## Depends on

- [CTRL-02](CTRL-02-algorithms-and-tuning.md)

## Features

| Feature | Title | Depends on |
|---|---|---|
| [CTRL-05-01](../features/CTRL-05-01-simplex-safety-monitor.md) | Simplex monitor and fallback controller | [CTRL-02-01](../features/CTRL-02-01-pi-antiwindup-reference.md) |
| [CTRL-05-02](../features/CTRL-05-02-temporal-requirements.md) | Temporal requirements with RTAMT | [CTRL-05-01](../features/CTRL-05-01-simplex-safety-monitor.md) |
| [CTRL-05-03](../features/CTRL-05-03-cpp-core-and-bindings.md) | C++20 controller core with Python bindings | [CTRL-02-01](../features/CTRL-02-01-pi-antiwindup-reference.md) |
| [CTRL-05-04](../features/CTRL-05-04-timing-and-numeric-formats.md) | Timing tests and numeric formats | [CTRL-05-03](../features/CTRL-05-03-cpp-core-and-bindings.md) |
| [CTRL-05-05](../features/CTRL-05-05-formal-analysis.md) | Lyapunov, barrier and reachability analysis | [CTRL-05-02](../features/CTRL-05-02-temporal-requirements.md) |
| [CTRL-05-06](../features/CTRL-05-06-laboratory-hardware.md) | Optional laboratory hardware with independent shutdown | [CTRL-05-04](../features/CTRL-05-04-timing-and-numeric-formats.md) |

## Source

Chapter 1, section CTRL-05. See the [guide](../../source/ControlSystemsLab.md).
