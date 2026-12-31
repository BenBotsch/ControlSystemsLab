---
id: CTRL-01-06
title: "Control quality metrics and limit violations"
epic: CTRL-01
status: planned
priority: p0
owner: unassigned
depends_on: [CTRL-01-05]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-01-06 Control quality metrics and limit violations

Epic [CTRL-01](../epics/CTRL-01-modelling-and-numerics.md) Modelling and numerical core

## Goal

Report control quality with defined formulas and units.

## Scope

- IAE, ISE, ITAE and control effort J_u
- Rise time from 10 to 90 percent, overshoot, steady-state error and lasting settling within a band fixed in advance
- Limit violations listed separately and before any Pareto plot
- Metric records with value range, strata, interval method and error reasons

## Not in scope

Energy in physical units without a power model. J_u is control effort only.

## Acceptance

- [ ] Each metric has a test with a hand-calculated value
- [ ] A run that never reaches the band is marked as not settled
- [ ] Metrics of different horizons or units are not compared
- [ ] A signal that enters the band and leaves it again has not settled at the first entry
- [ ] An undefined metric, for example without positive cases, differs from a technical error

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `iae_hand_value`
- `never_settled_is_flagged`
- `incompatible_horizon_rejected`
- `leaving_the_band_is_not_settled`
- `undefined_differs_from_error`

## Expected artifacts

- `src/controlsystemslab/domain/metrics.py`

## Depends on

- [CTRL-01-05](CTRL-01-05-deterministic-loop-and-replay.md) Deterministic simulation loop and replay

## Source

Chapter 1 CPU reference and metrics. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Completed after a second comparison with the guide.
