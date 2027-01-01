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

## Constructed recordings for the identification

| Property | Value |
|---|---|
| Recordings | [controlsystemslab-identification.json](data/fixtures/controlsystemslab-identification.json) |
| Manifests | [Dataset](data/manifests/controlsystemslab-identification.dataset.json) and [split](data/manifests/controlsystemslab-identification.split.json) |
| Content | 14 recordings of 200 samples with a sample time of 0.5 s. Seven trials have two recordings each |
| Plant | First order lag with the gain 4 Cel/V, the time constant 4 s and the dead time 1.5 s, simulated with noise |
| Defects | One recording has five missing outputs, and one has a stuck sensor for ten samples. Both are marked |
| Group | The trial. All recordings of one trial are in the same partition |
| Partitions | `train` with four trials and `test` with two. The trial with a constant input is excluded |
| Permitted use | Development and regression tests |
| Licence and access | MIT, public |

All trials come from the same simulated plant, and its parameters are known. The test partition is public, so a result on it is no result of a sealed test. This command creates the files again.

```sh
uv run --locked python scripts/make_identification_recordings.py data
```

## External sources

| Source | Planned use | Open before use |
|---|---|---|
| Cascaded Tanks and Nonlinear Benchmark | Identification and tank plants | Terms of use, revision, digest |
| NASA ADAPT | Diagnosis | Terms of use, revision, digest |
| KITTI, EuRoC, TUM RGB-D | Optional sensor fusion | Licence, permitted use, digest |
| CityLearn, PC-Gym | Comparison plants | Licence, revision, digest |

A source stays blocked until its manifest records origin, licence, permitted use and digest.
