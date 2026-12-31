---
id: CTRL-07-14
title: "Team profile for parallel studies"
epic: CTRL-07
status: idea
priority: p3
owner: unassigned
depends_on: [CTRL-07-02, CTRL-07-04]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-07-14 Team profile for parallel studies

Epic [CTRL-07](../epics/CTRL-07-platform-and-delivery.md) Interfaces, delivery and operations

## Goal

Let several people run studies with roles when local files no longer suffice.

## Scope

- PostgreSQL, artifact store, MLflow dataset tracking and OpenTelemetry behind the existing ports
- Transactional outbox with a deduplicating consumer for asynchronous operation
- Roles and authorisation per object and request

## Not in scope

Queue, object storage and Kubernetes before an independent compute or trust boundary requires them.

## Acceptance

- [ ] State and event are written in one transaction
- [ ] A second test identity cannot read a case or artifact of the first
- [ ] The canonical manifests stay portable without MLflow

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `outbox_delivers_once`
- `foreign_case_not_readable`

## Expected artifacts

- `src/controlsystemslab/adapters/`

## Depends on

- [CTRL-07-02](CTRL-07-02-run-persistence.md) Persistence of runs and predictions
- [CTRL-07-04](CTRL-07-04-http-api-and-mcp.md) HTTP API and read-only MCP tools

## Source

Chapter 2 design patterns and chapter 6 profiles. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Added after a comparison of the guide with the backlog. No implementation and no measurement yet.
