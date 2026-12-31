---
id: CTRL-02-03
title: "State feedback, LQR and LQG"
epic: CTRL-02
status: planned
priority: p1
owner: unassigned
depends_on: [CTRL-02-01, CTRL-04-01, CTRL-02-04]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-02-03 State feedback, LQR and LQG

Epic [CTRL-02](../epics/CTRL-02-algorithms-and-tuning.md) Algorithm families and tuning

## Goal

Add optimal linear state feedback with full and estimated states.

## Scope

- Discrete Riccati solution with Q positive semidefinite and R positive definite
- Check of stabilisability, detectability and of the eigenvalues of A_d - B_d K
- python-control as the comparison reference, with the discrete variant for discrete matrices
- Comparison of PI, LQR and MPC on the same suitable plant with their tuning cost

## Not in scope

Global stability claims. Nominal linear stability does not survive saturation by itself.

## Acceptance

- [ ] The gain matches the reference within a tolerance
- [ ] Runs with ideal and with estimated states are labelled separately
- [ ] PI, LQR and MPC run the same scenarios on one plant and each tuning cost is documented

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `lqr_matches_reference`
- `closed_loop_eigenvalues_stable`
- `ideal_vs_estimated_is_labelled`
- `pi_lqr_mpc_same_plant`

## Expected artifacts

- `src/controlsystemslab/domain/controllers/`
- `src/controlsystemslab/adapters/`

## Depends on

- [CTRL-02-01](CTRL-02-01-pi-antiwindup-reference.md) Loader, data manifest and reference strategy pi_antiwindup
- [CTRL-04-01](CTRL-04-01-complementary-and-kalman-filter.md) Complementary filter and linear Kalman filter
- [CTRL-02-04](CTRL-02-04-constrained-mpc.md) Constrained MPC with solver budget and fallback

## Source

Chapter 1 section CTRL-02. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Completed after a second comparison with the guide.
