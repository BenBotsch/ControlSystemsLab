---
id: CTRL-07-02
title: "Persistence of runs and predictions"
epic: CTRL-07
status: planned
priority: p1
owner: unassigned
depends_on: [CTRL-02-01, RK-01-05]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-07-02 Persistence of runs and predictions

Epic [CTRL-07](../epics/CTRL-07-platform-and-delivery.md) Interfaces, delivery and operations

## Goal

Store runs so that they can be compared and audited.

## Scope

- Tables from `examples/runs.sql` in SQLite or JSONL
- Table run_components with run, role, component and digest
- Foreign keys are enabled per SQLite connection
- Pipeline with immutable intermediate products, so that a change recomputes only dependent outputs

## Not in scope

PostgreSQL and a shared artifact store.

## Acceptance

- [ ] The same run cannot be stored twice
- [ ] A failed or abstaining prediction has a reason and no value
- [ ] Before approval every expected case of the split exists exactly once
- [ ] After a change of one component only the dependent results are recomputed

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `duplicate_run_rejected`
- `missing_case_blocks_approval`

## Expected artifacts

- `src/controlsystemslab/adapters/`

## Depends on

- [CTRL-02-01](CTRL-02-01-pi-antiwindup-reference.md) Loader, data manifest and reference strategy pi_antiwindup
- [RK-01-05](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-01-05-prediction-evidence-score-review.md) Prediction, Evidence, Score, Artifact and Review (ResearchKit)

## Source

Chapter 4. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Added the pipeline pattern of chapter 2 to the scope.
