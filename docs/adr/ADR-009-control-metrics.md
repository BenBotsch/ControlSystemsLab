# ADR-009 Conventions for control metrics and limits

Status: accepted

Date: 2027-01-01

## Context

The guide gives formulas for IAE, ISE, ITAE and control effort. It names rise time, overshoot, steady-state error and settling without a rule for sampled signals. It asks for limit violations before any comparison and for a difference between an undefined metric and a technical error.

## Decision

- The scorer uses the output of the plant without sensor noise. A disturbance of the output is part of it, because the plant output really changes.
- The integrals are sums over the samples at which a decision was made. The time in ITAE starts with the run. The metrics of the step response and the limits also use the output after the last decision.
- Control effort uses the executed action. It is no energy in physical units.
- The rise time runs from the first passage of 10 percent to the first passage of 90 percent of the way from the first output to the set point. It is interpolated linearly.
- Overshoot is a share of the step from the first output to the set point.
- The settling time is the first sample after which the error stays within the band until the end of the run. It counts only if the output stays inside for at least a hold time. The edge belongs to the band.
- The steady-state error is the absolute mean error over the hold time at the end of the run. It is undefined if the error varies by more than the width of the band in this time.
- Band, hold time, channels and limits are fixed in a plan before the run.
- A metric of the step response is undefined if the set point changes. Rise time and overshoot are also undefined without a step.
- A missing value has the status `undefined` if the run is valid and `failed` after a technical error. Both have a reason and no estimate. A result that is not finite is a technical error.
- Scores are compared only if metric, version, unit, conditions, horizon and stratum are equal. The channels are conditions.
- Limits are reported first and are no score. A value on the limit is permitted. A run in which no limit was checked does not count as within the limits.

## Consequences

A different band or hold time gives a different metric that cannot be compared with the first. A run with several set point steps has integrals only. A peak between two samples is missed. The reference outputs are part of the comparison of two runs, so a disturbance of the output is found at its first sample and not only when it is measured.

## Origin

The formulas of the integrals and of the effort come from the guide. The other conventions were chosen for CTRL-01-06. The maintainer accepted them on 1 January 2027.
