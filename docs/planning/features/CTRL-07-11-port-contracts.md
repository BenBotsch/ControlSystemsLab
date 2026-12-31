---
id: CTRL-07-11
title: "Port contracts with fake and real adapters"
epic: CTRL-07
status: planned
priority: p1
owner: unassigned
depends_on: [CTRL-02-01, CTRL-06-02]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-07-11 Port contracts with fake and real adapters

Epic [CTRL-07](../epics/CTRL-07-platform-and-delivery.md) Interfaces, delivery and operations

## Goal

Keep models, stores and clocks exchangeable without changing the domain.

## Scope

- Ports ArtifactStore, DatasetAdapter, Strategy, Evaluator, ProposalStore and Clock
- Composition root in `bootstrap/` as the only place that creates concrete clients
- Contract tests that run with a fake and with the real adapter
- Decorator that measures time and memory without changing model code
- State machine for proposals from draft to publication
- Anti-corruption layer that translates telemetry, event logs and simulator formats at the boundary
- Separate versions for strategy, loader and scorer. The Evaluator port is the scorer
- Audit event for each review of an artifact digest and an immutable release

## Not in scope

A globally editable registry and ports without a second implementation or a test use.

## Acceptance

- [ ] Each contract test passes with the fake and with the real adapter
- [ ] A changed artifact digest revokes an approval
- [ ] Unknown states of a dataset are not stored as zero
- [ ] An invalid transition from draft to publication fails
- [ ] An approval leaves an audit event and the released object cannot change

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `port_contract_suite`
- `digest_change_revokes_approval`
- `approval_writes_audit_event`

## Expected artifacts

- `src/controlsystemslab/ports/`, `src/controlsystemslab/bootstrap/`, `tests/contracts/`

## Depends on

- [CTRL-02-01](CTRL-02-01-pi-antiwindup-reference.md) Loader, data manifest and reference strategy pi_antiwindup
- [CTRL-06-02](CTRL-06-02-artifact-import-check.md) Quarantine and verification of imported artifacts

## Source

Chapter 2 design patterns and chapter 3 development contracts. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Added after a comparison of the guide with the backlog. No implementation and no measurement yet.
- 2026-12-31: Completed after a second comparison with the guide.
