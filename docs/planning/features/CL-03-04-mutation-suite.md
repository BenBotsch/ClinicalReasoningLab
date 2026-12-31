---
id: CL-03-04
title: "Mutation suite for report errors"
epic: CL-03
status: planned
priority: p2
owner: unassigned
depends_on: [CL-03-03]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CL-03-04 Mutation suite for report errors

Epic [CL-03](../epics/CL-03-hypotheses-and-report.md) Hypotheses and report check

## Goal

Prove that the check finds clinically relevant distortions.

## Scope

- Mutations of negation, side, period and unit
- Later negative test that must not change an earlier report

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] Negation, time and unit errors are detected
- [ ] A missing unit never yields a normal or abnormal finding
- [ ] An earlier report remains unchanged

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `negation_swap`
- `side_swap`
- `period_swap`
- `unit_swap`
- `earlier_report_unchanged`

## Expected artifacts

- `tests/regression/`

## Depends on

- [CL-03-03](CL-03-03-report-draft.md) Report draft with sentence-level sources

## Source

[Chapter 6](../../source/06-clinicalreasoninglab.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
