# Open points

Findings from deriving the plan out of the guide on 31 December 2026. The maintainer decides them. A decided point states the date of the decision.

| No. | Finding | Handling or decision |
|---|---|---|
| 1 | The C++ sketch writes the destructor as a backtick followed by `Controller()`, which does not compile | [overview.md](../architecture/overview.md) uses `~Controller()`, the archived guide stays unchanged |
| 2 | The package example requires `bb-research-contracts>=1.0,<2`. ResearchKit has the tag v0.1.0 and development versions 0.2.0.dev0, so this range cannot be resolved today | The range is marked as fictitious. CTRL-01-01 takes no ResearchKit dependency. [ADR-006](../adr/ADR-006-researchkit-dependency.md) pins the commit of v0.1.0 until ResearchKit publishes wheels. Decided on 31 December 2026 |
| 3 | ProcessControlAI appears in the responsibility table and is not described anywhere else | No feature, only noted in CTRL-02-10 |
| 4 | CTRL-06 appears in the epic table and has no section of its own | Its features were derived from the epic table, chapter 3 and pull request 4 |
| 5 | Interfaces, delivery and operations belong to no epic of the guide | They are collected in CTRL-07, which was added here |
| 6 | DefenceLab, CyberSecurityLab and DynamicsKit are planned names | Features do not depend on them |
| 7 | No address in the guide has been checked | [register.md](../research/register.md) marks every entry as unreviewed |
| 8 | Chapter 3 says that shared libraries need not be published for the first working state and that contracts start in the first user project. CTRL-01-04, CTRL-02-01, CTRL-02-05 and CTRL-06-01 depend on ResearchKit instead | Decided on 31 December 2026. The dependencies stay, because a second implementation would duplicate ResearchKit. CTRL-01-01 to CTRL-01-03 need nothing from it. The version range of point 2 is still open |
| 9 | Chapter 6 limits C++20, CMake, Conan and ONNX to a shown inference need. Chapter 1 and the epic table plan a C++ core for CTRL-05 without that condition | Decided on 31 December 2026. The C++ core is a fixed part of the plan because fault-tolerant C++ controllers are a goal of the laboratory. The condition of a shown need applies to ONNX inference only |
| 10 | The plant table tests "Drehsinn", translated as sense of rotation. It may mean the direction of action of the controller | Decided on 31 December 2026. It means the direction of action of the controller, direct or reverse. CTRL-02-02 tests that the sign of the actuator value fits the plant |
| 11 | CTRL-07-01 requires that a change of a shared contract runs the mini suites of all registered consumers. This repository has neither a shared contract nor a registered consumer | Decided on 31 December 2026. The criterion, its scope and its test moved to CTRL-06-01, which exports the first trace for other laboratories |
