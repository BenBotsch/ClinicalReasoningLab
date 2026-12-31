# ADR-004 Observations as versions with availability

Status: accepted

Date: 2026-12-31

## Context

A finding can be collected, released and corrected at different times. An export of the last version would show an interview information that did not exist yet.

## Decision

Each observation is stored as versions with a revision, the time it applies to and the time it became available. The view at a cutoff contains the highest revision that was available by then. This refines [ADR-002](ADR-002-as-of-visibility.md).

## Consequences

Data sources without the time of availability need a documented assumption before they are used. A missing value stays missing and carries a reason.

## Origin

The decision was derived from the guide of this repository. The maintainer accepted it on 31 December 2026.
