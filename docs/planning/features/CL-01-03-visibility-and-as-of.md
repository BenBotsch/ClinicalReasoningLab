---
id: CL-01-03
title: "Visibility rules and as-of date"
epic: CL-01
status: planned
priority: p1
owner: unassigned
depends_on: [CL-01-02]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CL-01-03 Visibility rules and as-of date

Epic [CL-01](../epics/CL-01-patient-model.md) Synthetic simulator and FHIR adapter

## Goal

Show each component only what it may know at that time.

## Scope

- Five data areas with their visibility
- Filter by `as_of`
- Reference diagnosis and required list in a store that only the scorer can read

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] An observation after the as-of date is never visible
- [ ] The model process cannot read the reference store

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `no_future_observation`
- `reference_store_denied`

## Expected artifacts

- `docs/architecture/overview.md`

## Depends on

- [CL-01-02](CL-01-02-deterministic-patient.md) Deterministic patient simulator

## Source

[Chapter 6](../../source/06-clinicalreasoninglab.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
