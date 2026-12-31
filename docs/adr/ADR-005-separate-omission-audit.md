# ADR-005 Omissions counted apart from unsupported statements

Status: proposed

Date: 2026-12-31

## Context

A report can contain only true statements and still omit an essential finding. A check of the written sentences does not notice this.

## Decision

The audit runs from the text to the sources and from the reference to the text. Omissions in the interview, omissions in the report and unsupported statements are three separate results.

## Consequences

The second direction needs the reference checklist and therefore runs in the scorer after completion. The results are not combined into one score.

## Origin

The decision was derived from the guide of this repository. The maintainer has not confirmed it yet.
