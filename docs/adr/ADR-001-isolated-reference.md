# ADR-001 Reference labels outside the model process

Status: accepted

Date: 2026-12-31

## Context

An interview model that can read the reference diagnosis or the required list would produce worthless results.

## Decision

Reference diagnosis and required list are stored separately from the model process and are readable by the scorer only.

## Consequences

The scorer runs after the submission of the predictions. A test has to prove that the interview cannot open the reference.

## Origin

The decision was derived from the guide. The maintainer accepted it on 31 December 2026.
