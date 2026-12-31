# ADR-006 Format and assumptions of the intake fixtures

Status: accepted

Date: 2026-12-31

## Context

The simulator, the visibility rules, the escalation rules and the shared interview module in ResearchKit need the same constructed cases. No package exists yet, and no clinical expert has reviewed anything.

## Decision

An episode holds the hidden facts of one visit at one as-of date. Only the answer service may read it. It contains neither a label nor a hint why it was constructed. Required information, escalation cases and stress cases are separate files for the scorer.

- An observation follows [ADR-004](ADR-004-observation-versions.md) and carries a revision, the time it applies to and the time it became available. For a statement, both are the constructed time of the statement. The time of a question belongs to the interview log.
- `reported` and `denied` are statements of the patient. `verified` means that the value comes from a constructed device or document. It says nothing about correctness.
- `unknown`, `declined` and `not_collected` stand in the list of missing facts and never carry a value.
- A higher revision of the same observation is a correction. Two statements with different values are a contradiction, and both stay in the episode. The state `contradictory` is derived and never stored.
- A numeric value without a unit keeps the unit `null`.
- Each required concept has a visible observation or a missing state at the as-of date.
- The patient group is the unit of every later split.

Three concepts trigger a stop, namely chest pain at rest, severe breathing difficulty and loss of consciousness. They are critical in every episode. This list was invented for software tests. It is neither complete nor medically reviewed.

## Consequences

The fixtures test mechanics only, so the manifest permits the use `development` and no evaluation. The labels cover the simulator and no medical validity. Whether an answer such as `unknown` counts as recalled information is left to [CL-02-06](../planning/features/CL-02-06-intake-protocol.md). How a contradictory trigger is handled is left to [CL-02-01](../planning/features/CL-02-01-escalation-rules.md), and no fixture contains such a case.

## Origin

The guide names the states and the separation of the reference. The format, the list of triggers and the required concepts were added during CL-01-01. The maintainer accepted them on 31 December 2026.
