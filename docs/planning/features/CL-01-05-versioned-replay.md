---
id: CL-01-05
title: "Replay an encounter with versioned observations"
epic: CL-01
status: planned
priority: p1
owner: unassigned
depends_on: [CL-01-03]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CL-01-05 Replay an encounter with versioned observations

Epic [CL-01](../epics/CL-01-patient-model.md) Synthetic simulator and FHIR adapter

## Goal

Replay a synthetic encounter at any cutoff without showing observations or corrections that came later.

## Scope

- Module `encounter` with the port `RecordPort.as_of`
- `Encounter` and `ObservationVersion` with separate times for effect and availability
- Revisions counted per observation ID
- Reason for each missing value, and declined answers in the event log

## Not in scope

The limits of the epic apply. The filter by `as_of` for the five data areas belongs to [CL-01-03](CL-01-03-visibility-and-as-of.md).

## Acceptance

- [ ] A finding collected at 09:00, released at 11:00 and corrected at 13:00 is invisible at 10:00, shows its first version at 12:00 and the correction at 13:00
- [ ] A version that is available before it was collected and a repeated revision are rejected
- [ ] A missing numeric value is never replaced with zero
- [ ] A declined answer is never treated as a negative finding
- [ ] An explicit negation stays stable in the replay

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `future_result`
- `later_correction`
- `explicit_negation`
- `invalid_timeline`
- `declined_is_not_negative`

## Expected artifacts

- `src/clinicalreasoninglab/domain/encounter/`
- Test report, fixture manifest and limitations

## Depends on

- [CL-01-03](CL-01-03-visibility-and-as-of.md) Visibility rules and as-of date

## Source

[Sections 2 and 7](../../source/clinicalreasoninglab-guide.md) of the repository guide. The guide proposes this issue as CL-01-01. That ID was already taken, so the feature got the next free number. The details are in [observation versions and report audit](../../architecture/observation-versions-and-audit.md).

## History

- 2026-12-31: Created from the repository guide. No implementation and no measurement yet.
