---
id: CL-01-07
title: "DDXPlus adapter for standardised questions and answers"
epic: CL-01
status: planned
priority: p1
owner: unassigned
depends_on: [CL-01-03]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CL-01-07 DDXPlus adapter for standardised questions and answers

Epic [CL-01](../epics/CL-01-patient-model.md) Synthetic simulator and FHIR adapter

## Goal

Make the standardised questions and answers of DDXPlus usable for experiment C1.

## Scope

- Manifest with revision, licence, permitted use and hash
- Translation of questions, answers and reference diagnoses at the boundary
- Own coding that stays separate from Synthea and FHIR

## Not in scope

The limits of the epic apply. The codings of DDXPlus and Synthea are not equated automatically.

## Acceptance

- [ ] The licence and the permitted use are documented before the download
- [ ] Reference diagnoses reach the scorer store only
- [ ] An unknown code is rejected and never mapped silently
- [ ] Results name the source of the cases

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `ddxplus_contract`
- `unknown_code_rejected`
- `reference_not_in_episode`

## Expected artifacts

- `src/clinicalreasoninglab/adapters/ddxplus/`
- `data/manifests/`
- `DATA_CARD.md`

## Depends on

- [CL-01-03](CL-01-03-visibility-and-as-of.md) Visibility rules and as-of date

## Source

[Sections 1 and 3](../../source/clinicalreasoninglab-guide.md) of the repository guide.

## History

- 2026-12-31: Created from the repository guide. No implementation and no measurement yet.
