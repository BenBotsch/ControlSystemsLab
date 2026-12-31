---
id: CTRL-06-05
title: "Transfer proposals between repositories"
epic: CTRL-06
status: planned
priority: p2
owner: unassigned
depends_on: [CTRL-06-02]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-06-05 Transfer proposals between repositories

Epic [CTRL-06](../epics/CTRL-06-exchange-and-integration.md) Trace export and integration with other repositories

## Goal

Learn from the findings of other repositories in a controlled way.

## Scope

- Proposal format as in `examples/transfer-proposal.yaml`
- Order of transfer: test cases and findings, then algorithms, then model weights
- Comparison of no pretraining, external and local pretraining on the same target sample
- Upstream change with a matrix test of old and new interfaces
- A new error becomes a minimal reproducible case that local development may use at once

## Not in scope

Automatic adoption of weights, labels or decisions.

## Acceptance

- [ ] A published case is excluded from untouched holdouts
- [ ] Transfer gain and negative transfer are reported with total and marginal effort
- [ ] A regression is rolled back with commit and lockfile
- [ ] A case reaches the shared test kit only after a subject approval and as an anonymised or newly synthesised example

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `public_case_not_in_holdout`
- `unapproved_case_not_shared`

## Expected artifacts

- `research/hypotheses/`

## Depends on

- [CTRL-06-02](CTRL-06-02-artifact-import-check.md) Quarantine and verification of imported artifacts

## Source

Chapter 3 learning between repositories. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Completed after a second comparison with the guide.
