---
id: CTRL-03-06
title: "External identification benchmarks"
epic: CTRL-03
status: planned
priority: p2
owner: unassigned
depends_on: [CTRL-03-03]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-03-06 External identification benchmarks

Epic [CTRL-03](../epics/CTRL-03-identification-and-discovery.md) System identification and physics discovery

## Goal

Check the methods on data that was not produced here.

## Scope

- Silverbox, Wiener-Hammerstein and Bouc-Wen from Nonlinear Benchmark

## Not in scope

Redistribution of external data.

## Acceptance

- [ ] Each dataset has a manifest with origin, licence, permitted use and digest
- [ ] External results are reported separately

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `dataset_without_licence_is_blocked`

## Expected artifacts

- `data/manifests/`

## Depends on

- [CTRL-03-03](CTRL-03-03-model-evaluation.md) Rollout, extrapolation and closed-loop evaluation

## Source

Chapter 1 section CTRL-03 step 5. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
