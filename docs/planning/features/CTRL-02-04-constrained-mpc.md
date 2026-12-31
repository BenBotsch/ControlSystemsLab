---
id: CTRL-02-04
title: "Constrained MPC with solver budget and fallback"
epic: CTRL-02
status: planned
priority: p0
owner: unassigned
depends_on: [CTRL-02-01]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-02-04 Constrained MPC with solver budget and fallback

Epic [CTRL-02](../epics/CTRL-02-algorithms-and-tuning.md) Algorithm families and tuning

## Goal

Provide the candidate strategy `constrained_mpc`. This is the first half of the third planned pull request.

## Scope

- Receding horizon with state, input and rate limits, only the first action is executed
- Prototype with do-mpc and CasADi, generated solvers with acados as an optional adapter
- Solver status, residuals and solution time are stored
- A defined and tested fallback on infeasibility or deadline overrun

## Not in scope

Nonlinear, economic and distributed variants.

## Acceptance

- [ ] All controllers get the same preview information
- [ ] Infeasibility and overrun activate the fallback and are recorded

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `only_first_action_applied`
- `infeasible_triggers_fallback`
- `deadline_overrun_is_counted`

## Expected artifacts

- `src/controlsystemslab/adapters/`
- `src/controlsystemslab/domain/controllers/`

## Depends on

- [CTRL-02-01](CTRL-02-01-pi-antiwindup-reference.md) Loader, data manifest and reference strategy pi_antiwindup

## Source

Chapter 1 section CTRL-02 MPC, chapter 7 pull request 3. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
