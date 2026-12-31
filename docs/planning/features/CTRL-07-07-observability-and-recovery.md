---
id: CTRL-07-07
title: "Tracing, metrics and recovery exercise"
epic: CTRL-07
status: planned
priority: p2
owner: unassigned
depends_on: [CTRL-07-02]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-07-07 Tracing, metrics and recovery exercise

Epic [CTRL-07](../epics/CTRL-07-platform-and-delivery.md) Interfaces, delivery and operations

## Goal

Find the cause of a failed run and restore results.

## Scope

- Spans resolve, load, preprocess, infer, score and publish
- Prometheus metrics without case IDs as labels
- Retries with bounded backoff and jitter for transient network errors only
- Monthly restore of a mini study from data manifest and artifact archive

## Not in scope

Silent replacement of an unavailable model in a running benchmark.

## Acceptance

- [ ] Data, model, policy and infrastructure errors are distinguishable
- [ ] No case text appears in span names
- [ ] The restore exercise reproduces the mini study

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `no_case_text_in_spans`
- `restore_mini_study`

## Expected artifacts

- `src/controlsystemslab/adapters/`

## Depends on

- [CTRL-07-02](CTRL-07-02-run-persistence.md) Persistence of runs and predictions

## Source

Chapter 6 observability and recovery. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
