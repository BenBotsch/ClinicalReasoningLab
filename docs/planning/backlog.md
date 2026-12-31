# Backlog

This file lists all features of ClinicalReasoningLab. The feature files contain scope, acceptance criteria and tests. The next feature is [CL-01-01](features/CL-01-01-clinical-interview-fixtures.md). It is ready, because [RK-01-06](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-01-06-schema-export-and-compatibility.md) in ResearchKit is done.

`ready` means that all dependencies are done. `idea` means that the feature needs a separate decision before it is planned. The order within an epic follows the dependencies. Dependencies between features are binding, those between epics give orientation. The [roadmap](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/roadmap.md) shows the order across all repositories.

## [CL-01](epics/CL-01-patient-model.md) Synthetic simulator and FHIR adapter

Provide virtual patients whose hidden facts are frozen and strictly separated from the interviewing model.

| Feature | Title | Status | Priority | Depends on |
|---|---|---|---|---|
| [CL-01-01](features/CL-01-01-clinical-interview-fixtures.md) | Constructed clinical interview fixtures | done | p1 | RK-01-06 |
| [CL-01-02](features/CL-01-02-deterministic-patient.md) | Deterministic patient simulator | planned | p1 | CL-01-01, CL-01-06, RK-02-06, RK-04-04 |
| [CL-01-03](features/CL-01-03-visibility-and-as-of.md) | Visibility rules and as-of date | planned | p1 | CL-01-02 |
| [CL-01-04](features/CL-01-04-fhir-adapter.md) | FHIR R4 adapter | planned | p1 | CL-01-03 |
| [CL-01-05](features/CL-01-05-versioned-replay.md) | Replay an encounter with versioned observations | planned | p1 | CL-01-03 |
| [CL-01-06](features/CL-01-06-package-and-local-cli.md) | Installable package and local command line | in_progress | p1 | CL-01-01, RK-02-06 |
| [CL-01-07](features/CL-01-07-ddxplus-adapter.md) | DDXPlus adapter for standardised questions and answers | planned | p1 | CL-01-03 |

## [CL-02](epics/CL-02-question-policies.md) Question policies and escalation

Find out which follow-up question avoids the most omissions.

| Feature | Title | Status | Priority | Depends on |
|---|---|---|---|---|
| [CL-02-01](features/CL-02-01-escalation-rules.md) | Escalation before any optimisation | planned | p1 | CL-01-03 |
| [CL-02-02](features/CL-02-02-fixed-and-tree.md) | Fixed questionnaire and decision tree | planned | p1 | CL-02-01 |
| [CL-02-03](features/CL-02-03-adaptive-policies.md) | Bayesian information gain and constrained language model | planned | p1 | CL-02-02 |
| [CL-02-04](features/CL-02-04-omission-report.md) | Omission report after 3, 5 and 10 questions | planned | p1 | CL-02-03, CL-02-06 |
| [CL-02-05](features/CL-02-05-two-interviews-demo.md) | Demo with two interviews with one hidden profile | planned | p1 | CL-02-04 |
| [CL-02-06](features/CL-02-06-intake-protocol.md) | Frozen protocol for the clinical intake pilot | planned | p1 | CL-01-03 |
| [CL-02-07](features/CL-02-07-adjudicated-checklist.md) | Independent annotation of the reference checklist | idea | p2 | CL-01-01 |

## [CL-03](epics/CL-03-hypotheses-and-report.md) Hypotheses and report check

Draft a report in which each sentence can be traced to an observation, a source or an explicit hypothesis.

| Feature | Title | Status | Priority | Depends on |
|---|---|---|---|---|
| [CL-03-01](features/CL-03-01-case-similarity.md) | Similarity with missing modalities | planned | p2 | CL-02-04 |
| [CL-03-02](features/CL-03-02-hypothesis-baselines.md) | Hypothesis baselines and small language models | planned | p2 | CL-03-01 |
| [CL-03-03](features/CL-03-03-report-draft.md) | Report draft with sentence-level sources | planned | p2 | CL-03-02 |
| [CL-03-04](features/CL-03-04-mutation-suite.md) | Mutation suite for report errors | planned | p2 | CL-03-03 |
| [CL-03-05](features/CL-03-05-two-way-report-audit.md) | Two-way audit for omissions and unsupported statements | planned | p2 | CL-03-03 |

## [CL-04](epics/CL-04-signal-or-image.md) Optional signal or image track

Add one further modality without inventing findings for cases that lack it.

| Feature | Title | Status | Priority | Depends on |
|---|---|---|---|---|
| [CL-04-01](features/CL-04-01-ecg-track.md) | ECG track with PTB-XL | planned | p3 | CL-03-04 |
| [CL-04-02](features/CL-04-02-image-track.md) | Small image tests with MedMNIST | idea | p3 | CL-03-04 |
| [CL-04-03](features/CL-04-03-restricted-research-track.md) | Separate track for restricted sources | idea | p3 | CL-04-01 |
| [CL-04-04](features/CL-04-04-german-documents.md) | German synthetic documents with GraSCCo | idea | p3 | CL-03-04 |

## Dependencies on other repositories

| Feature | Repository | Title |
|---|---|---|
| [RK-01-06](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-01-06-schema-export-and-compatibility.md) | ResearchKit | Schema export with valid, invalid and older examples |
| [RK-02-06](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-02-06-cli.md) | ResearchKit | Command line for validate, run and compare |
| [RK-04-04](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-04-04-answer-simulator.md) | ResearchKit | Answer simulator for fair comparison |
