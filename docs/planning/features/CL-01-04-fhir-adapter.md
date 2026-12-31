---
id: CL-01-04
title: "FHIR R4 adapter"
epic: CL-01
status: planned
priority: p1
owner: unassigned
depends_on: [CL-01-03]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CL-01-04 FHIR R4 adapter

Epic [CL-01](../epics/CL-01-patient-model.md) Synthetic simulator and FHIR adapter

## Goal

Translate FHIR at the boundary and keep the internal model small.

## Scope

- Observation, DiagnosticReport, QuestionnaireResponse and Provenance
- LOINC for suitable measurement codes and UCUM for units
- ICD-10-GM for documented diagnoses
- Terminology adapter that records system, version and terms of use of each code
- Decision whether OMOP becomes a separate output layer
- Synthea as generator of example data

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] The domain layer imports no FHIR library
- [ ] A missing unit is preserved as missing
- [ ] SNOMED CT and UMLS are used only after their terms are checked
- [ ] A code without system and version is rejected

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `roundtrip_observation`
- `missing_unit_preserved`
- `code_without_version_rejected`

## Expected artifacts

- `src/clinicalreasoninglab/adapters/synthea_fhir/`
- `src/clinicalreasoninglab/adapters/terminology/`

## Depends on

- [CL-01-03](CL-01-03-visibility-and-as-of.md) Visibility rules and as-of date

## Source

[Chapter 6](../../source/06-clinicalreasoninglab.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Terminology adapter, ICD-10-GM and the decision on OMOP added from the repository guide.
- 2026-12-31: Path of the artifact changed with CL-01-06, see [ADR-008](../../adr/ADR-008-package-layout.md). The scope is unchanged.
