# Data objects, contracts and persistence

## Control objects

| Object | Fields and checks |
|---|---|
| PlantSpec | State names, units, start value, integrator, parameter limits |
| Measurement | tick, observed_at, available_at, covariance, frame_id, quality |
| ControllerState | Integrator, last valid value, mode, solver revision, warm start |
| DisturbanceSpec | Seed, start, end, affected channel, unit, type and intensity |
| StepTrace | Reference, estimate, requested and executed action, duration, error reason |
| SafetyReport | Invariant, smallest margin, first violation, fallback, restart |

[data-objects.json](../../examples/data-objects.json) shows one configuration. `control_case_from_json` in `domain/control_case.py` reads it into the checked objects of `domain/specs.py`, `domain/measurements.py` and `domain/records.py`. The conventions for times and missing values are in [ADR-007](../adr/ADR-007-time-and-measurements.md).

`run_study` in `application/run_study.py` runs a closed loop. It returns what was known at each decision, a StepTrace per decision and, separately, the reference states and outputs for the scorer. The conventions of the loop are in [ADR-008](../adr/ADR-008-closed-loop-and-replay.md).

`score_run` in `application/score_run.py` checks the limits of such a run and computes its metrics. The report lists the limits before the scores. MetricSpec and Score are in `domain/scores.py`. Direction, population, aggregation and missing policy are not implemented yet, because no feature compares several runs. The conventions are in [ADR-009](../adr/ADR-009-control-metrics.md).

`load_scenarios` in `adapters/scenario_files.py` returns the cases of one partition after it has checked the digest, the permitted use and the groups. `strategy_task` in `application/scenario_setup.py` reduces a case to what a strategy may know, and `scenario_setup` creates the setup of a run. Strategies are registered in `bootstrap/strategies.py` under a name and a version. The conventions are in [ADR-010](../adr/ADR-010-cases-and-strategies.md).

## Shared data model

```mermaid
erDiagram
    DATASET ||--o{ SPLIT : defines
    SPLIT ||--o{ RUN : supplies
    PROTOCOL ||--o{ RUN : governs
    COMPONENT ||--o{ RUN : implements
    RUN ||--o{ PREDICTION : produces
    RUN ||--o{ ARTIFACT : writes
    PREDICTION ||--o{ EVIDENCE : cites
    RUN ||--o{ SCORE : measures
    SCORE }o--|| METRIC : uses
    RUN ||--o{ REVIEW : receives
```

The diagram shows the primary component of a run. Further models, prompt versions, indices and simulators are stored in `run_components(run_id, role, component_id, digest)`. A prediction may cite several pieces of evidence, and shared evidence is connected through a mapping table. These records are provided by [ResearchKit](https://github.com/BenBotsch/ResearchKit).

| Object | Required fields | Invariants |
|---|---|---|
| DatasetManifest | id, revision, sha256, source_uri, license_ref, allowed_uses[], sensitivity, group_key, schema_rev | Origin and permitted use are clarified |
| SplitManifest | id, dataset_digest, method, seed, partitions, exclusions, digest | No group appears in two partitions |
| ComponentSpec | id, version, kind, entrypoint, digest, params, capabilities[], license_ref | The resolved configuration is archived |
| Protocol | id, version, task, input_schema, label_schema, metric_specs[], budget, stop_rules | No later change when results are compared |
| RunSpec | id, study_id, protocol_ref, components[], seed, split_ref, environment_ref, config_digest | An ID for the execution and a fingerprint for the content |
| Prediction | run_id, case_id, status, value, confidence, evidence_ids[], reason_code | An abstention has no value and a reason, a success has a well-defined value |
| Evidence | id, source_snapshot, locator, extracted_at, valid_from, valid_to, relation | The locator points to a concrete passage, region or time span |
| MetricSpec | name, version, unit, direction, population, aggregation, missing_policy | Boundary cases and denominators are documented |
| Score | run_id, metric_ref, stratum, estimate, n, lower, upper, method | A missing value has a reason, there are no silent zeros |
| Artifact | id, uri, media_type, size_bytes, digest, access_class, retention | Confidentiality of the source material is inherited |
| Review | artifact_digest, reviewer_role, decision, rationale, reviewed_at | A change of the document revokes the approval |

## Conventions

Timestamps are UTC in RFC 3339. Local legal dates are calendar days with a jurisdiction. Physical quantities always carry a unit. A confidence is called a probability only when event, reference population and calibration are defined. Money is stored in minor units or as Decimal, and a rounded display value is never an input. Raw data, derived tables and publishable summaries are stored separately.

## Identification data

A dataset for the identification has the schema `controlsystemslab.recording@1`. Each recording names its trial, its sample period, the unit of both signals, the actuator limits and the samples with a known error. A missing output is `null`. The protocol in [protocols/identification/v1](../../protocols/identification/v1/protocol.json) names the digests of the data and the split together with the settings for windows, dead time, scaling and folds. It is a draft without metrics. The conventions are in [ADR-011](../adr/ADR-011-identification-data.md).

## Metric record

[metric-record.schema.json](../../examples/metric-record.schema.json) is the minimal form. The full schema family also needs value ranges per metric, strata, the interval method and failure reasons. `undefined`, for example without positive cases, differs from a technical error. An importer validates the schema first, then foreign keys and invariants across domains.

## Database core

[runs.sql](../../examples/runs.sql) covers a local experiment. `component_digest` stands for the resolved strategy with configuration and environment. SQLite needs foreign keys enabled per connection. Before approval the split manifest is compared so that every expected case exists exactly once. The SQL does not enforce valid JSON. The contract layer does that.
