# ADR-007 Time, availability and missing values of measurements

Status: accepted

Date: 2026-12-31

## Context

ADR-001 requires that a controller reads a measurement only from its `available_at`. The guide names the fields of the data objects. It does not say how precise a simulated time is, which measurement a controller sees after a delay and how an unknown value is written.

## Decision

- All times of a run are timestamps of `bb-research-contracts` in UTC with microseconds. Sample times and delays are whole numbers of microseconds, and other values are rejected instead of rounded.
- A measurement is readable from the exact moment of its `available_at`. Among the readable measurements the controller sees the one with the latest `observed_at`. An older one that arrives late never replaces it.
- The noise of a measurement depends only on the seed and the tick.
- The quality is `valid`, `suspect` or `missing`. Lateness is no quality, because it follows from the two times. A missing measurement has no value, and an unknown covariance is None and never zero.
- A reader names the units it expects. Units are compared and never converted.
- A disturbance states its start and end in seconds since the start of the run, so that it can be used in several runs.

## Consequences

A comparison of times has no rounding error, so a delay of two samples always hides exactly two samples. A sample time of one third of a second is not possible. A replay may start at any tick and sees the same noise. The function `simulate` from CTRL-01-02 draws its noise in one block, so the same seed gives other values there. CTRL-01-05 decides which loop uses the measurement model.

## Origin

The conventions were chosen for CTRL-01-04. The maintainer accepted them on 31 December 2026.
