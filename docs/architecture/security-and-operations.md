# Operations and security

## Profiles

| Profile | Parts | Purpose |
|---|---|---|
| Local CPU | Python 3.12, uv, JSONL or SQLite, small fixtures, pytest | Every demo without external services |
| Single GPU | PyTorch, optional llama.cpp or Ollama, model cache, local measurement | Research on the existing 8 GB card |
| Team | FastAPI, PostgreSQL, artifact store, MLflow, OpenTelemetry, React | Parallel studies with roles |
| Scaling on demand | Isolated workers, queue, object storage, Prometheus and Grafana, later Kubernetes | Independent compute or trust boundaries |

The existing Quadro RTX 4000 and RTX 3050 are profiled one by one, and their memory is not planned as shared. Start with CPU baselines, small embeddings, 4B quantisation, short context and batch size one. Weights, KV cache, activations and drivers need memory together. No variant is promised to run on 8 GB. Small 2D datasets, frozen encoders, LoRA or QLoRA and gradient accumulation come first, larger diffusion and video runs are optional. An out-of-memory error stays visible in the result as a resource failure.

## Windows and Linux

Use pathlib, UTF-8, UTC and path resolution through configuration. WSL2 data with many small files stays in the Linux file system. CPU contract tests run on Windows and Ubuntu. GPU performance is compared only within a fixed machine class. The controller core in C++20 with CMake and Conan is a fixed part of the plan. ONNX is used only when an inference need is shown. A native port compares preprocessing, input and output tensors with a documented tolerance.

## Threat model

| Risk | Control | Evidence |
|---|---|---|
| Data leaks through traces | Field allowlist, no raw prompts, personal objects or media in telemetry | Artificial markers never appear in logs and reports |
| Instructions inside sources | Sources are data, separate system rules, no tool rights in the extractor | A document with a foreign instruction changes no permission |
| Unsafe model artifacts | Versioned permitted sources, hash and origin checked, Safetensors preferred, no uncontrolled code execution | A damaged download ends the import before the model starts |
| Package confusion | Unique package source, lockfile, approved wheels, dependency check | An unknown supplier is rejected |
| Foreign media and archives | Isolated decoder, no network rights, limits for size, paths, resolution and compute time | A broken file leads to a controlled error |
| Access to foreign cases | Authorisation per object and request, separate stores, minimal rights | A second test identity cannot read case or artifact |
| Double execution | Unique key, atomic commit, idempotent consumer | Repeated delivery leaves one final result |
| Poisoned cache | Key contains schema, data, rights scope, model, code and parameters | A role change or new model forces a separate entry |
| Test data in training | Isolated test volume, hash and group check, access in the scorer only | A deliberately overlapping ID blocks the run |
| Faulty approval | Review with artifact digest, audit event, immutable release | A change requires a new approval |

The data classes `public`, `synthetic-reviewed`, `restricted` and `sensitive` are set explicitly. Data of unknown origin stays blocked. Sensitive processing is disabled by default. Real applications first need data minimisation, a legal basis, a deletion concept, permissions, retention, deletion of backups and if required a data protection impact assessment. A pseudonymised dataset can still be personal data. Deletable content is separated from immutable technical events. A durable audit log holds no identifying values.

## CI and CD with few minutes

1. **Pull request.** Select affected packages and the suites of dependent consumers. Formatting, lint, types, schema and import boundaries first, then unit and property tests. Shared contracts always run the mini suites of all registered consumers. No GPU, no real cases, no external model calls.
2. **Merge.** Build wheels, install them in a fresh environment, test CLI and API, build a Docker image where relevant, create an SBOM and check dependencies. A separate job shows that no local workspace import hides a missing wheel.
3. **Scheduled development run.** A controlled runner starts benchmarks with approved development data when inputs or components changed. Unchanged expensive features come from validated caches. Unreviewed external pull requests never run on private runners.
4. **Release.** A manual start for protected holdouts, result review, artifact attestation, changelog and reproducible report generation. Confidential files are never pushed automatically. Cost and run time are limited.
5. **After a release.** Test the rollback to the previous artifact version. Changed sources and software states are new candidates. A scheduled update opens a reviewable change proposal when needed.

[GitHub recommends pinning actions to full commit SHAs](https://docs.github.com/en/actions/reference/security/secure-use). The default permission is `contents: read`, and write and OIDC rights exist only in release jobs that need them. Reusable workflows are referenced immutably too. The repositories hold no long-lived publishing tokens. [MLflow dataset tracking](https://mlflow.org/docs/latest/dataset) records the dataset reference, while the canonical manifests stay in the portable format.

## Observability and recovery

A trace spans `resolve`, `load`, `preprocess`, `infer`, `score` and `publish`. Its attributes are run ID, component ID, duration, size class and error code, and span names hold no case text. Prometheus metrics cover queue length, attempts, error rates, resources and latency without case IDs as labels. The UI distinguishes data errors, model errors, policy stops and infrastructure errors.

Only transient network errors are retried, with bounded backoff and jitter. Invalid input and forbidden operations end at once. An unavailable model is never replaced silently in a running benchmark, and an explicit fallback is a variant of its own. Recovery is tested monthly with a mini study from data manifest and artifact archive.
