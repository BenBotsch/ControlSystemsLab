---
id: CTRL-02-12
title: "Study of generated controller configurations"
epic: CTRL-02
status: idea
priority: p3
owner: unassigned
depends_on: [CTRL-02-06]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-02-12 Study of generated controller configurations

Epic [CTRL-02](../epics/CTRL-02-algorithms-and-tuning.md) Algorithm families and tuning

## Goal

Test automated proposals for controller configurations in a separate study.

## Scope

- Declarative and type-checked proposals in the simulator only
- Motivation from the preprint arXiv 2607.21292

## Not in scope

Executing generated code and transferring a proposal to hardware.

## Acceptance

- [ ] A proposal that fails the type check is never simulated

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `invalid_proposal_rejected`

## Expected artifacts

- `research/hypotheses/`

## Depends on

- [CTRL-02-06](CTRL-02-06-tuning-study.md) Tuning methods under equal budgets

## Source

Chapter 1 section CTRL-02 tuning. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
