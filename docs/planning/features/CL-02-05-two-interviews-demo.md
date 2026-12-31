---
id: CL-02-05
title: "Demo with two interviews with one hidden profile"
epic: CL-02
status: planned
priority: p1
owner: unassigned
depends_on: [CL-02-04]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CL-02-05 Demo with two interviews with one hidden profile

Epic [CL-02](../epics/CL-02-question-policies.md) Question policies and escalation

## Goal

Show omitted questions and unsupported findings after the interview.

## Scope

- Dialogue, record history and draft
- Reveal of the hidden reference after completion

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] The reference is not transmitted to the browser before completion
- [ ] The demo runs on a CPU from a fresh clone

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `reference_hidden_until_end`
- `demo_smoke`

## Expected artifacts

- `apps/web/`
- `README.md`

## Depends on

- [CL-02-04](CL-02-04-omission-report.md) Omission report after 3, 5 and 10 questions

## Source

[Chapter 6](../../source/06-clinicalreasoninglab.md), [chapter 11](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/source/11-operations.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
