---
id: CL-03-01
title: "Similarity with missing modalities"
epic: CL-03
status: planned
priority: p2
owner: unassigned
depends_on: [CL-02-04]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CL-03-01 Similarity with missing modalities

Epic [CL-03](../epics/CL-03-hypotheses-and-report.md) Hypotheses and report check

## Goal

Compare cases without inventing absent data.

## Scope

- Gower, Jaccard, cosine and dynamic time warping per modality
- Weights normalised over comparable modalities
- Minimum coverage
- Contrastive learning with separated patients as a later candidate

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] A denominator of zero yields no hit
- [ ] The same patient never appears as a comparison
- [ ] Differences and missing modalities are shown next to each hit

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `zero_denominator`
- `same_patient_excluded`

## Expected artifacts

- `src/clinicalreasoninglab/domain/similarity/`

## Depends on

- [CL-02-04](CL-02-04-omission-report.md) Omission report after 3, 5 and 10 questions

## Source

[Chapter 6](../../source/06-clinicalreasoninglab.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Contrastive learning added as a later candidate from the repository guide.
- 2026-12-31: Path of the artifact changed with CL-01-06, see [ADR-008](../../adr/ADR-008-package-layout.md). The scope is unchanged.
