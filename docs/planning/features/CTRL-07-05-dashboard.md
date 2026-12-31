---
id: CTRL-07-05
title: "React dashboard and figures"
epic: CTRL-07
status: planned
priority: p2
owner: unassigned
depends_on: [CTRL-07-04]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-07-05 React dashboard and figures

Epic [CTRL-07](../epics/CTRL-07-platform-and-delivery.md) Interfaces, delivery and operations

## Goal

Show results in a way that reveals cases, data state and failure reasons.

## Scope

- React with TypeScript, OpenAPI client and ECharts, static exports with FigureKit
- Time-synchronous plot of set point, actual value, estimate, residual and limits
- Step response, Bode diagram for suitable linear models and Pareto front
- Independent choice of model, controller and disturbance

## Not in scope

An overall score across domains.

## Acceptance

- [ ] A click on a metric opens cases, data state and failure reasons
- [ ] Accessible tables complement the figures
- [ ] The Pareto plot appears only after limit violations are listed

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `metric_drilldown`
- `table_alternative_present`

## Expected artifacts

- `apps/web/`

## Depends on

- [CTRL-07-04](CTRL-07-04-http-api-and-mcp.md) HTTP API and read-only MCP tools

## Source

Chapter 1 UI and chapter 2 architecture. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
