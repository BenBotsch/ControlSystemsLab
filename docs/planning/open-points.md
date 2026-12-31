# Open points

Findings from deriving the plan out of the guide on 31 December 2026. The maintainer decides them.

| No. | Finding | Handling until decided |
|---|---|---|
| 1 | The C++ sketch writes the destructor as a backtick followed by `Controller()`, which does not compile | [overview.md](../architecture/overview.md) uses `~Controller()`, the archived guide stays unchanged |
| 2 | The package example requires `bb-research-contracts>=1.0,<2`. ResearchKit has the tag v0.1.0 and development versions 0.2.0.dev0, so this range cannot be resolved today | The range is marked as fictitious. CTRL-01-01 takes no ResearchKit dependency |
| 3 | ProcessControlAI appears in the responsibility table and is not described anywhere else | No feature, only noted in CTRL-02-10 |
| 4 | CTRL-06 appears in the epic table and has no section of its own | Its features were derived from the epic table, chapter 3 and pull request 4 |
| 5 | Interfaces, delivery and operations belong to no epic of the guide | They are collected in CTRL-07, which was added here |
| 6 | DefenceLab, CyberSecurityLab and DynamicsKit are planned names | Features do not depend on them |
| 7 | No address in the guide has been checked | [register.md](../research/register.md) marks every entry as unreviewed |
