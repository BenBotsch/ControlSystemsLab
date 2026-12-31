---
id: CTRL-02-11
title: "Learned and fuzzy controllers"
epic: CTRL-02
status: idea
priority: p3
owner: unassigned
depends_on: [CTRL-02-05]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-02-11 Learned and fuzzy controllers

Epic [CTRL-02](../epics/CTRL-02-algorithms-and-tuning.md) Algorithm families and tuning

## Goal

Compare learned controllers with the established references.

## Scope

- Fuzzy and neuro-fuzzy control
- GP-MPC and differentiable MPC
- PPO, SAC and residual reinforcement learning

## Not in scope

Training for the battery case. That belongs to DigitalTwinRL.

## Acceptance

- [ ] Data and training budget are reported separately from the online cost
- [ ] RL results use several seeds, interquartile means and performance profiles after Agarwal et al.

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `training_and_online_cost_separated`

## Expected artifacts

- `research/findings/`
- `MODEL_CARD.md`

## Depends on

- [CTRL-02-05](CTRL-02-05-paired-comparison-pilot.md) Paired pilot study of PI and MPC

## Source

Chapter 1 section CTRL-02 and chapter 5 statistics. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Completed after a second comparison with the guide.
