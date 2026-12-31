---
id: CTRL-07-03
title: "Command line for studies"
epic: CTRL-07
status: planned
priority: p1
owner: unassigned
depends_on: [CTRL-02-05, RK-02-06]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-07-03 Command line for studies

Epic [CTRL-07](../epics/CTRL-07-platform-and-delivery.md) Interfaces, delivery and operations

## Goal

Offer the use cases run, import, compare and submit review.

## Scope

- CLI under `apps/cli/`
- Composition root in `bootstrap/` as the only place that creates concrete clients

## Not in scope

Free shell, URL or SQL parameters.

## Acceptance

- [ ] The CLI runs the pilot study offline
- [ ] A changed artifact digest revokes its approval

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `cli_pilot_offline`
- `changed_digest_revokes_review`

## Expected artifacts

- `apps/cli/`
- `src/controlsystemslab/application/`
- `src/controlsystemslab/bootstrap/`

## Depends on

- [CTRL-02-05](CTRL-02-05-paired-comparison-pilot.md) Paired pilot study of PI and MPC
- [RK-02-06](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-02-06-cli.md) Command line for validate, run and compare (ResearchKit)

## Source

Chapters 2 and 3. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
