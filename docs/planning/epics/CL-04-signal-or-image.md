---
id: CL-04
title: "Optional signal or image track"
status: planned
priority: p3
depends_on: [CL-03]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CL-04 Optional signal or image track

## Goal

Add one further modality without inventing findings for cases that lack it.

## Acceptance

A missing modality is marked correctly and no finding is invented.

## Not in scope

No restricted data, derivatives or prompts in the public repository or in external logging.

## Depends on

- [CL-03](CL-03-hypotheses-and-report.md)

## Features

| Feature | Title | Depends on |
|---|---|---|
| [CL-04-01](../features/CL-04-01-ecg-track.md) | ECG track with PTB-XL | [CL-03-04](../features/CL-03-04-mutation-suite.md) |
| [CL-04-02](../features/CL-04-02-image-track.md) | Small image tests with MedMNIST | [CL-03-04](../features/CL-03-04-mutation-suite.md) |
| [CL-04-03](../features/CL-04-03-restricted-research-track.md) | Separate track for restricted sources | [CL-04-01](../features/CL-04-01-ecg-track.md) |
| [CL-04-04](../features/CL-04-04-german-documents.md) | German synthetic documents with GraSCCo | [CL-03-04](../features/CL-03-04-mutation-suite.md) |

## Source

The epic comes from [chapter 12](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/source/12-backlog.md) of the guide.
