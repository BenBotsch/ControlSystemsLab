---
id: CTRL-05-04
title: "Timing tests and numeric formats"
epic: CTRL-05
status: planned
priority: p1
owner: unassigned
depends_on: [CTRL-05-03]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-05-04 Timing tests and numeric formats

Epic [CTRL-05](../epics/CTRL-05-safety-and-embedded.md) Safety monitor and embedded controllers

## Goal

Measure the real-time behaviour of the core.

## Scope

- p99, maximum and deadline miss rate
- Separate experiments for float32, float64 and optionally fixed point
- Model test, software test and emulated processor
- Timing test of controller, monitor and fallback on the C++ core

## Not in scope

Claims about the worst-case execution time.

## Acceptance

- [ ] The report names the machine class and calls the maximum an observed value
- [ ] Numeric formats are compared with stated tolerances
- [ ] The tests run on an emulated processor before any laboratory hardware

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `timing_report_has_hardware`
- `monitor_timing_reported`

## Expected artifacts

- `tests/integration/`
- `reports/`

## Depends on

- [CTRL-05-03](CTRL-05-03-cpp-core-and-bindings.md) C++20 controller core with Python bindings

## Source

Chapter 1 section CTRL-05. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Completed after a second comparison with the guide.
