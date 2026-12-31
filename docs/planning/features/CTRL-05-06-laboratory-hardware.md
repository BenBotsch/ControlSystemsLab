---
id: CTRL-05-06
title: "Optional laboratory hardware with independent shutdown"
epic: CTRL-05
status: idea
priority: p3
owner: unassigned
depends_on: [CTRL-05-04]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-05-06 Optional laboratory hardware with independent shutdown

Epic [CTRL-05](../epics/CTRL-05-safety-and-embedded.md) Safety monitor and embedded controllers

## Goal

Decide whether a controller may run on laboratory hardware.

## Scope

- Choice of a target device
- Independent hardware shutdown

## Not in scope

Any connection to real actuators without a separate decision of the maintainer.

## Acceptance

- [ ] A decision record exists before any hardware is connected

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- None before the decision

## Expected artifacts

- `docs/adr/`

## Depends on

- [CTRL-05-04](CTRL-05-04-timing-and-numeric-formats.md) Timing tests and numeric formats

## Source

Chapter 1 section CTRL-05. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
