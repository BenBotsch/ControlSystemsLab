# ADR-002 Modular monolith with ports and adapters

Status: accepted

Date: 2026-12-31

## Context

Solvers, simulators and model providers change more often than the control logic.

## Decision

The domain imports no vendor SDK. A composition root binds adapters after checking the configuration. Separate workers need a shown reason such as GPU load, failing decoders or special data rights.

## Consequences

The same test runs with a fake and with a real adapter. Untrusted media are isolated in their own process from the start.

## Origin

The decision was derived from the guide. The maintainer accepted it on 1 January 2027.
