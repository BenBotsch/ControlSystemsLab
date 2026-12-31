---
id: CTRL-06-03
title: "Optional FMI co-simulation adapter"
epic: CTRL-06
status: planned
priority: p2
owner: unassigned
depends_on: [CTRL-01-07]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-06-03 Optional FMI co-simulation adapter

Epic [CTRL-06](../epics/CTRL-06-exchange-and-integration.md) Trace export and integration with other repositories

## Goal

Couple the plants with external simulation models.

## Scope

- FMI adapter for co-simulation
- FMUs are treated as potentially executable artifacts and run isolated

## Not in scope

A mandatory dependency on an FMI library.

## Acceptance

- [ ] The core runs without the adapter
- [ ] An unreviewed FMU is not started

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `core_runs_without_fmi`
- `unreviewed_fmu_is_blocked`

## Expected artifacts

- `src/controlsystemslab/adapters/`

## Depends on

- [CTRL-01-07](CTRL-01-07-coupled-tank-plants.md) Nonlinear tank plants

## Source

Chapter 1 epic table, chapters 2 and 3. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
