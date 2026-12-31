# ADR-004 NumPy and SciPy in the domain

Status: accepted

Date: 2026-12-31

## Context

The exact discretisation of a linear plant needs a matrix exponential. The package had no runtime dependency, and the domain imports no vendor SDK.

## Decision

The package depends on NumPy and SciPy, and the domain may import both. They count as numerical foundation and not as vendor SDK. Every other third-party import in the domain is rejected by `tests/unit/test_import_boundaries.py`.

## Consequences

The project maintains no matrix exponential of its own. An installation needs two compiled packages. Their versions are fixed by the lockfile, and the last digits of a result can differ between versions and platforms.

## Origin

The maintainer chose NumPy and SciPy over NumPy alone on 31 December 2026.
