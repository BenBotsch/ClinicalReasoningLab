---
id: CL-04-01
title: "ECG track with PTB-XL"
epic: CL-04
status: planned
priority: p3
owner: unassigned
depends_on: [CL-03-04]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CL-04-01 ECG track with PTB-XL

Epic [CL-04](../epics/CL-04-signal-or-image.md) Optional signal or image track

## Goal

Compare a signal baseline with a 1D CNN.

## Scope

- Terms and manifest for PTB-XL
- Split by patient
- Report link through the evidence model

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] A case without an ECG states the missing modality
- [ ] The terms of use are documented before the download

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `missing_modality`
- `patient_split`

## Expected artifacts

- `protocols/ecg/v1/`
- `reports/ecg.md`

## Depends on

- [CL-03-04](CL-03-04-mutation-suite.md) Mutation suite for report errors

## Source

[Chapter 6](../../source/06-clinicalreasoninglab.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
