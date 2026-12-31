---
id: CTRL-05-05
title: "Lyapunov, barrier and reachability analysis"
epic: CTRL-05
status: planned
priority: p2
owner: unassigned
depends_on: [CTRL-05-02]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-05-05 Lyapunov, barrier and reachability analysis

Epic [CTRL-05](../epics/CTRL-05-safety-and-embedded.md) Safety monitor and embedded controllers

## Goal

Add formal methods where the model allows them.

## Scope

- Lyapunov functions, control barrier functions and reachability analysis
- UPPAAL, PRISM or Z3 depending on the model
- Comparison ideas from Safe-Control-Gym

## Not in scope

One method for every model.

## Acceptance

- [ ] Each result states its model, assumptions and limits

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `barrier_condition_on_fixture`

## Expected artifacts

- `research/findings/`

## Depends on

- [CTRL-05-02](CTRL-05-02-temporal-requirements.md) Temporal requirements with RTAMT

## Source

Chapter 1 section CTRL-05. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
