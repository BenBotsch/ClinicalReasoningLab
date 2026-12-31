---
id: CL-02-01
title: "Escalation before any optimisation"
epic: CL-02
status: planned
priority: p1
owner: unassigned
depends_on: [CL-01-03]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CL-02-01 Escalation before any optimisation

Epic [CL-02](../epics/CL-02-question-policies.md) Question policies and escalation

## Goal

Stop the dialogue immediately when a rule demands it.

## Scope

- Rules evaluated after each answer
- Handover with the reason for the stop

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] All predefined escalation cases stop the simulation as the rules require
- [ ] The result is described as a software test and not as a clinical approval

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `all_escalation_cases_stop`

## Expected artifacts

- `src/clinicalreasoninglab/domain/interview_policy/`

## Depends on

- [CL-01-03](CL-01-03-visibility-and-as-of.md) Visibility rules and as-of date

## Source

[Chapter 6](../../source/06-clinicalreasoninglab.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Path of the artifact changed with CL-01-06, see [ADR-008](../../adr/ADR-008-package-layout.md). The scope is unchanged.
