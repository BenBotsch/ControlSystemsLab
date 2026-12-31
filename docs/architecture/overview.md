# Architecture

ControlSystemsLab starts as a modular monolith with a CLI in one process. The domain knows neither FastAPI nor external model providers. Separate workers are justified only by GPU load, failing decoders or special data rights. Untrusted media are processed in an isolated process from the start.

## Target structure

A folder is created by the feature that fills it.

```text
ControlSystemsLab/
  apps/{cli/,api/,web/}
  src/controlsystemslab/
    domain/{plants/,identification/,observers/,controllers/,monitor/,simulation/}
    application/{run_study.py,import_trace.py,compare.py,submit_review.py}
    ports/{clock.py,store.py,strategy.py,scorer.py}
    adapters/
    bootstrap/
  cpp/{include/,src/}
  bindings/
  protocols/primary/v1/{protocol.yaml,metrics.yaml,splits.json}
  data/{manifests/,fixtures/}
  research/{papers/,hypotheses/,ablations/,findings/}
  tests/{unit/,contracts/,integration/,regression/,e2e/}
  reports/{figures/,tables/,limitations.md}
  docs/{architecture/,adr/,examples/,backlog/}
  .github/workflows/{ci.yml,benchmark.yml,release.yml}
  pyproject.toml  uv.lock  CMakeLists.txt  conanfile.py  README.md  AGENTS.md  SECURITY.md
  DATA_CARD.md  MODEL_CARD.md  CITATION.cff  LICENSE
```

The guide names `docs/examples/` and `docs/backlog/`. This repository keeps the backlog in `docs/planning/` and the examples in `examples/`, as the sibling repositories do.

Adapter candidates are python-control, CasADi, acados, FMI and pybind11. None of them is a mandatory shared dependency. The numerical comparison tests run on their own.

## Dependencies

```mermaid
flowchart TD
    U["CLI and React"] --> A["Use cases"]
    A --> F["Domain rules"]
    A --> P["Ports"]
    I["Replaceable adapters"] --> P
    B["Composition root"] --> I
    B --> A
    R["Benchmark runner"] --> A
    R --> S["Separate scorer"]
```

Arrows show dependencies. The composition root binds a concrete implementation after it has checked the configuration. Strategy, scorer and loader are versioned separately. The dashboard calls the same use cases as the CLI.

## Control loop

```mermaid
flowchart TD
    A["Scenario with reproducible clock"] --> P["Plant"]
    P --> M["Measurement model and delay"]
    M --> E["Observer"]
    E --> C["Controller"]
    C --> L["Limits and fallback"]
    L --> P
    P --> B["Reference state in the scorer only"]
    L --> B
    M --> B
```

A plant implements a continuous derivative or a discrete step.

## Design decisions

| Problem | Pattern | Implementation and acceptance test |
|---|---|---|
| Exchange a model or database | Ports and adapters, dependency inversion | The domain imports no vendor SDK. The same test runs with a fake and with the real adapter |
| Compare algorithms | Strategy | Configuration selects a registered strategy and all get the same inputs |
| Assemble objects | Composition root and factory | Only `bootstrap/` creates concrete clients. There is no globally editable registry |
| Repeat expensive steps | Pipeline with immutable intermediate products | After a parser change only dependent indices and outputs are recomputed |
| Domain case states | State machine | An invalid transition from draft to publication fails |
| Long jobs | Command and idempotent processing | A job delivered twice produces exactly one valid publication |
| Side effects of database writes | Transactional outbox for asynchronous operation | State and event share one transaction and the consumer deduplicates |
| External formats change | Anti-corruption layer | Telemetry, event logs and simulator formats are translated at the boundary |
| Metrics and limits | Decorator | Time and memory are measured without changing model code |
| Try new algorithms | Shadow mode and feature flag | A candidate writes its own results and does not affect reference decisions |

## Ports

| Port | Contract | Central invariant |
|---|---|---|
| ArtifactStore | stage, verify, publish, resolve | Objects are immutable and nothing is published on error |
| DatasetAdapter | inspect, normalize, groups, manifest | Units and time reference are explicit, unknown states are not zero |
| Strategy | fit, reset, predict or step | The model process has no access to test labels |
| Evaluator | validate_pairs, score, stratify | Missing cases and undefined metrics are visible |
| ProposalStore | submit, review, supersede | A changed artifact digest revokes the approval |
| Clock | now, available_at, and advance for a loop | Replay and real time are strictly separated |

CLI, FastAPI and optional MCP tools call the same use cases. `POST /v1/runs` creates a job with an idempotency key, `GET /v1/runs/{id}` shows its state and `POST /v1/comparisons` refuses incompatible protocols with status 409. MCP is limited to reading and comparing at first. No agent parameter is a free shell command, URL or SQL statement.

## Controller core

Model test, software test and emulated processor come before optional laboratory hardware with independent shutdown. The stack is C++20, Eigen with fixed dimensions, CMake, Conan 2, GoogleTest and pybind11. Zephyr, FreeRTOS or PlatformIO follow only when a target device is fixed. The hot path has no heap allocation, file access or blocking log. Python stays outside the time-critical loop.

```cpp
#include <array>
#include <cstddef>
enum class Status { ok, invalid_input, deadline, infeasible };
template<std::size_t NX, std::size_t NU>
struct Controller {
    using X = std::array<double, NX>;
    using U = std::array<double, NU>;
    virtual ~Controller() = default;
    virtual void reset() noexcept = 0;
    virtual Status step(const X& state, const X& target,
                        double dt, U& requested) noexcept = 0;
};
```

This is a design of the interface. It has not been compiled. The guide writes the destructor with a backtick, which is corrected here. After an error status the output buffer is not used unchecked.

## User interface

The first view is a time-synchronous plot of set point, actual value, estimated state, residual and limits. The second view shows the step response, a Bode diagram for suitable linear models and the Pareto front. Model, controller and disturbance are chosen independently. React with TypeScript, an OpenAPI client, ECharts and [FigureKit](https://github.com/BenBotsch/FigureKit) are planned. A click on a metric opens cases, data state and failure reasons. Accessible tables complement the figures.
