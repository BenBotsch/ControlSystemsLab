# Backlog

This file lists all features of ControlSystemsLab. The feature files contain scope, acceptance criteria and tests. No feature is ready at the moment. [CTRL-01-03](features/CTRL-01-03-linear-reference-plants.md) and [CTRL-01-04](features/CTRL-01-04-data-objects-and-measurement-model.md) are in review. [CTRL-01-05](features/CTRL-01-05-deterministic-loop-and-replay.md) and [CTRL-01-06](features/CTRL-01-06-control-metrics.md) are implemented and stay `planned` until the features they depend on are done.

`ready` means that all dependencies are done. `idea` means that the feature needs a separate decision before it is planned. Dependencies between features are binding, those between epics give orientation. The [roadmap](roadmap.md) shows the order of work.

## [CTRL-01](epics/CTRL-01-modelling-and-numerics.md) Modelling and numerical core

Provide plants, discretisation, measurement model and replay so that every control decision can be recalculated from the values that were available at that time.

| Feature | Title | Status | Priority | Depends on |
|---|---|---|---|---|
| [CTRL-01-01](features/CTRL-01-01-package-and-cpu-reference-loop.md) | Package scaffold and CPU reference loop | done | p0 | none |
| [CTRL-01-02](features/CTRL-01-02-discretisation-and-integrators.md) | Exact step, Euler and RK4 for linear plants | done | p0 | CTRL-01-01 |
| [CTRL-01-03](features/CTRL-01-03-linear-reference-plants.md) | Reference plants PT2, dead time and spring-mass-damper | review | p1 | CTRL-01-02 |
| [CTRL-01-04](features/CTRL-01-04-data-objects-and-measurement-model.md) | Data objects, measurement model and reproducible clock | review | p0 | CTRL-01-02, RK-01-02 |
| [CTRL-01-05](features/CTRL-01-05-deterministic-loop-and-replay.md) | Deterministic simulation loop and replay | planned | p0 | CTRL-01-04 |
| [CTRL-01-06](features/CTRL-01-06-control-metrics.md) | Control quality metrics and limit violations | planned | p0 | CTRL-01-05 |
| [CTRL-01-07](features/CTRL-01-07-coupled-tank-plants.md) | Nonlinear tank plants | planned | p1 | CTRL-01-05, CTRL-03-02 |
| [CTRL-01-08](features/CTRL-01-08-laboratory-plants.md) | Motor, thermal and unstable plants | planned | p2 | CTRL-01-07 |
| [CTRL-01-09](features/CTRL-01-09-battery-and-building-plants.md) | Battery, chemical process and building plants | planned | p2 | CTRL-01-06, CTRL-01-07 |

## [CTRL-02](epics/CTRL-02-algorithms-and-tuning.md) Algorithm families and tuning

Compare classical, optimising, robust, adaptive, nonlinear and learned controllers on the same plant with the same information and a documented tuning cost.

| Feature | Title | Status | Priority | Depends on |
|---|---|---|---|---|
| [CTRL-02-01](features/CTRL-02-01-pi-antiwindup-reference.md) | Loader, data manifest and reference strategy pi_antiwindup | planned | p0 | CTRL-01-05, RK-01-06 |
| [CTRL-02-02](features/CTRL-02-02-pid-family-and-classic-structures.md) | PID family and classic control structures | planned | p1 | CTRL-02-01 |
| [CTRL-02-03](features/CTRL-02-03-state-feedback-lqr-lqg.md) | State feedback, LQR and LQG | planned | p1 | CTRL-02-01, CTRL-04-01, CTRL-02-04 |
| [CTRL-02-04](features/CTRL-02-04-constrained-mpc.md) | Constrained MPC with solver budget and fallback | planned | p0 | CTRL-02-01 |
| [CTRL-02-05](features/CTRL-02-05-paired-comparison-pilot.md) | Paired pilot study of PI and MPC | planned | p0 | CTRL-02-04, CTRL-01-06, RK-02-04 |
| [CTRL-02-06](features/CTRL-02-06-tuning-study.md) | Tuning methods under equal budgets | planned | p1 | CTRL-02-05 |
| [CTRL-02-07](features/CTRL-02-07-robust-control.md) | Robust control laboratory | planned | p2 | CTRL-02-04 |
| [CTRL-02-08](features/CTRL-02-08-adaptive-control.md) | Adaptive control laboratory | planned | p2 | CTRL-02-04, CTRL-03-02 |
| [CTRL-02-09](features/CTRL-02-09-nonlinear-control.md) | Nonlinear control methods | planned | p2 | CTRL-01-07, CTRL-02-04 |
| [CTRL-02-10](features/CTRL-02-10-advanced-mpc.md) | Nonlinear, economic and distributed MPC | planned | p2 | CTRL-01-07, CTRL-02-04 |
| [CTRL-02-11](features/CTRL-02-11-learned-controllers.md) | Learned and fuzzy controllers | idea | p3 | CTRL-02-05 |
| [CTRL-02-12](features/CTRL-02-12-generated-controller-configurations.md) | Study of generated controller configurations | idea | p3 | CTRL-02-06 |
| [CTRL-02-13](features/CTRL-02-13-confirmatory-statistics.md) | Confirmatory statistics of controller studies | planned | p2 | CTRL-02-05, RK-02-04 |

## [CTRL-03](epics/CTRL-03-identification-and-discovery.md) System identification and physics discovery

Estimate models from input and output data and judge them on unseen trials, both open loop and closed loop.

| Feature | Title | Status | Priority | Depends on |
|---|---|---|---|---|
| [CTRL-03-01](features/CTRL-03-01-trial-data-and-splits.md) | Trial data analysis and splits by trial | planned | p1 | CTRL-01-05 |
| [CTRL-03-02](features/CTRL-03-02-linear-identification.md) | Linear identification references | planned | p1 | CTRL-03-01 |
| [CTRL-03-03](features/CTRL-03-03-model-evaluation.md) | Rollout, extrapolation and closed-loop evaluation | planned | p1 | CTRL-03-02 |
| [CTRL-03-04](features/CTRL-03-04-nonlinear-identification.md) | Nonlinear identification | planned | p2 | CTRL-03-03 |
| [CTRL-03-05](features/CTRL-03-05-interpretable-and-neural-models.md) | Sparse, symbolic and neural models | planned | p2 | CTRL-03-03 |
| [CTRL-03-06](features/CTRL-03-06-external-identification-benchmarks.md) | External identification benchmarks | planned | p2 | CTRL-03-03 |

## [CTRL-04](epics/CTRL-04-sensor-fusion-and-fault-tolerance.md) Sensor fusion and fault-tolerant control

Estimate states from noisy and delayed measurements, detect faults and compare passive and reconfigured control.

| Feature | Title | Status | Priority | Depends on |
|---|---|---|---|---|
| [CTRL-04-01](features/CTRL-04-01-complementary-and-kalman-filter.md) | Complementary filter and linear Kalman filter | planned | p1 | CTRL-01-05 |
| [CTRL-04-02](features/CTRL-04-02-advanced-estimators.md) | Nonlinear and advanced estimators | planned | p2 | CTRL-01-07, CTRL-04-01 |
| [CTRL-04-03](features/CTRL-04-03-fault-model-and-residuals.md) | Fault model, observer residuals and sensor faults | planned | p1 | CTRL-04-01 |
| [CTRL-04-04](features/CTRL-04-04-diagnosis-methods.md) | Diagnosis methods and external diagnosis data | planned | p2 | CTRL-04-03 |
| [CTRL-04-05](features/CTRL-04-05-fault-tolerant-control.md) | Fault state machine and fault-tolerant control | planned | p1 | CTRL-04-03, CTRL-05-01 |
| [CTRL-04-06](features/CTRL-04-06-multi-sensor-robotics.md) | Multi-sensor fusion for civil laboratory robotics | idea | p3 | CTRL-04-02 |
| [CTRL-04-07](features/CTRL-04-07-calibration-and-uncertainty.md) | Calibration and uncertainty of probabilistic outputs | planned | p2 | CTRL-02-05, CTRL-04-04 |

## [CTRL-05](epics/CTRL-05-safety-and-embedded.md) Safety monitor and embedded controllers

Guard an experimental controller with an independent monitor and a conservative fallback, and port the core to C++20 with measured timing.

| Feature | Title | Status | Priority | Depends on |
|---|---|---|---|---|
| [CTRL-05-01](features/CTRL-05-01-simplex-safety-monitor.md) | Simplex monitor and fallback controller | planned | p1 | CTRL-02-01 |
| [CTRL-05-02](features/CTRL-05-02-temporal-requirements.md) | Temporal requirements with RTAMT | planned | p1 | CTRL-05-01 |
| [CTRL-05-03](features/CTRL-05-03-cpp-core-and-bindings.md) | C++20 controller core with Python bindings | planned | p1 | CTRL-02-01, CTRL-05-01 |
| [CTRL-05-04](features/CTRL-05-04-timing-and-numeric-formats.md) | Timing tests and numeric formats | planned | p1 | CTRL-05-03 |
| [CTRL-05-05](features/CTRL-05-05-formal-analysis.md) | Lyapunov, barrier and reachability analysis | planned | p2 | CTRL-05-02 |
| [CTRL-05-06](features/CTRL-05-06-laboratory-hardware.md) | Optional laboratory hardware with independent shutdown | idea | p3 | CTRL-05-04 |

## [CTRL-06](epics/CTRL-06-exchange-and-integration.md) Trace export and integration with other repositories

Exchange versioned traces and findings with other repositories without sharing a checkout.

| Feature | Title | Status | Priority | Depends on |
|---|---|---|---|---|
| [CTRL-06-01](features/CTRL-06-01-e01-trace-export-and-import.md) | Export and import of episode E01 | planned | p0 | CTRL-01-05, RK-01-06 |
| [CTRL-06-02](features/CTRL-06-02-artifact-import-check.md) | Quarantine and verification of imported artifacts | planned | p1 | CTRL-06-01, RK-01-05 |
| [CTRL-06-03](features/CTRL-06-03-fmi-co-simulation.md) | Optional FMI co-simulation adapter | planned | p2 | CTRL-01-07 |
| [CTRL-06-04](features/CTRL-06-04-digitaltwinrl-integration.md) | Integration check against DigitalTwinRL | planned | p2 | CTRL-02-04, CTRL-06-01, DT-01-04 |
| [CTRL-06-05](features/CTRL-06-05-transfer-proposals.md) | Transfer proposals between repositories | planned | p2 | CTRL-06-02 |

## [CTRL-07](epics/CTRL-07-platform-and-delivery.md) Interfaces, delivery and operations

Make the laboratory installable, checkable, operable and presentable.

| Feature | Title | Status | Priority | Depends on |
|---|---|---|---|---|
| [CTRL-07-01](features/CTRL-07-01-continuous-integration.md) | Continuous integration for Windows and Linux | done | p0 | CTRL-01-01 |
| [CTRL-07-02](features/CTRL-07-02-run-persistence.md) | Persistence of runs and predictions | planned | p1 | CTRL-02-01, RK-01-05 |
| [CTRL-07-03](features/CTRL-07-03-command-line.md) | Command line for studies | planned | p1 | CTRL-02-05, RK-02-06 |
| [CTRL-07-04](features/CTRL-07-04-http-api-and-mcp.md) | HTTP API and read-only MCP tools | planned | p2 | CTRL-07-03 |
| [CTRL-07-05](features/CTRL-07-05-dashboard.md) | React dashboard and figures | planned | p2 | CTRL-07-04 |
| [CTRL-07-06](features/CTRL-07-06-security-controls.md) | Controls from the threat model | planned | p1 | CTRL-06-02 |
| [CTRL-07-07](features/CTRL-07-07-observability-and-recovery.md) | Tracing, metrics and recovery exercise | planned | p2 | CTRL-07-02 |
| [CTRL-07-08](features/CTRL-07-08-release-and-report.md) | Release process and first release report | planned | p1 | CTRL-02-05, CTRL-06-01, CTRL-07-01 |
| [CTRL-07-09](features/CTRL-07-09-method-register-and-updates.md) | Method register and monthly source review | planned | p2 | CTRL-02-05 |
| [CTRL-07-10](features/CTRL-07-10-benchmark-suites.md) | Benchmark suites and sealed tests | planned | p1 | CTRL-02-05, CTRL-07-01 |
| [CTRL-07-11](features/CTRL-07-11-port-contracts.md) | Port contracts with fake and real adapters | planned | p1 | CTRL-02-01, CTRL-06-02 |
| [CTRL-07-12](features/CTRL-07-12-shadow-mode.md) | Shadow mode for candidate strategies | planned | p2 | CTRL-02-05, CTRL-07-02 |
| [CTRL-07-13](features/CTRL-07-13-single-gpu-profile.md) | Single GPU profile | planned | p2 | CTRL-02-05, RK-02-05 |
| [CTRL-07-14](features/CTRL-07-14-team-profile.md) | Team profile for parallel studies | idea | p3 | CTRL-07-02, CTRL-07-04 |

## Dependencies on other repositories

| Feature | Repository | Title |
|---|---|---|
| [RK-01-02](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-01-02-identity-and-digest.md) | ResearchKit | Identifiers, time values and canonical digests |
| [RK-01-05](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-01-05-prediction-evidence-score-review.md) | ResearchKit | Prediction, Evidence, Score, Artifact and Review |
| [RK-01-06](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-01-06-schema-export-and-compatibility.md) | ResearchKit | Schema export with valid, invalid and older examples |
| [RK-02-04](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-02-04-paired-statistics.md) | ResearchKit | Paired group statistics |
| [RK-02-05](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-02-05-resource-protocol.md) | ResearchKit | Resource and latency protocol |
| [RK-02-06](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-02-06-cli.md) | ResearchKit | Command line for validate, run and compare |
| [DT-01-04](https://github.com/BenBotsch/DigitalTwinRL/blob/develop/docs/planning/features/DT-01-04-replay-and-scenarios.md) | DigitalTwinRL | Scenario format, deterministic reset and replay |
