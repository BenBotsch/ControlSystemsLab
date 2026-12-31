---
id: CTRL-07-01
title: "Continuous integration for Windows and Linux"
epic: CTRL-07
status: planned
priority: p0
owner: unassigned
depends_on: [CTRL-01-01]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-07-01 Continuous integration for Windows and Linux

Epic [CTRL-07](../epics/CTRL-07-platform-and-delivery.md) Interfaces, delivery and operations

## Goal

Check every pull request quickly and without external services.

## Scope

- Formatting, lint, types, schema and import boundaries, then unit and property tests
- Built wheel installed in a fresh environment
- Actions pinned to full commit SHAs and `contents: read` by default
- SBOM and dependency check after a merge
- Selection of the affected packages and of the suites of dependent consumers
- Mini suites of all registered consumers for shared contracts
- After a merge CLI and API tests once both exist, and a Docker image where relevant
- Reusable workflows through `workflow_call` with fixed input types, a full commit SHA and no blanket secret inheritance. The consumer checks out its own files
- Write and OIDC rights only in release jobs that need them, and no long-lived publishing token

## Not in scope

GPU runs and real cases in pull requests. Unreviewed external pull requests on private runners.

## Acceptance

- [ ] CI installs the built package on Windows and Ubuntu
- [ ] A separate job proves that no local workspace import hides a missing wheel
- [ ] The domain imports no vendor SDK
- [ ] A change of a shared contract runs the mini suites of all registered consumers
- [ ] No workflow passes all secrets on to a reusable workflow

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `domain_import_boundary`
- `clean_wheel_install`
- `contract_change_runs_consumer_suites`

## Expected artifacts

- `.github/workflows/ci.yml`

## Depends on

- [CTRL-01-01](CTRL-01-01-package-and-cpu-reference-loop.md) Package scaffold and CPU reference loop

## Source

Chapter 6 CI/CD. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Completed after a second comparison with the guide.
