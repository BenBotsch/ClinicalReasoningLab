---
id: CL-04-02
title: "Small image tests with MedMNIST"
epic: CL-04
status: idea
priority: p3
owner: unassigned
depends_on: [CL-03-04]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CL-04-02 Small image tests with MedMNIST

Epic [CL-04](../epics/CL-04-signal-or-image.md) Optional signal or image track

## Goal

Test the image adapter on small data.

## Scope

- MedMNIST first
- MONAI, nnU-Net, Swin UNETR, MedSAM and MedSigLIP as later candidates
- DICOM translated at the boundary if a later source uses it

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] The report describes a technical test and no diagnostic quality

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `image_adapter_smoke`

## Expected artifacts

- `reports/image.md`

## Depends on

- [CL-03-04](CL-03-04-mutation-suite.md) Mutation suite for report errors

## Source

[Chapter 6](../../source/06-clinicalreasoninglab.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: DICOM added from the repository guide.
