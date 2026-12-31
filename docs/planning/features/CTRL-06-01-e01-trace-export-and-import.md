---
id: CTRL-06-01
title: "Export and import of episode E01"
epic: CTRL-06
status: planned
priority: p0
owner: unassigned
depends_on: [CTRL-01-05, RK-01-06]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-06-01 Export and import of episode E01

Epic [CTRL-06](../epics/CTRL-06-exchange-and-integration.md) Trace export and integration with other repositories

## Goal

Let other repositories consume an example without knowing the working directory of the producer. This is the fourth planned pull request.

## Scope

- Trace format portfolio.trace@1 with episode, event, occurrence and observation time, interval, measurements, quality, partition, rights and parents
- Manifest with the further events and the time axis
- External contract tests
- Export of technical metadata only, as a redacted event stream
- Mini suites of all registered consumers for shared contracts

## Not in scope

Supply evaluation and telemetry delay analysis. They belong to the consumers.

## Acceptance

- [ ] The row in `examples/trace-e01.json` validates
- [ ] Control does not use the late measurement at 00:30
- [ ] Times are UTC and the interval includes its start and excludes its end
- [ ] A consumer reads the example without the producer checkout
- [ ] The metadata export contains no redacted field
- [ ] A change of a shared contract runs the mini suites of all registered consumers

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `late_value_not_used_early`
- `e01_round_trip`
- `consumer_contract`
- `metadata_export_is_redacted`
- `contract_change_runs_consumer_suites`

## Expected artifacts

- `src/controlsystemslab/application/import_trace.py`
- `data/fixtures/e01/`
- `tests/contracts/`

## Depends on

- [CTRL-01-05](CTRL-01-05-deterministic-loop-and-replay.md) Deterministic simulation loop and replay
- [RK-01-06](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-01-06-schema-export-and-compatibility.md) Schema export with valid, invalid and older examples (ResearchKit)

## Source

Chapter 3 scenario E01, chapter 7 pull request 4. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Completed after a second comparison with the guide.
- 2026-12-31: Took over the mini suites of all registered consumers from CTRL-07-01 after the decision on open point 11.
