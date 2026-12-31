---
id: CTRL-05-02
title: "Temporal requirements with RTAMT"
epic: CTRL-05
status: planned
priority: p1
owner: unassigned
depends_on: [CTRL-05-01]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-05-02 Temporal requirements with RTAMT

Epic [CTRL-05](../epics/CTRL-05-safety-and-embedded.md) Safety monitor and embedded controllers

## Goal

Check time-dependent requirements offline and during the run.

## Scope

- RTAMT specifications for the invariants
- Offline and online evaluation

## Not in scope

Formal proofs.

## Acceptance

- [ ] Offline and online evaluation agree on the same trace

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `offline_equals_online`

## Expected artifacts

- `src/controlsystemslab/adapters/`

## Depends on

- [CTRL-05-01](CTRL-05-01-simplex-safety-monitor.md) Simplex monitor and fallback controller

## Source

Chapter 1 section CTRL-05. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
