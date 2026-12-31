---
id: CL-03-05
title: "Two-way audit for omissions and unsupported statements"
epic: CL-03
status: planned
priority: p2
owner: unassigned
depends_on: [CL-03-03]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CL-03-05 Two-way audit for omissions and unsupported statements

Epic [CL-03](../epics/CL-03-hypotheses-and-report.md) Hypotheses and report check

## Goal

Show whether required information was lost in the interview or while the report was written.

## Scope

- Module `report_audit` with `ReportAuditor.audit`
- Pass from the text to the sources and pass from the reference to the text
- Interview recall $R_k$ and writing loss $O_{report}$
- Error list with severity

## Not in scope

The limits of the epic apply. Mutations of reports belong to [CL-03-04](CL-03-04-mutation-suite.md).

## Acceptance

- [ ] Omissions in the interview, omissions in the report and unsupported statements are counted separately
- [ ] An empty denominator yields an undefined value and never zero
- [ ] A value that differs from the available version counts as unsupported
- [ ] Family history is not counted as an observation of the patient
- [ ] The reference is read by the scorer only and after completion

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `omission_apart_from_invention`
- `empty_denominator_undefined`
- `outdated_value_unsupported`
- `family_history_separate`

## Expected artifacts

- `src/clinicalreasoninglab/domain/report_audit/`

## Depends on

- [CL-03-03](CL-03-03-report-draft.md) Report draft with sentence-level sources

## Source

[Section 2](../../source/clinicalreasoninglab-guide.md) of the repository guide. The details are in [observation versions and report audit](../../architecture/observation-versions-and-audit.md).

## History

- 2026-12-31: Created from the repository guide. No implementation and no measurement yet.
