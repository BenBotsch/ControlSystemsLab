---
id: CTRL-07
title: "Interfaces, delivery and operations"
status: planned
priority: p0
depends_on: [CTRL-01]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-07 Interfaces, delivery and operations

## Goal

Make the laboratory installable, checkable, operable and presentable.

## Acceptance

- [ ] A fresh clone installs the built package on Windows and Linux
- [ ] CLI, API and dashboard call the same use cases
- [ ] Every published result links a command and a result file

## Not in scope

A team profile with queue, object storage or Kubernetes is built only when an independent compute or trust boundary requires it.

## Depends on

- [CTRL-01](CTRL-01-modelling-and-numerics.md)

## Features

| Feature | Title | Depends on |
|---|---|---|
| [CTRL-07-01](../features/CTRL-07-01-continuous-integration.md) | Continuous integration for Windows and Linux | [CTRL-01-01](../features/CTRL-01-01-package-and-cpu-reference-loop.md) |
| [CTRL-07-02](../features/CTRL-07-02-run-persistence.md) | Persistence of runs and predictions | [CTRL-02-01](../features/CTRL-02-01-pi-antiwindup-reference.md), [RK-01-05](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-01-05-prediction-evidence-score-review.md) |
| [CTRL-07-03](../features/CTRL-07-03-command-line.md) | Command line for studies | [CTRL-02-05](../features/CTRL-02-05-paired-comparison-pilot.md), [RK-02-06](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-02-06-cli.md) |
| [CTRL-07-04](../features/CTRL-07-04-http-api-and-mcp.md) | HTTP API and read-only MCP tools | [CTRL-07-03](../features/CTRL-07-03-command-line.md) |
| [CTRL-07-05](../features/CTRL-07-05-dashboard.md) | React dashboard and figures | [CTRL-07-04](../features/CTRL-07-04-http-api-and-mcp.md) |
| [CTRL-07-06](../features/CTRL-07-06-security-controls.md) | Controls from the threat model | [CTRL-06-02](../features/CTRL-06-02-artifact-import-check.md) |
| [CTRL-07-07](../features/CTRL-07-07-observability-and-recovery.md) | Tracing, metrics and recovery exercise | [CTRL-07-02](../features/CTRL-07-02-run-persistence.md) |
| [CTRL-07-08](../features/CTRL-07-08-release-and-report.md) | Release process and first release report | [CTRL-02-05](../features/CTRL-02-05-paired-comparison-pilot.md), [CTRL-06-01](../features/CTRL-06-01-e01-trace-export-and-import.md), [CTRL-07-01](../features/CTRL-07-01-continuous-integration.md) |
| [CTRL-07-09](../features/CTRL-07-09-method-register-and-updates.md) | Method register and monthly source review | [CTRL-02-05](../features/CTRL-02-05-paired-comparison-pilot.md) |
| [CTRL-07-10](../features/CTRL-07-10-benchmark-suites.md) | Benchmark suites and sealed tests | [CTRL-02-05](../features/CTRL-02-05-paired-comparison-pilot.md), [CTRL-07-01](../features/CTRL-07-01-continuous-integration.md) |
| [CTRL-07-11](../features/CTRL-07-11-port-contracts.md) | Port contracts with fake and real adapters | [CTRL-02-01](../features/CTRL-02-01-pi-antiwindup-reference.md), [CTRL-06-02](../features/CTRL-06-02-artifact-import-check.md) |
| [CTRL-07-12](../features/CTRL-07-12-shadow-mode.md) | Shadow mode for candidate strategies | [CTRL-02-05](../features/CTRL-02-05-paired-comparison-pilot.md), [CTRL-07-02](../features/CTRL-07-02-run-persistence.md) |
| [CTRL-07-13](../features/CTRL-07-13-single-gpu-profile.md) | Single GPU profile | [CTRL-02-05](../features/CTRL-02-05-paired-comparison-pilot.md), [RK-02-05](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-02-05-resource-protocol.md) |
| [CTRL-07-14](../features/CTRL-07-14-team-profile.md) | Team profile for parallel studies | [CTRL-07-02](../features/CTRL-07-02-run-persistence.md), [CTRL-07-04](../features/CTRL-07-04-http-api-and-mcp.md) |

## Source

Chapters 2, 4, 6 and 7. The guide defines no epic for this work, so it was added in this repository. See the [guide](../../source/ControlSystemsLab.md).
