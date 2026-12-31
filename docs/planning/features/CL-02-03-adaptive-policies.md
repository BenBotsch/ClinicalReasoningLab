---
id: CL-02-03
title: "Bayesian information gain and constrained language model"
epic: CL-02
status: planned
priority: p1
owner: unassigned
depends_on: [CL-02-02]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CL-02-03 Bayesian information gain and constrained language model

Epic [CL-02](../epics/CL-02-question-policies.md) Question policies and escalation

## Goal

Compare two adaptive policies with the reference.

## Scope

- Information gain through the shared interview module
- Language model that may only choose from permitted questions
- Contextual bandits, MCTS and POMDP as later candidates

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] The language model cannot ask a question outside the permitted list
- [ ] Answer distributions come from training cases only

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `permitted_questions_only`

## Expected artifacts

- `src/clinicalreasoninglab/domain/interview_policy/`
- `src/clinicalreasoninglab/adapters/local_llm/`
- `comparison.json`

## Depends on

- [CL-02-02](CL-02-02-fixed-and-tree.md) Fixed questionnaire and decision tree

## Source

[Chapter 6](../../source/06-clinicalreasoninglab.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Path of the artifact changed with CL-01-06, see [ADR-008](../../adr/ADR-008-package-layout.md). The scope is unchanged.
