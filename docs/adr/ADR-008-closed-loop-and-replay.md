# ADR-008 Order, fallback and replay of the closed loop

Status: accepted

Date: 2026-12-31

## Context

The guide shows the loop of plant, measurement, observer, controller and limits. It does not say when a disturbance acts, what happens without an action and when two runs count as identical. ADR-007 left open which loop uses the measurement model.

## Decision

- A comparison of controllers uses `ClosedLoop`, which has times, delay, fallback and a record. `simulate` stays the short form for numerical studies of a plant and keeps its own noise.
- Observer and controller get one object with everything that is known at the decision. It contains the current set point, the newest available measurement and the previous executed action. It contains neither the reference state nor later set points.
- An action takes effect at the time of its decision. The compute time is recorded and does not delay the action.
- A setup names a fallback action within the limits. It acts for one sample when observer or controller report that they have no result or return a value that is not finite. The next sample asks the controller again. A wrong size and any other exception end the run.
- A disturbance acts on an actuator or on an output and is constant during a sample. It starts and ends with the first sample at or after the stated time. The intensity of a noise is the standard deviation per sample.
- An actuator disturbance is added after the limits. The record contains the executed action without it.
- Every source of noise has its own stream, also when two sources have the same seed.
- Two runs are identical if inputs, records and reference states are equal without a tolerance. The compute time is left out, and it is None if it was not measured.

## Consequences

A controller that is too slow for its sample time is visible in the record only. The total input of a plant can leave the actuator limits because of a disturbance. The noise of a disturbance depends on its position in the setup. Identical runs are promised for one environment. Another processor or another version of NumPy may round differently.

## Origin

The conventions were chosen for CTRL-01-05. The maintainer accepted them on 1 January 2027.
