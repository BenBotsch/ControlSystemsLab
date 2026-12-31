---
id: CTRL-06
title: "Trace export and integration with other repositories"
status: planned
priority: p0
depends_on: [CTRL-01]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-06 Trace export and integration with other repositories

## Goal

Exchange versioned traces and findings with other repositories without sharing a checkout.

## Acceptance

- [ ] The E01 export serves the defence and cyber consumers
- [ ] FMI is available for optional co-simulation
- [ ] The integration against DigitalTwinRL is checked

## Not in scope

No automatic command passes between control, defence and cyber. No repository is changed automatically.

## Depends on

- [CTRL-01](CTRL-01-modelling-and-numerics.md)

## Features

| Feature | Title | Depends on |
|---|---|---|
| [CTRL-06-01](../features/CTRL-06-01-e01-trace-export-and-import.md) | Export and import of episode E01 | [CTRL-01-05](../features/CTRL-01-05-deterministic-loop-and-replay.md), [RK-01-06](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-01-06-schema-export-and-compatibility.md) |
| [CTRL-06-02](../features/CTRL-06-02-artifact-import-check.md) | Quarantine and verification of imported artifacts | [CTRL-06-01](../features/CTRL-06-01-e01-trace-export-and-import.md), [RK-01-05](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-01-05-prediction-evidence-score-review.md) |
| [CTRL-06-03](../features/CTRL-06-03-fmi-co-simulation.md) | Optional FMI co-simulation adapter | [CTRL-01-07](../features/CTRL-01-07-coupled-tank-plants.md) |
| [CTRL-06-04](../features/CTRL-06-04-digitaltwinrl-integration.md) | Integration check against DigitalTwinRL | [CTRL-02-04](../features/CTRL-02-04-constrained-mpc.md), [CTRL-06-01](../features/CTRL-06-01-e01-trace-export-and-import.md), [DT-01-04](https://github.com/BenBotsch/DigitalTwinRL/blob/develop/docs/planning/features/DT-01-04-replay-and-scenarios.md) |
| [CTRL-06-05](../features/CTRL-06-05-transfer-proposals.md) | Transfer proposals between repositories | [CTRL-06-02](../features/CTRL-06-02-artifact-import-check.md) |

## Source

Chapters 1 and 3. See the [guide](../../source/ControlSystemsLab.md).
