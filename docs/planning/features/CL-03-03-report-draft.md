---
id: CL-03-03
title: "Report draft with sentence-level sources"
epic: CL-03
status: planned
priority: p2
owner: unassigned
depends_on: [CL-03-02]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CL-03-03 Report draft with sentence-level sources

Epic [CL-03](../epics/CL-03-hypotheses-and-report.md) Hypotheses and report check

## Goal

Generate a draft that a reviewer can check sentence by sentence.

## Scope

- Reason, history, observations with time and unit, open points and hypotheses with counterarguments
- Literature, patient statement and measurement as different types of evidence
- Rounding on display only

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] Each observation sentence has a traceable source
- [ ] Unsupported statements are marked or removed
- [ ] A draft cannot be released without review
- [ ] Each cited guideline states its version and scope

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `every_sentence_has_source`
- `review_required`
- `guideline_version_required`

## Expected artifacts

- `src/clinicalreasoninglab/application/export_report.py`

## Depends on

- [CL-03-02](CL-03-02-hypothesis-baselines.md) Hypothesis baselines and small language models

## Source

[Chapter 6](../../source/06-clinicalreasoninglab.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Version and scope of guidelines added from the repository guide.
- 2026-12-31: Path of the artifact changed with CL-01-06, see [ADR-008](../../adr/ADR-008-package-layout.md). The scope is unchanged.
