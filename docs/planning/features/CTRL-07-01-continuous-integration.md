---
id: CTRL-07-01
title: "Continuous integration for Windows and Linux"
epic: CTRL-07
status: done
priority: p0
owner: unassigned
depends_on: [CTRL-01-01]
created_at: 2026-12-31
updated_at: 2027-01-01
---

# CTRL-07-01 Continuous integration for Windows and Linux

Epic [CTRL-07](../epics/CTRL-07-platform-and-delivery.md) Interfaces, delivery and operations

## Goal

Check every pull request quickly and without external services.

## Scope

- Formatting, lint, types, schema and import boundaries, then unit and property tests
- Built wheel installed in a fresh environment
- Actions pinned to full commit SHAs and `contents: read` by default
- SBOM and dependency check after a merge
- Selection of the affected packages and of the suites of dependent consumers
- After a merge CLI and API tests once both exist, and a Docker image where relevant
- Reusable workflows through `workflow_call` with fixed input types, a full commit SHA and no blanket secret inheritance. The consumer checks out its own files
- Write and OIDC rights only in release jobs that need them, and no long-lived publishing token

## Not in scope

GPU runs and real cases in pull requests. Unreviewed external pull requests on private runners.

## Acceptance

- [x] CI installs the built package on Windows and Ubuntu
- [x] A separate job proves that no local workspace import hides a missing wheel
- [x] The domain imports no vendor SDK
- [x] No workflow passes all secrets on to a reusable workflow

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `domain_import_boundary`
- `clean_wheel_install`

## Expected artifacts

- `.github/workflows/ci.yml`

## Depends on

- [CTRL-01-01](CTRL-01-01-package-and-cpu-reference-loop.md) Package scaffold and CPU reference loop

## Source

Chapter 6 CI/CD. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Completed after a second comparison with the guide.
- 2026-12-31: Implemented `.github/workflows/ci.yml`, which replaces `checks.yml`, and the tests in `tests/unit/` and `tests/integration/`. The status stays `in_progress` because the workflow has not run on GitHub yet and one criterion is open.
- 2026-12-31: The maintainer decided open point 11. The criterion on the suites of registered consumers, its scope and its test moved to CTRL-06-01. The status is `review` until the workflow has succeeded on GitHub.

### State of the acceptance criteria

| Criterion | State | Evidence |
|---|---|---|
| CI installs the built package on Windows and Ubuntu | Met | `test_clean_wheel_install` passed in the job `wheel` on both systems, see the CI run below |
| A separate job excludes local workspace imports | Met | The job `wheel` never installs the project and passed on both systems, see the CI run below. Locally `import controlsystemslab` fails in the same environment |
| The domain imports no vendor SDK | Met | `test_domain_import_boundary` |
| A shared contract runs the consumer suites | Moved | This repository has no shared contract and no registered consumer. The criterion belongs to [CTRL-06-01](CTRL-06-01-e01-trace-export-and-import.md) since the decision on [open point 11](../open-points.md) |
| No workflow passes on all secrets | Met | `test_workflows_follow_the_rules`, which also checks pinned actions and the default permission |

### Executed checks

The checks ran on Windows 11 with Python 3.12 and uv 0.11.28.

| Command | Result |
|---|---|
| `uv run --offline --locked pytest -q` | 37 passed, 1 deselected, 6 subtests passed |
| `uv run --locked pytest -q -m network` | 1 passed |
| `uv run --no-project --isolated --python 3.12 python -m unittest discover -s tests` | 10 tests passed without further packages |
| `uv run --locked ruff check .`, `ruff format --check .` and `mypy` | No findings |
| `uvx pip-audit@2.10.1 -r requirements.txt --disable-pip` with the exported lockfile | No known vulnerabilities |
| `uvx --from actionlint-py actionlint .github/workflows/ci.yml` | No findings |

### Negative findings

A wheel without the folder `plants` fails `test_clean_wheel_install`, and `import openai` in the domain fails `test_domain_import_boundary`. Both changes were reverted. The first version of the new tests lay directly in `tests/`, where `unittest discover` imports them and fails without pytest.

### Limits

The package has no runtime dependency, so the SBOM lists no component yet. The check of the workflows reads lines and does not parse YAML. A `permissions` block of a single job is not checked. The build backend is limited to a version range and is not part of the lockfile. The installed wheel, lint and types are checked with Python 3.12 only. Schema checks, property tests, CLI and API tests, a Docker image and reusable workflows join when their subject exists. A selection of affected packages is not needed for a single package.

### Definition of done

Results, data, models, baselines, migration and rights are not concerned because this feature publishes no result and changes no contract.

### CI run

- 2026-12-31: The [CI run 53047046568](https://github.com/BenBotsch/ControlSystemsLab/actions/runs/53047046568) on commit `254739f` succeeded and was started by the push. The built wheel was installed on `ubuntu-24.04` with Python 3.12.3 and on `windows-2025` with Python 3.12.10. The dependency check found no known vulnerability, and the SBOM with NumPy and SciPy was stored until 30 January 2027. uv marks the export of the SBOM as experimental. The status is `done`.
- 2027-01-01: The job `tests` also runs with Python 3.13, which the package permits. `test_every_permitted_python_is_tested` compares the matrix with `requires-python`. All tests passed locally on Windows 11 with Python 3.13.14. The changed workflow has not run on GitHub yet.
- 2027-01-01: The import test covers `ports`, `application` and `adapters` as well, and a new folder of the package needs a rule. The code followed the rules already. Six deliberate violations in copies of the source were detected.
- 2027-01-01: The [CI run 53057334416](https://github.com/BenBotsch/ControlSystemsLab/actions/runs/53057334416) on commit `661a8a9` succeeded. It was the first run with the changed workflow. 381 tests passed on `ubuntu-24.04` with Python 3.12.3 and 3.13.14 and on `windows-2025` with Python 3.12.10 and 3.13.17. The wheel was installed with Python 3.12 only, on both systems. The dependency check found no known vulnerability.
