# ADR-006 ResearchKit from a pinned commit

Status: proposed

Date: 2026-12-31

## Context

CTRL-01-04 needs the identifiers, timestamps, quantities and digests of `bb-research-contracts`. The range `>=1.0,<2` from the guide cannot be resolved. ResearchKit has the tag v0.1.0, no release with wheels and further changes under the version 0.2.0.dev0. The tag contains everything that RK-01-02 delivers. The package needs only the standard library.

## Decision

- The package metadata refer to the contracts package by the full commit of the tag, `fefd33e4a411965eb648210c4e1bd97314015461` for v0.1.0. A tag can be moved and a commit cannot.
- The domain may import `bb_contracts`. The import boundary test gets this one additional name.
- CTRL-01-04 uses v0.1.0. A later feature that needs the schemas or result records moves the reference to a newer tag in its own change.
- The reference is replaced by a version range as soon as ResearchKit publishes wheels.

## Alternatives

| Alternative | Reason against it |
|---|---|
| Version range in the metadata and the Git address only in `tool.uv.sources` | The built wheel names a package without its source. An installation outside the project looks for the name in the public index, where it may be missing or belong to somebody else |
| Wait for published wheels | This matches ADR-001 of ResearchKit best, but it blocks CTRL-01-04 until a release that only the maintainer can approve |
| Copy the needed types | A second implementation would duplicate ResearchKit, which open point 8 excludes |

## Consequences

An installation needs Git and access to GitHub, and it builds the contracts package from source. This deviates from the plan of ResearchKit that laboratories install released wheels. The public package index does not accept a package with such a reference, so ControlSystemsLab cannot be published there before the reference is replaced. Hatchling needs the setting `allow-direct-references`.

`pip-audit` stops at a Git dependency because it has no hash. The export in the CI job `dependencies` therefore leaves the package out with `--no-emit-package bb-research-contracts`, and the package is not audited. It has no dependencies of its own and still appears in the SBOM.

## Evidence

The decision was tried on 31 December 2026 on Windows 11 with Python 3.12 and uv 0.11.28 in a temporary copy of commit `4bb6760`. The lockfile was resolved, 133 tests, the wheel installation test and mypy succeeded, and the SBOM named the package with its commit. `pip-audit` failed with the present export and accepted the input without the package in a dry run. Linux has not been tried.

## Origin

The maintainer asked for this proposal on 31 December 2026 and has not accepted it yet.
