---
id: CL-01-01
title: "Constructed clinical interview fixtures"
epic: CL-01
status: ready
priority: p1
owner: unassigned
depends_on: [RK-01-06]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CL-01-01 Constructed clinical interview fixtures

Epic [CL-01](../epics/CL-01-patient-model.md) Synthetic simulator and FHIR adapter

## Goal

Supply the second real use case that the shared interview module in RK-04 needs.

## Scope

- Constructed episodes with observations, missing facts and states
- Episodes with missing units and with contradictory statements for the stress tests
- Required information and escalation cases as separate files
- Patient group as split unit

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] No fixture contains real patient data
- [ ] Missing expert annotation is stated in the data card
- [ ] The fixtures are usable before RK-04 exists

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `fixture_schema`
- `no_reference_in_episode`

## Expected artifacts

- `data/synthetic_examples/`
- `DATA_CARD.md`

## Depends on

- [RK-01-06](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-01-06-schema-export-and-compatibility.md) Schema export with valid, invalid and older examples

## Source

[Chapter 6](../../source/06-clinicalreasoninglab.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Set to ready, because RK-01-06 is done in ResearchKit.
- 2026-12-31: Episodes for the stress tests added from the repository guide.
