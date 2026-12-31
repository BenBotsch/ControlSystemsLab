---
id: CTRL-05-01
title: "Simplex monitor and fallback controller"
epic: CTRL-05
status: planned
priority: p1
owner: unassigned
depends_on: [CTRL-02-01]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-05-01 Simplex monitor and fallback controller

Epic [CTRL-05](../epics/CTRL-05-safety-and-embedded.md) Safety monitor and embedded controllers

## Goal

Separate the experimental controller from an independent monitor and a conservative fallback.

## Scope

- Simplex architecture
- Invariants such as an upper temperature limit
- SafetyReport with smallest margin, first violation, fallback and restart

## Not in scope

Proofs of reachability.

## Acceptance

- [ ] A violation switches to the fallback and is recorded
- [ ] The monitor does not depend on the experimental controller

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `violation_activates_fallback`
- `monitor_is_independent`

## Expected artifacts

- `src/controlsystemslab/domain/monitor/`

## Depends on

- [CTRL-02-01](CTRL-02-01-pi-antiwindup-reference.md) Loader, data manifest and reference strategy pi_antiwindup

## Source

Chapter 1 section CTRL-05. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
