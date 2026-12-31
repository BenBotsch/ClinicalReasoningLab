---
id: CL-03-02
title: "Hypothesis baselines and small language models"
epic: CL-03
status: planned
priority: p2
owner: unassigned
depends_on: [CL-03-01]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CL-03-02 Hypothesis baselines and small language models

Epic [CL-03](../epics/CL-03-hypotheses-and-report.md) Hypotheses and report check

## Goal

Compare simple models with general and medical language models.

## Scope

- Logistic regression, naive Bayes and CatBoost
- A small general model and MedGemma or MedGemma 1.5 4B
- Separate check of German language suitability

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] Top-3 recall is reported apart from report quality
- [ ] Model terms are documented before use

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `patient_split`
- `topk_metric`

## Expected artifacts

- `comparison.json`
- `reports/hypotheses.md`

## Depends on

- [CL-03-01](CL-03-01-case-similarity.md) Similarity with missing modalities

## Source

[Chapter 6](../../source/06-clinicalreasoninglab.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
