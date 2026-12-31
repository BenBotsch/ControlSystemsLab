---
id: CTRL-07-06
title: "Controls from the threat model"
epic: CTRL-07
status: planned
priority: p1
owner: unassigned
depends_on: [CTRL-06-02]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-07-06 Controls from the threat model

Epic [CTRL-07](../epics/CTRL-07-platform-and-delivery.md) Interfaces, delivery and operations

## Goal

Turn the threat model into tests.

## Scope

- Field allowlist for traces
- Sources are data and never instructions
- Unique package source, lockfile and approved wheels
- Isolated decoder with limits for size, paths, resolution and compute time
- Data classes public, synthetic-reviewed, restricted and sensitive
- Model artifacts from permitted versioned sources, Safetensors preferred, no uncontrolled code execution
- Cache keys that contain schema, data, rights scope, model, code and parameters
- System rules separate from sources and no tool rights in the extractor
- No network rights for the isolated decoder

## Not in scope

Processing of sensitive or personal data, which stays disabled.

## Acceptance

- [ ] Artificial markers never appear in logs and reports
- [ ] A damaged download ends the import before a model starts
- [ ] An unknown package supplier is rejected
- [ ] Data of unknown origin stays blocked
- [ ] A role change or a new model forces a separate cache entry
- [ ] A document with a foreign instruction changes no permission
- [ ] A broken media file or archive leads to a controlled error

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `marker_not_in_logs`
- `damaged_artifact_stops_import`
- `foreign_instruction_changes_nothing`
- `broken_file_controlled_error`

## Expected artifacts

- `tests/integration/`
- `SECURITY.md`

## Depends on

- [CTRL-06-02](CTRL-06-02-artifact-import-check.md) Quarantine and verification of imported artifacts

## Source

Chapter 6 threat model. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Added the threat model rows on model artifacts and poisoned caches.
- 2026-12-31: Completed after a second comparison with the guide.
