---
id: CTRL-07-04
title: "HTTP API and read-only MCP tools"
epic: CTRL-07
status: planned
priority: p2
owner: unassigned
depends_on: [CTRL-07-03]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-07-04 HTTP API and read-only MCP tools

Epic [CTRL-07](../epics/CTRL-07-platform-and-delivery.md) Interfaces, delivery and operations

## Goal

Expose the use cases without duplicating logic.

## Scope

- `POST /v1/runs` with an idempotency key, `GET /v1/runs/{id}`, `POST /v1/comparisons`
- FastAPI and optional MCP tools for reading and comparing
- Unique key, atomic commit and idempotent consumer

## Not in scope

Writing access through MCP.

## Acceptance

- [ ] A repeated job delivery yields exactly one publication
- [ ] Incompatible protocols are refused with status 409
- [ ] A second test identity cannot read a foreign case or artifact
- [ ] API and MCP tools accept no free shell command, URL or SQL statement

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `idempotent_run`
- `incompatible_protocol_409`
- `foreign_access_denied`
- `free_command_parameter_refused`

## Expected artifacts

- `apps/api/`

## Depends on

- [CTRL-07-03](CTRL-07-03-command-line.md) Command line for studies

## Source

Chapter 3 common development contracts and chapter 6. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Completed after a second comparison with the guide.
