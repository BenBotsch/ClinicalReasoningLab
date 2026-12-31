---
id: CL-02-02
title: "Fixed questionnaire and decision tree"
epic: CL-02
status: planned
priority: p1
owner: unassigned
depends_on: [CL-02-01]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CL-02-02 Fixed questionnaire and decision tree

Epic [CL-02](../epics/CL-02-question-policies.md) Question policies and escalation

## Goal

Set the reference for adaptive selection.

## Scope

- Fixed order as control group
- Decision tree based on documented priorities

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] Both policies use the same profiles and the same budget

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `same_budget`
- `same_profiles`

## Expected artifacts

- `src/clinicalreasoninglab/domain/interview_policy/`

## Depends on

- [CL-02-01](CL-02-01-escalation-rules.md) Escalation before any optimisation

## Source

[Chapter 6](../../source/06-clinicalreasoninglab.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Path of the artifact changed with CL-01-06, see [ADR-008](../../adr/ADR-008-package-layout.md). The scope is unchanged.
