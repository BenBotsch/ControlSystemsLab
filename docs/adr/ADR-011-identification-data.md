# ADR-011 Trials, splits and learning from identification data

Status: accepted

Date: 2027-01-01

## Context

The guide asks for splits by trial series and for scaling and a parameter search that use training data only. It does not say what a trial is, how a function knows which data it has received, or how missing values, known errors and the dead time are treated.

## Decision

- The group of an identification dataset is the trial, which is a series of recordings that belong together. This differs from [ADR-010](ADR-010-cases-and-strategies.md), where the group is the plant. An identified model is meant to describe the same plant in new trials, so the plant appears in both partitions on purpose.
- One call of the loader returns one partition, and the returned set carries its name. Scaling, folds and the dead time accept the partition `train` only.
- There is no fixed validation partition. A parameter search uses folds of whole trials inside the training data and fits the scaling again for every fold.
- The order of a split follows a hash of seed and trial name. It depends neither on the order of the files nor on a random generator.
- A missing output stays missing. An output with a known error keeps its value, but no function learns from it. Windows are cut after the split, and a window with an unusable output is left out.
- The dead time is a parameter of a model, so it is learned from training data. It is the first significant correlation after prewhitening. An input is held for one sample, so a first reaction at lag $n$ means a dead time from $n-1$ up to but without $n$ sample times.
- The estimate is refused if the filtered input is not white. The order of the filter is then changed in the protocol, and the significance stays as it is.
- The protocol `identification` version 1 stays a `draft` until CTRL-03-03 defines its metrics. Nothing may be compared under it before.

## Consequences

A result on the test partition says something about new trials of a known plant and nothing about other plants.

The name of a partition prevents a mistake and no intent, because a caller can create a set with any name. The test partition is public and can be read by everyone. It is therefore no sealed test set.

The check for whiteness also refuses some inputs for which the estimate would have been right, mainly binary inputs that hold each value for several samples. The estimate is valid in an open loop only, because feedback adds a correlation that is no reaction of the plant.

## Origin

The split by trial series and learning from training data only come from the guide. The other conventions were chosen for CTRL-03-01. The maintainer accepted them on 1 January 2027.
