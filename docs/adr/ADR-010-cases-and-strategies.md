# ADR-010 Groups of cases and what a strategy may know

Status: accepted

Date: 2027-01-01

## Context

The guide asks for a loader, a data manifest and a registered reference strategy `pi_antiwindup`. It requires splits by group and no access to reference labels. It does not say what a group of simulated cases is, what a strategy is told before a run, or how the anti-windup learns the applied action.

## Decision

- The group of a constructed case is its plant. All cases with the same plant belong to one group. The loader rejects one plant under two group names and two plants under one name.
- The constructed development dataset has the partition `development` only. A sealed test set becomes a dataset of its own, because its cases must not be readable in this repository.
- The dataset is `public`. The class `synthetic-reviewed` is not used, because nobody has reviewed the cases independently.
- The digest in the manifest covers the bytes of the file. The loader compares it before it interprets the data. The caller names the purpose, and the manifest has to permit it.
- Before a run a strategy gets the sample time, the units and the actuator limits. Case, group, plant, disturbances, sensor properties and later set points are withheld.
- A strategy that needs a model gets it as a parameter. The configuration then shows the model, and it may differ from the plant.
- Parameters have no defaults. A missing or unknown parameter is an error. A changed control law gets a new version in the registry.
- `pi_antiwindup@1` uses conditional integration. It integrates the error of a sample in the next step, after the loop has reported the applied action. The error is dropped if the action was limited and the error would push the request further beyond the limit.
- Without a measurement the strategy requests nothing, so the fallback of the loop acts. The integrator is held.

## Consequences

Two plants that differ only slightly are two groups, although a strategy tuned on one of them has an advantage on the other. The rule therefore prevents identical plants in two partitions and not similar ones. A study has to choose clearly different plants.

A strategy cannot adapt itself to a known delay or noise level unless the configuration states it. All strategies of a comparison have the same disadvantage.

Conditional integration lets the request swing around the limit by a small amount while the set point cannot be reached. Back-calculation would avoid this but needs one more parameter. It would be a separate strategy.

## Origin

Conditional integration, the use of the applied action and the separation of groups come from the guide. The other conventions were chosen for CTRL-02-01. The maintainer accepted them on 1 January 2027.
