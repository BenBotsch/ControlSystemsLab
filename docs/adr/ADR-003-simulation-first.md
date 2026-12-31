# ADR-003 Simulation before hardware

Status: accepted

Date: 2026-12-31

## Context

A tuned or generated controller can damage a real plant.

## Decision

The public project works on simulated and emulated plants. Tuned or proposed parameters are never transferred to hardware automatically. Laboratory hardware needs its own decision record and an independent shutdown.

## Consequences

Statements hold for the simulated plant only and say so.

## Origin

The decision was derived from the guide. The maintainer accepted it on 1 January 2027.
