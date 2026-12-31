---
id: CTRL-07-08
title: "Release process and first release report"
epic: CTRL-07
status: planned
priority: p1
owner: unassigned
depends_on: [CTRL-02-05, CTRL-06-01, CTRL-07-01]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-07-08 Release process and first release report

Epic [CTRL-07](../epics/CTRL-07-platform-and-delivery.md) Interfaces, delivery and operations

## Goal

Publish a result that can be reproduced.

## Scope

- Manual release with a protected holdout, review, attestation and changelog
- Report from `docs/research/report-template.md`
- Data card, model card, CITATION.cff, architecture diagram and short demo
- Short English release description with architecture, demo, result file and limits
- Version manifest of each release with source repository, commit, release, media type, schema, hash, rights class and parents
- A new metric revision for a corrected denominator, with both variants recomputed
- A bridge run with the old reference for a new dataset
- Cost and run time limit of the release job

## Not in scope

Automatic publication or push.

## Acceptance

- [ ] Every published value links a command and a result file
- [ ] Unmeasured values are marked as unmeasured
- [ ] Rollback to the previous artifact version is tested
- [ ] Each release ships its version manifest
- [ ] A release meets all points of the definition of done

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `report_has_command_and_file`
- `rollback_previous_version`
- `release_has_manifest`
- `metric_revision_recomputes_both`

## Expected artifacts

- `.github/workflows/release.yml`
- `reports/`

## Depends on

- [CTRL-02-05](CTRL-02-05-paired-comparison-pilot.md) Paired pilot study of PI and MPC
- [CTRL-06-01](CTRL-06-01-e01-trace-export-and-import.md) Export and import of episode E01
- [CTRL-07-01](CTRL-07-01-continuous-integration.md) Continuous integration for Windows and Linux

## Source

Chapters 5, 6 and 7. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Completed after a second comparison with the guide.
