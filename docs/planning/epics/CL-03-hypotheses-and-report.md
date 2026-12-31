---
id: CL-03
title: "Hypotheses and report check"
status: planned
priority: p2
depends_on: [CL-02]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CL-03 Hypotheses and report check

## Goal

Draft a report in which each sentence can be traced to an observation, a source or an explicit hypothesis.

## Acceptance

Errors in negation, time and unit are detected. Review is mandatory.

## Not in scope

Similarity is not a probability of diagnosis.

## Depends on

- [CL-02](CL-02-question-policies.md)

## Features

| Feature | Title | Depends on |
|---|---|---|
| [CL-03-01](../features/CL-03-01-case-similarity.md) | Similarity with missing modalities | [CL-02-04](../features/CL-02-04-omission-report.md) |
| [CL-03-02](../features/CL-03-02-hypothesis-baselines.md) | Hypothesis baselines and small language models | [CL-03-01](../features/CL-03-01-case-similarity.md) |
| [CL-03-03](../features/CL-03-03-report-draft.md) | Report draft with sentence-level sources | [CL-03-02](../features/CL-03-02-hypothesis-baselines.md) |
| [CL-03-04](../features/CL-03-04-mutation-suite.md) | Mutation suite for report errors | [CL-03-03](../features/CL-03-03-report-draft.md) |
| [CL-03-05](../features/CL-03-05-two-way-report-audit.md) | Two-way audit for omissions and unsupported statements | [CL-03-03](../features/CL-03-03-report-draft.md) |

## Source

The epic comes from [chapter 12](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/source/12-backlog.md) of the guide. The [repository guide](../../source/clinicalreasoninglab-guide.md) adds details in sections 2 and 7.
