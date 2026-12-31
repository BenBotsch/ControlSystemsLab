---
id: CTRL-07-09
title: "Method register and monthly source review"
epic: CTRL-07
status: planned
priority: p2
owner: unassigned
depends_on: [CTRL-02-05]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-07-09 Method register and monthly source review

Epic [CTRL-07](../epics/CTRL-07-platform-and-delivery.md) Interfaces, delivery and operations

## Goal

Follow new methods without losing historical comparability.

## Scope

- Register fields paper_id, revision, status, claim, code, weights, data, protocol_match, reproduction, decision and revisit
- Adapter procedure for a new method with its own stable ID
- 2x2 experiment when data and model change together
- Separate modes for equal resources and equal tuning budget

## Not in scope

Automatic switch to a new state of the sources.

## Acceptance

- [ ] A failed synchronisation is visibly marked
- [ ] Every report names the last verified state of its sources
- [ ] Old weights, digests and configurations stay referenceable as far as licences allow

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `failed_sync_is_visible`

## Expected artifacts

- `research/papers/`
- `docs/research/register.md`

## Depends on

- [CTRL-02-05](CTRL-02-05-paired-comparison-pilot.md) Paired pilot study of PI and MPC

## Source

Chapter 5 new methods and updates. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
