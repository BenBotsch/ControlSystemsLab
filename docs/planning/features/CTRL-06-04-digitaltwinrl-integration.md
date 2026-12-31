---
id: CTRL-06-04
title: "Integration check against DigitalTwinRL"
epic: CTRL-06
status: planned
priority: p2
owner: unassigned
depends_on: [CTRL-02-04, CTRL-06-01, DT-01-04]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-06-04 Integration check against DigitalTwinRL

Epic [CTRL-06](../epics/CTRL-06-exchange-and-integration.md) Trace export and integration with other repositories

## Goal

Use the storage case as a further consumer of the generic algorithms.

## Scope

- Contract test of the controller interface with the battery scenario

## Not in scope

Energy case, tariff, reinforcement learning training and cost evaluation. They stay in DigitalTwinRL.

## Acceptance

- [ ] The integration runs against a released package and not against a neighbouring checkout

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `battery_consumer_contract`

## Expected artifacts

- `tests/contracts/`

## Depends on

- [CTRL-02-04](CTRL-02-04-constrained-mpc.md) Constrained MPC with solver budget and fallback
- [CTRL-06-01](CTRL-06-01-e01-trace-export-and-import.md) Export and import of episode E01
- [DT-01-04](https://github.com/BenBotsch/DigitalTwinRL/blob/develop/docs/planning/features/DT-01-04-replay-and-scenarios.md) Scenario format, deterministic reset and replay (DigitalTwinRL)

## Source

Chapter 1 leading question and epic table. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
