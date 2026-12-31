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

## Not in scope

Signature verification of the producer, which the example does not cover.

## Acceptance

- [ ] A changed byte, an unknown schema and a sealed partition are rejected
- [ ] The expected digest never comes from the same unverified source as the payload
- [ ] No Python module is imported from a data manifest
- [ ] An unknown required field or an incompatible unit blocks the import

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `tampered_artifact_rejected`
- `unknown_schema_rejected`
- `sealed_partition_rejected`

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
