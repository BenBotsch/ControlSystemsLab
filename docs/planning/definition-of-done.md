# Definition of done

The guide states the following list without an exception, and a release meets all of it. A single feature is done when its own acceptance criteria are met and the points that concern it hold. A point that does not concern it is named with its reason in the history of the feature.

- [ ] A fresh clone starts a documented CPU demo without a private key.
- [ ] Code, model, data, split, environment and configuration are versioned.
- [ ] Baseline and candidate use the same permitted information.
- [ ] Negative cases, cancellation, memory limit and version errors are tested.
- [ ] The result is published with number of cases, spread, failures, hardware and limits, or it is marked as unmeasured.
- [ ] Source rights, model terms, data protection and the release of the example data are documented.
- [ ] CI installs the built package and checks Windows and Linux according to the support matrix.
- [ ] Migration and rollback to the last working version are traceable.
- [ ] English README, architecture diagram, short demo, data card, model card and CITATION.cff are up to date.

There is no model card yet, because no model exists. The first feature that trains or selects a model adds it.

## Instructions for coding agents

Load only the relevant epic, the existing decisions, the contract versions and the agent rules. Record a reproducible boundary case first. Implement in small steps and test affected consumers. Never adjust reference labels to improve a test result. Document changes of shared interfaces with migration and rollback. Deliver the result as a review proposal with a test log. Never publish foreign data or change other repositories automatically.
