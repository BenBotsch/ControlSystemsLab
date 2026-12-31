---
id: CTRL-06-02
title: "Quarantine and verification of imported artifacts"
epic: CTRL-06
status: planned
priority: p1
owner: unassigned
depends_on: [CTRL-06-01, RK-01-05]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-06-02 Quarantine and verification of imported artifacts

Epic [CTRL-06](../epics/CTRL-06-exchange-and-integration.md) Trace export and integration with other repositories

## Goal

Accept artifacts of other repositories only after checks.

## Scope

- Version manifest with source repository, commit, release, media type, schema, hash, rights class and parents
- Quarantine, then checks of size, digest, publisher, format, usage right, time and split
- Payload validation of units, time windows and parents after the envelope check in `examples/check_artifact.py`
- Plugins through entry points only after a match with an approved catalogue
- Verification of a trusted proof of origin before an approved component is resolved
- A new major schema is read only through a tested migration adapter
- The importer validates the schema first, then foreign keys and invariants across domains

## Not in scope

A signing infrastructure of the producers. The example checks the envelope only.

## Acceptance

- [ ] A changed byte, an unknown schema and a sealed partition are rejected
- [ ] The expected digest never comes from the same unverified source as the payload
- [ ] No Python module is imported from a data manifest
- [ ] An unknown required field or an incompatible unit blocks the import
- [ ] A component without a verified proof of origin is not resolved
- [ ] A new major schema without a tested adapter is refused
- [ ] A broken foreign key is reported after a valid schema check

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `tampered_artifact_rejected`
- `unknown_schema_rejected`
- `sealed_partition_rejected`
- `unproven_origin_not_resolved`
- `major_schema_needs_adapter`
- `schema_before_references`

## Expected artifacts

- `src/controlsystemslab/ports/store.py`
- `src/controlsystemslab/adapters/`

## Depends on

- [CTRL-06-01](CTRL-06-01-e01-trace-export-and-import.md) Export and import of episode E01
- [RK-01-05](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-01-05-prediction-evidence-score-review.md) Prediction, Evidence, Score, Artifact and Review (ResearchKit)

## Source

Chapter 3 loading components and local import test. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: The verification of the proof of origin moved into the scope, because chapter 3 of the guide requires it for a build.
- 2026-12-31: Completed after a second comparison with the guide.
