---
id: CL-04-04
title: "German synthetic documents with GraSCCo"
epic: CL-04
status: idea
priority: p3
owner: unassigned
depends_on: [CL-03-04]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CL-04-04 German synthetic documents with GraSCCo

Epic [CL-04](../epics/CL-04-signal-or-image.md) Optional signal or image track

## Goal

Decide whether German synthetic documents are a useful additional source for the report check.

## Scope

- Manifest with revision, licence, permitted use and hash
- Test of the report check on German text

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] The licence and the permitted use are documented before the download
- [ ] A case without documents states the missing modality
- [ ] The report describes a technical test and no clinical performance

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `missing_modality`
- `german_negation`

## Expected artifacts

- `data/manifests/`
- `reports/german-documents.md`

## Depends on

- [CL-03-04](CL-03-04-mutation-suite.md) Mutation suite for report errors

## Source

[Section 1](../../source/clinicalreasoninglab-guide.md) of the repository guide.

## History

- 2026-12-31: Created from the repository guide. No implementation and no measurement yet.
