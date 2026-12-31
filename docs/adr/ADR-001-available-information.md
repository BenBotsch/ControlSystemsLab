# ADR-001 Decisions use available information only

Status: accepted

Date: 2026-12-31

## Context

A replay can use a value that arrived later than the decision and then reports a control quality that no real controller could reach.

## Decision

Every measurement carries observed_at and available_at. A controller reads a value only from its available_at. Replay time and real time are separate, and the reference state is visible to the scorer only.

## Consequences

Late measurements stay visible in traces. A change of an earlier decision through late data is a defect.

## Origin

The decision was derived from the guide. The maintainer accepted it on 1 January 2027.
