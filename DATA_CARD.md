# Data card

The repository contains constructed example records only. Their values are invented and describe no real plant, station or person.

## Constructed development cases

| Property | Value |
|---|---|
| Cases | [controlsystemslab-dev.json](data/fixtures/controlsystemslab-dev.json) |
| Manifests | [Dataset](data/manifests/controlsystemslab-dev.dataset.json) and [split](data/manifests/controlsystemslab-dev.split.json) |
| Content | 12 cases on three plants. Each plant has a step, a step with noise and delay, a load and a set point beyond the actuator limit |
| Group | The plant. All cases of one plant are in the same partition |
| Partition | `development` only. There is no test set yet |
| Permitted use | Development and regression tests |
| Licence and access | MIT, public |

The plants, the noise and the disturbances were chosen by hand to exercise the loop. They represent no population of real plants, so a result on them does not generalise. No result of a controller on these cases is published.

## External sources

| Source | Planned use | Open before use |
|---|---|---|
| Cascaded Tanks and Nonlinear Benchmark | Identification and tank plants | Terms of use, revision, digest |
| NASA ADAPT | Diagnosis | Terms of use, revision, digest |
| KITTI, EuRoC, TUM RGB-D | Optional sensor fusion | Licence, permitted use, digest |
| CityLearn, PC-Gym | Comparison plants | Licence, revision, digest |

A source stays blocked until its manifest records origin, licence, permitted use and digest.
