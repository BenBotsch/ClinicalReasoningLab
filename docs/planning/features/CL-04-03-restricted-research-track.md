---
id: CL-04-03
title: "Separate track for restricted sources"
epic: CL-04
status: idea
priority: p3
owner: unassigned
depends_on: [CL-04-01]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CL-04-03 Separate track for restricted sources

Epic [CL-04](../epics/CL-04-signal-or-image.md) Optional signal or image track

## Goal

Decide whether work with MIMIC-IV-Note or MIMIC-CXR is justified and permitted.

## Scope

- Access conditions and PhysioNet guidance
- Separate storage without external logging

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] The decision is an ADR approved by the maintainer
- [ ] No restricted content enters this repository

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `public_repo_contains_no_restricted_data`

## Expected artifacts

- `docs/adr/`

## Depends on

- [CL-04-01](CL-04-01-ecg-track.md) ECG track with PTB-XL

## Source

[Chapter 6](../../source/06-clinicalreasoninglab.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
