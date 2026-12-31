---
id: CL-01
title: "Synthetic simulator and FHIR adapter"
status: planned
priority: p1
depends_on: [RK-02, RK-04]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CL-01 Synthetic simulator and FHIR adapter

## Goal

Provide virtual patients whose hidden facts are frozen and strictly separated from the interviewing model.

## Acceptance

There is no access to future observations. Reference labels are isolated.

## Not in scope

No real patient data and no statement about medical validity.

## Depends on

- [RK-02](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/epics/RK-02-offline-runner.md)
- [RK-04](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/epics/RK-04-interview.md)

## Features

| Feature | Title | Depends on |
|---|---|---|
| [CL-01-01](../features/CL-01-01-clinical-interview-fixtures.md) | Constructed clinical interview fixtures | [RK-01-06](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-01-06-schema-export-and-compatibility.md) |
| [CL-01-02](../features/CL-01-02-deterministic-patient.md) | Deterministic patient simulator | [CL-01-01](../features/CL-01-01-clinical-interview-fixtures.md), [CL-01-06](../features/CL-01-06-package-and-local-cli.md), [RK-02-06](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-02-06-cli.md), [RK-04-04](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-04-04-answer-simulator.md) |
| [CL-01-03](../features/CL-01-03-visibility-and-as-of.md) | Visibility rules and as-of date | [CL-01-02](../features/CL-01-02-deterministic-patient.md) |
| [CL-01-04](../features/CL-01-04-fhir-adapter.md) | FHIR R4 adapter | [CL-01-03](../features/CL-01-03-visibility-and-as-of.md) |
| [CL-01-05](../features/CL-01-05-versioned-replay.md) | Replay an encounter with versioned observations | [CL-01-03](../features/CL-01-03-visibility-and-as-of.md) |
| [CL-01-06](../features/CL-01-06-package-and-local-cli.md) | Installable package and local command line | [CL-01-01](../features/CL-01-01-clinical-interview-fixtures.md), [RK-02-06](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-02-06-cli.md) |
| [CL-01-07](../features/CL-01-07-ddxplus-adapter.md) | DDXPlus adapter for standardised questions and answers | [CL-01-03](../features/CL-01-03-visibility-and-as-of.md) |

## Source

The epic comes from [chapter 12](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/source/12-backlog.md) of the guide. The [repository guide](../../source/clinicalreasoninglab-guide.md) adds details in sections 1 to 3, 6 and 7.
