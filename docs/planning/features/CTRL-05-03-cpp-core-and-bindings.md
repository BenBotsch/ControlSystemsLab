---
id: CTRL-05-03
title: "C++20 controller core with Python bindings"
epic: CTRL-05
status: planned
priority: p1
owner: unassigned
depends_on: [CTRL-02-01, CTRL-05-01]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-05-03 C++20 controller core with Python bindings

Epic [CTRL-05](../epics/CTRL-05-safety-and-embedded.md) Safety monitor and embedded controllers

## Goal

Port the controller interface to C++20 and keep it equal to the Python version.

## Scope

- Eigen with fixed dimensions, CMake, Conan 2, GoogleTest and pybind11
- Interface with `reset` and `step` returning the status ok, invalid_input, deadline or infeasible
- Hot path without heap allocation, file access or blocking logs
- Safety monitor and fallback action on the C++ core
- Versioned Conan package with a CMake target

## Not in scope

Zephyr, FreeRTOS or PlatformIO before a target device is fixed.

## Acceptance

- [ ] Python and C++ pass the same reference vectors within absolute and relative tolerances chosen by scale
- [ ] An output buffer is not used unchecked after an error status
- [ ] The monitor and the fallback action pass their tests on the C++ core
- [ ] The hot path allocates no heap memory
- [ ] A consumer builds against the versioned package through its CMake target

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `reference_vectors_match`
- `error_status_keeps_output_safe`
- `monitor_and_fallback_on_cpp_core`
- `hot_path_no_allocation`
- `package_consumer_builds`

## Expected artifacts

- `cpp/include/`, `cpp/src/`, `bindings/`
- `CMakeLists.txt`, `conanfile.py`

## Depends on

- [CTRL-02-01](CTRL-02-01-pi-antiwindup-reference.md) Loader, data manifest and reference strategy pi_antiwindup
- [CTRL-05-01](CTRL-05-01-simplex-safety-monitor.md) Simplex monitor and fallback controller

## Source

Chapter 1 section CTRL-05 and chapter 2 target structure. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Completed after a second comparison with the guide.
