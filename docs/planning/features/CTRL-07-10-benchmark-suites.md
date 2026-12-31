---
id: CTRL-07-10
title: "Benchmark suites and sealed tests"
epic: CTRL-07
status: planned
priority: p1
owner: unassigned
depends_on: [CTRL-02-05, CTRL-07-01]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-07-10 Benchmark suites and sealed tests

Epic [CTRL-07](../epics/CTRL-07-platform-and-delivery.md) Interfaces, delivery and operations

## Goal

Separate installation checks, regression, development and final statements.

## Scope

- Suite smoke with small artificial boundary cases on every pull request, offline on CPU
- Suite regression with public versioned fixtures for affected components
- Suite development with logged runs on train and dev data
- Suite release on an untouched holdout in a controlled job
- Suite external with another source, time, site, generator or climate
- Test data on an isolated volume that only the scorer reads, with hash and group checks
- Scheduled development runs on a controlled runner that reuse unchanged expensive features from validated caches

## Not in scope

New scientific claims from a public test with published labels.

## Acceptance

- [ ] The smoke suite runs without network on every pull request
- [ ] The holdout is read by the scorer in the release job only
- [ ] An inspected faulty test case moves to the next development set and the old evaluation is kept
- [ ] A deliberately overlapping ID blocks the run

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `smoke_runs_offline`
- `overlapping_id_blocks_run`

## Expected artifacts

- `protocols/`, `.github/workflows/benchmark.yml`

## Depends on

- [CTRL-02-05](CTRL-02-05-paired-comparison-pilot.md) Paired pilot study of PI and MPC
- [CTRL-07-01](CTRL-07-01-continuous-integration.md) Continuous integration for Windows and Linux

## Source

Chapter 5 suites. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Added after a comparison of the guide with the backlog. No implementation and no measurement yet.
- 2026-12-31: Completed after a second comparison with the guide.
