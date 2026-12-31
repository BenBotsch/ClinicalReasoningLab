---
id: CL-02
title: "Question policies and escalation"
status: planned
priority: p1
depends_on: [CL-01]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CL-02 Question policies and escalation

## Goal

Find out which follow-up question avoids the most omissions.

## Acceptance

All policies use the same profiles and budgets. Recall of required questions and abort rate are reported.

## Not in scope

No reward for leaving out required questions.

## Depends on

- [CL-01](CL-01-patient-model.md)

## Features

| Feature | Title | Depends on |
|---|---|---|
| [CL-02-01](../features/CL-02-01-escalation-rules.md) | Escalation before any optimisation | [CL-01-03](../features/CL-01-03-visibility-and-as-of.md) |
| [CL-02-02](../features/CL-02-02-fixed-and-tree.md) | Fixed questionnaire and decision tree | [CL-02-01](../features/CL-02-01-escalation-rules.md) |
| [CL-02-03](../features/CL-02-03-adaptive-policies.md) | Bayesian information gain and constrained language model | [CL-02-02](../features/CL-02-02-fixed-and-tree.md) |
| [CL-02-04](../features/CL-02-04-omission-report.md) | Omission report after 3, 5 and 10 questions | [CL-02-03](../features/CL-02-03-adaptive-policies.md), [CL-02-06](../features/CL-02-06-intake-protocol.md) |
| [CL-02-05](../features/CL-02-05-two-interviews-demo.md) | Demo with two interviews with one hidden profile | [CL-02-04](../features/CL-02-04-omission-report.md) |
| [CL-02-06](../features/CL-02-06-intake-protocol.md) | Frozen protocol for the clinical intake pilot | [CL-01-03](../features/CL-01-03-visibility-and-as-of.md) |
| [CL-02-07](../features/CL-02-07-adjudicated-checklist.md) | Independent annotation of the reference checklist | [CL-01-01](../features/CL-01-01-clinical-interview-fixtures.md) |

## Source

The epic comes from [chapter 12](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/source/12-backlog.md) of the guide. The [repository guide](../../source/clinicalreasoninglab-guide.md) adds details in sections 2 to 5 and 7.
