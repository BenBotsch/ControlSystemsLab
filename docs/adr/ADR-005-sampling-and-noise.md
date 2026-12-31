# ADR-005 Conventions for sampling and noise

Status: accepted

Date: 2026-12-31

## Context

The guide writes dx/dt = Ax + Bu + w and y = Cx + Du + v and does not say how the noise depends on the sample time. It also does not say which action a feedthrough shows at the moment of the measurement.

## Decision

- The process noise w is white with an intensity per unit of time. Its covariance per sample follows from the exact integral over the sample.
- The measurement noise v has a covariance per measurement that does not depend on the sample time.
- Process and measurement noise are independent and normally distributed.
- The process noise of a sample is added to the state at the end of the sample, for continuous and discrete plants alike.
- The measurement is taken before the action changes. A feedthrough therefore shows the previous action, which is zero at the start.

## Consequences

A different sample time keeps the statistics of the state of a linear plant. An exact and an integrated run with the same seed see the same noise and can be compared directly. The states inside a sample contain no noise of that sample. For a nonlinear plant the covariance per sample is an approximation that its feature has to justify.

## Origin

The conventions were chosen for CTRL-01-02. The maintainer accepted them on 31 December 2026.
