# Cooperation between repositories

## Responsibilities

Three public applications stay independent. Their names are planning decisions. Every demo runs locally with its own synthetic fixtures and without access to another private project. The shared libraries discussed for the portfolio need not be published for the first working state. The table records the plan of the guide and does not state that these repositories exist.

| Responsible | Lead | Handover to other projects |
|---|---|---|
| DefenceLab | SatelliteHealthAI, SpaceSafetyLab, InfrastructureResilience, RescueVision, DisasterIntelligence, MaritimeSafetyLab, ResilientLogistics, EmergencyResourceAI, EquipmentHealthAI, StructuralHealthAI | Aggregated events, measurement quality reports, checked simulation scenarios |
| ControlSystemsLab | Classical and modern control, RobustControlLab, AdaptiveControlLab, FaultTolerantControl, SensorFusionLab, SystemIdentificationLab, PhysicsDiscoveryLab, EmbeddedControlLab, ProcessControlAI | Models, reference trajectories, timing measurements, controller contracts |
| CyberSecurityLab | Defensive protocol analysis, software supply chain, evidence catalogue, incident handling and recovery | Normalised technical events, provenance records, test reports |
| SafeAutonomyLab and CyberPhysicalSafety | Control checks physical limits, cyber checks traceability of events, defence assesses supply | No automatic commands between the three areas |
| MissionSoftwareLab and CommunicationReliability | Defence handles availability, control simulates delays, cyber checks release integrity | Common failure catalogue and technical state changes |
| MultiAgentCoordination and HumanMachineTeaming | Defence for simulated rescue resources, control for coordinated laboratory control, cyber for human approval | Standardised decision and review events |
| ReliabilityEngineeringLab | Common statistical routines, domain definitions stay local | Downtime, recovery time, intervals and denominators |

## Shared repositories

In the first stage contracts, JSON examples and a minimal reference adapter live in the first project that uses them. Others consume a checked schema artifact or a versioned wheel. Source code is never copied as a whole. Earlier names from the planning conversation denote modules or planned integrations here. In the second stage shared parts move out after the second real use. One place stays responsible per package and every consumer may contribute.

| Shared repository | Package boundary | Responsibility and review |
|---|---|---|
| [ResearchKit](https://github.com/BenBotsch/ResearchKit) | `contracts`, `bench`, `testkit`, `artifacts`, `uncertainty`, optional `evidence` and `retrieval` | Domains deliver contract tests. No knowledge about satellites, incidents or actuators |
| DynamicsKit, planned | C++20 core, integrators, state space models, filters, pybind11 bindings, optional FMI adapters | Control maintains the numerics. Defence checks replay. Cyber uses trace formats only unless dynamics are needed |
| [FigureKit](https://github.com/BenBotsch/FigureKit) | Scientific output styles | Referenced as a package, plot logic is not copied |
| [UniversalProjectTemplate](https://github.com/BenBotsch/UniversalProjectTemplate) and [AgenticEngineeringTemplate](https://github.com/BenBotsch/AgenticEngineeringTemplate) | Project start, issue and review templates, agent rules | Generated files are checked by diff. Shared CI is delivered as reusable workflows |
| [MLOpsTemplate](https://github.com/BenBotsch/MLOpsTemplate) and [PredictiveMaintenanceMLOps](https://github.com/BenBotsch/PredictiveMaintenanceMLOps) | References for tracking, promotion and drift | Only checked generic parts are released as a library |
| [DockerPlayground](https://github.com/BenBotsch/DockerPlayground) and [ConanPlayground](https://github.com/BenBotsch/ConanPlayground) | Portable native toolchains | CMake presets, Conan profiles and reproducible build patterns |

These repositories are candidates for integration and no concrete package API is promised. `bb-research-contracts` and further names were examples in the guide whose availability has to be checked before a release.

```mermaid
flowchart TD
    A["ResearchKit releases"] --> C["ControlSystemsLab"]
    A --> D["DefenceLab"]
    A --> S["CyberSecurityLab"]
    B["DynamicsKit releases"] --> C
    B --> D
    C --> R["Approved artifact catalogue"]
    D --> R
    S --> R
    R --> V["Local import check and replay"]
    V --> P["Change proposal with measurements"]
```

Arrows show delivery paths. A laboratory imports public package interfaces only. The catalogue is a versioned manifest in a release and no central online service. Every laboratory may read artifacts of every other one, and runtime dependencies stay free of cycles.

## Loading a component of another repository

1. **Source code.** A public Python API is delivered as a wheel and C++ as a versioned Conan package with a CMake target. The Python project states the package source, freezes versions in the lockfile and installs in a fresh environment on Windows and Linux. A workspace override is used during local development only. See [uv workspaces](https://docs.astral.sh/uv/concepts/workspaces/) and [index settings](https://docs.astral.sh/uv/reference/settings/).
2. **Results.** A version manifest names source repository, commit, release, media type, schema, hash, rights class and parents. The target loads it into quarantine first and uses approved sources and local folders only. Size, checksum, publisher, format, usage right, permitted time and split are checked before import. A hash alone does not prove origin.
3. **Plugins.** Plugins installed through [PyPA entry points](https://packaging.python.org/en/latest/specifications/entry-points/) are loaded only after a match with the approved catalogue. No Python module is imported from a data manifest. ONNX, FMUs and native packages count as potentially executable and start isolated after a check.
4. **CI.** [Reusable GitHub workflows](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows) are referenced through `workflow_call` with typed inputs and a checked full commit SHA. Secrets are not inherited wholesale. The consumer checks out its own files. Shared helpers are installed as a checked package.
5. **Documentation.** A public repository links the release download, a DOI if there is one, the licence, `CITATION.cff`, the model card and a reference back in the consumer. Markdown links serve reading and immutable IDs serve execution.

The guide gives this package reference as an example for the time after publication. The version range is fictitious.

```toml
[project]
name = "controlsystemslab"
version = "0.1.0"
requires-python = ">=3.12,<3.14"
dependencies = ["bb-research-contracts>=1.0,<2", "bb-research-bench>=1.0,<2"]
```

```powershell
# After the lockfile of the consumer is approved
uv sync --locked
uv run --locked python -m pytest -q
```

Versions below 1.0 are limited to supported minor versions. An old consumer reads a new major schema only through a checked migration adapter. An unknown required field or an incompatible unit blocks the import. An offline installation needs a checked local set of wheels for the platform.

## Shared scenario E01

A synthetic battery storage supplies a simulated auxiliary station. One measurement arrives late. The same episode shows control, supply and telemetry quality without a real grid or personal data. Times are UTC and the interval includes its start and excludes its end. [trace-e01.json](../../examples/trace-e01.json) is a single table row and no confirmed release. A full run also needs the manifest, the further events and the time axis.

Control must not use the late measurement at 00:30. Defence computes 0.25 kWh unserved demand for this quarter hour afterwards. Cyber determines a transmission delay of 120 seconds. No security cause follows from this finding alone.

```mermaid
sequenceDiagram
    participant C as Control
    participant K as Catalogue
    participant D as Defence
    participant S as Cyber
    C->>K: Versioned simulation E01
    D->>K: Request checked trace
    K-->>D: Data and provenance
    S->>K: Request technical metadata only
    K-->>S: Redacted event stream
    D->>K: Supply evaluation
    S->>K: Data quality report
    C->>K: Regression test as candidate
```

## Learning from each other

A consumer that finds a new error creates a minimal reproducible case. Local development may use it at once. An anonymised or newly synthesised example enters the shared test kit only after domain approval. A published case becomes a regression test and stays excluded from untouched holdouts. [transfer-proposal.yaml](../../examples/transfer-proposal.yaml) shows the form.

Transfer has three stages, first test cases and findings, then reusable algorithms, last model weights. A model transfer compares A without pretraining, B with external and C with local pretraining on the same target sample. With different training effort both total and marginal effort are stated. The transfer gain is $G=M_B-M_A$ for a metric to be maximised and $G=C_A-C_B$ for costs. Negative transfer is reported. With different sensor types or log formats feature extraction and test protocol are preferred over weights. Weights, labels and decisions are never adopted automatically.

A shared change starts as an issue in the consumer with the label `scope:shared`, the owner of the contract, affected consumer versions, the smallest fixture and a proposed migration. The upstream pull request builds a pre-release package. A matrix tests old and new interfaces on all three mini suites. Then follow changelog, versioned release and one update pull request with lockfile per consumer. A regression is rolled back with commit and lockfile. Work by one person documents a separate review of the artifacts. A second AI is no independent domain reviewer.

## Local import test

[check_artifact.py](../../examples/check_artifact.py) shows the receiving side with a tiny artificial artifact. In a real build the expected values come from a separately verified approval. The expected hash is never taken from the same unverified source as the payload. The test checks the envelope. The domain adapter then validates the whole payload including units, time windows and parents. It checks neither a signature nor the real identity of the producer. A build therefore verifies a trusted proof of origin first and only then resolves the approved component for the local run.
