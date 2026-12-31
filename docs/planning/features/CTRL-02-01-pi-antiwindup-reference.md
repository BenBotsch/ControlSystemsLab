---
id: CTRL-02-01
title: "Loader, data manifest and reference strategy pi_antiwindup"
epic: CTRL-02
status: planned
priority: p0
owner: unassigned
depends_on: [CTRL-01-05, RK-01-06]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-02-01 Loader, data manifest and reference strategy pi_antiwindup

Epic [CTRL-02](../epics/CTRL-02-algorithms-and-tuning.md) Algorithm families and tuning

## Goal

Provide the reference strategy of the pilot study. This is the second planned pull request.

## Scope

- First loader and data manifest for the development cases
- Strategy port with a registered `pi_antiwindup`
- Anti-windup by conditional integration or back-calculation, fed with the applied action

## Not in scope

Other controller families.

## Acceptance

- [ ] Groups and time availability are checked
- [ ] The strategy has no access to reference labels
- [ ] Integrator behaviour at saturation is tested

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `antiwindup_stops_integration`
- `no_access_to_labels`
- `group_in_one_partition`

## Expected artifacts

- `src/controlsystemslab/ports/strategy.py`
- `src/controlsystemslab/domain/controllers/`
- `data/manifests/`

## Depends on

- [CTRL-01-05](CTRL-01-05-deterministic-loop-and-replay.md) Deterministic simulation loop and replay
- [RK-01-06](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-01-06-schema-export-and-compatibility.md) Schema export with valid, invalid and older examples (ResearchKit)

## Source

Chapter 1 section CTRL-02, chapter 7 pull request 2. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
