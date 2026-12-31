---
id: CTRL-07-12
title: "Shadow mode for candidate strategies"
epic: CTRL-07
status: planned
priority: p2
owner: unassigned
depends_on: [CTRL-02-05, CTRL-07-02]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-07-12 Shadow mode for candidate strategies

Epic [CTRL-07](../epics/CTRL-07-platform-and-delivery.md) Interfaces, delivery and operations

## Goal

Try a new algorithm next to the reference without any effect on reference decisions.

## Scope

- Feature flag that selects a candidate strategy
- Own result set of the candidate with the same inputs as the reference

## Not in scope

Any effect of the candidate on the executed action.

## Acceptance

- [ ] The reference trace is identical with and without the candidate
- [ ] An unavailable candidate is reported and never replaced silently

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `shadow_candidate_does_not_change_trace`

## Expected artifacts

- `src/controlsystemslab/application/`

## Depends on

- [CTRL-02-05](CTRL-02-05-paired-comparison-pilot.md) Paired pilot study of PI and MPC
- [CTRL-07-02](CTRL-07-02-run-persistence.md) Persistence of runs and predictions

## Source

Chapter 2 design patterns. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Added after a comparison of the guide with the backlog. No implementation and no measurement yet.
