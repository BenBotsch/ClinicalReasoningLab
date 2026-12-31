---
id: CL-02-04
title: "Omission report after 3, 5 and 10 questions"
epic: CL-02
status: planned
priority: p1
owner: unassigned
depends_on: [CL-02-03, CL-02-06]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CL-02-04 Omission report after 3, 5 and 10 questions

Epic [CL-02](../epics/CL-02-question-policies.md) Question policies and escalation

## Goal

Publish experiment C1 with its limits.

## Scope

- Recall of required evidence, critical omission rate, burden and coverage
- Bootstrap over patients
- Stress tests with missing units and contradictory statements

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] Without independent annotation the result is labelled as simulator coverage
- [ ] Aborts and correct escalations are separate columns
- [ ] A contradiction stays visible and never replaces the earlier statement silently

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `metric_denominators`
- `patient_bootstrap`
- `missing_unit_stress`
- `contradictory_statements`

## Expected artifacts

- `reports/question-policies.md`

## Depends on

- [CL-02-03](CL-02-03-adaptive-policies.md) Bayesian information gain and constrained language model
- [CL-02-06](CL-02-06-intake-protocol.md) Frozen protocol for the clinical intake pilot

## Source

[Chapter 6](../../source/06-clinicalreasoninglab.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Stress tests added from the repository guide.
- 2026-12-31: CL-02-06 added as a dependency, because the guide requires a frozen protocol before the first result.
