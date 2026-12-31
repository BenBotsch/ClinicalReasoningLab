---
id: CL-02-07
title: "Independent annotation of the reference checklist"
epic: CL-02
status: idea
priority: p2
owner: unassigned
depends_on: [CL-01-01]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CL-02-07 Independent annotation of the reference checklist

Epic [CL-02](../epics/CL-02-question-policies.md) Question policies and escalation

## Goal

Replace the constructed required lists with references that two experts have annotated independently.

## Scope

- Two reviewers mark required concepts, acceptable alternatives and the severity of errors
- Conflicts are documented and resolved in an adjudicated reference

## Not in scope

The limits of the epic apply. Annotated references do not make a result clinically validated.

## Acceptance

- [ ] Both annotations exist independently before the adjudication
- [ ] Each conflict and its resolution are documented
- [ ] Without this review, only technical simulator results are shown

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `adjudication_complete`
- `checklist_readable_by_scorer_only`

## Expected artifacts

- Adjudicated checklists with their manifest
- `DATA_CARD.md`

## Depends on

- [CL-01-01](CL-01-01-clinical-interview-fixtures.md) Constructed clinical interview fixtures

## Source

[Section 2](../../source/clinicalreasoninglab-guide.md) of the repository guide. The feature is an idea because it depends on the availability of qualified reviewers.

## History

- 2026-12-31: Created from the repository guide. No implementation and no measurement yet.
