---
id: CL-02-06
title: "Frozen protocol for the clinical intake pilot"
epic: CL-02
status: planned
priority: p1
owner: unassigned
depends_on: [CL-01-03]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CL-02-06 Frozen protocol for the clinical intake pilot

Epic [CL-02](../epics/CL-02-question-policies.md) Question policies and escalation

## Goal

Fix hypothesis, metrics, split and budget before the first comparison of question policies.

## Scope

- Protocol `clinical.intake@1` with metrics and split
- Study plan `cl-pilot-001` with resolved versions, rights and hashes
- Decisions on the open points of the [study plan](../../research/study-plan.md)

## Not in scope

The limits of the epic apply. The runs and their report belong to [CL-02-04](CL-02-04-omission-report.md).

## Acceptance

- [ ] Hypothesis, scope, exclusions, minimum improvement, primary metric and maximum acceptable harm are recorded before the first result
- [ ] No symbolic ID remains unresolved
- [ ] No patient appears in more than one partition
- [ ] The open points of the study plan are decided and justified

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `study_plan_valid`
- `no_patient_in_two_partitions`
- `unresolved_reference_stops_study`

## Expected artifacts

- `protocols/clinical.intake/v1/protocol.yaml`
- `protocols/clinical.intake/v1/metrics.yaml`
- `protocols/clinical.intake/v1/splits.json`

## Depends on

- [CL-01-03](CL-01-03-visibility-and-as-of.md) Visibility rules and as-of date

## Source

[Sections 3, 4 and 5](../../source/clinicalreasoninglab-guide.md) of the repository guide.

## History

- 2026-12-31: Created from the repository guide. No implementation and no measurement yet.
