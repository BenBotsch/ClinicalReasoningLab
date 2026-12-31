<div align="center">

# ClinicalReasoningLab

**Simulated clinical interviews with auditable evidence, longitudinal patient records and independently scored report drafts.**

[![CI](https://github.com/BenBotsch/ClinicalReasoningLab/actions/workflows/checks.yml/badge.svg?branch=develop)](https://github.com/BenBotsch/ClinicalReasoningLab/actions/workflows/checks.yml)
![Python 3.12 and 3.13](https://img.shields.io/badge/Python-3.12_%7C_3.13-3776ab?logo=python&logoColor=white)
![Not a medical device](https://img.shields.io/badge/medical_device-no-4b5563)
![Constructed data only](https://img.shields.io/badge/data-constructed_only-4b5563)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

[Results](#results) · [Limits](#limits) · [Documentation](docs/README.md) · [Portfolio](https://portfolio.bennybotsch.workers.dev/en/)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/banner-dark.svg">
  <img alt="The planned interview in five steps: a virtual patient with a hidden profile, questions on a limited budget, rules that escalate or stop, a report draft with sources and an independent score of the omissions" src="docs/readme/banner.svg">
</picture>

</div>

ClinicalReasoningLab examines which follow-up question avoids the most omissions. A virtual patient
knows more than the first description reveals. Different interview strategies question the same
hidden profile, and an independent scorer compares the results.

> **Status.** This repository contains the plan, constructed episodes with separate labels and a
> package with a simulated patient that answers single questions. There is no question policy yet,
> and nothing has been measured. The project is no medical device, gives no medical advice and
> contains no real patient data.

## Contents

- [Overview](#overview)
- [How it works](#how-it-works)
- [Installation](#installation)
- [Usage](#usage)
- [Results](#results)
- [Limits](#limits)
- [Project layout](#project-layout)
- [Development](#development)
- [License](#license)

## Overview

- **Hidden reference.** A strategy runs in its own process and receives only the start of a visit. It
  cannot open the episodes or the labels through Python.
- **Rules first.** Mandatory and escalation rules are to run before any optimisation and are never
  relaxed to improve a score. They are not implemented yet.
- **Constructed data only.** The repository holds constructed or generated data, never real patient
  data and nothing derived from MIMIC.
- **No clinical claim.** No result is described as clinically validated.

| Part | Where |
|---|---|
| 12 constructed intake episodes of 10 patient groups | `data/synthetic_examples/intake/` |
| Labels for the scorer, not reviewed by an expert | `data/labels/` |
| Simulated patient and visibility rules | `src/clinicalreasoninglab/` |
| Command line for one case and for the comparison of two runs | `apps/cli/` |
| Record, visibility and report design | [docs/architecture/overview.md](docs/architecture/overview.md) |
| Strategies and metrics | [docs/research/experiments.md](docs/research/experiments.md) |

## How it works

### What runs today

```mermaid
flowchart LR
    EP["Episodes"] --> RE["Filter by as-of date"]
    RE --> OP["Start of the visit"]
    RE --> PA["Simulated patient"]
    OP --> ST["Process of the strategy"]
    ST --> PR["Prediction"]
    LA["Reference store"] --> SC["Scorer, planned"]
    PR --> SC
```

A run gives the strategy only the reason for the visit, the language and the as-of date. The only
strategy asks no question and is the control that later question policies have to improve on. The
simulated patient answers a single question from the facts that were known at the as-of date.

The strategy process refuses every file outside the installed code, starts no program and has no
network. This stops mistakes and ordinary attempts, while hostile code needs a separate account or a
container. [ADR-010](docs/adr/ADR-010-strategy-process.md) lists all limits.

### Planned first demo

The visitor compares two interviews with the same hidden patient profile. After the end, omitted
questions, unsupported findings and differences between hypotheses and actual observations become
visible.

```mermaid
sequenceDiagram
    participant P as Patient model
    participant I as Interview
    participant G as Domain rules
    participant R as Report
    participant E as Scorer
    P->>I: Released initial data
    I->>G: Observations so far
    alt Escalation rule active
        G->>R: Reason for stop and handover
    else Interview permitted
        loop Until budget or stop
            I->>P: Permitted question
            P->>I: Available answer
            I->>G: Check mandatory fields and stop
        end
        I->>R: Released facts and hypotheses
    end
    R->>E: Draft with sources
    P->>E: Hidden reference after completion
```

### Planned strategies

A fixed order of questions is compared with a decision tree, Bayesian information gain and a
constrained language model. A required escalation ends the dialogue immediately, and leaving out
mandatory questions is never rewarded. A deterministic simulator manages the state of a case, and an
optional language model only varies the wording without adding facts.

### Visibility

| Data area | Visible to | Check | State |
|---|---|---|---|
| Patient simulator | Answer service only | Facts are frozen and the same question gets a consistent answer | enforced |
| Current visit | Interview and report | Only observations known by the as-of date | enforced, no report yet |
| Reference diagnosis and required list | Scorer only | Storage separated from the model process | enforced |
| Comparable cases | Released training cohort only | Not the same patient and no later information | rule only |
| Report draft | Review view | Each sentence leads to an observation, a source or an explicit hypothesis | rule only |

## Installation

The project needs Python 3.12 or 3.13, [uv](https://docs.astral.sh/uv/) and access to GitHub,
because the ResearchKit packages are installed from one commit of its repository.

```sh
git clone https://github.com/BenBotsch/ClinicalReasoningLab.git
cd ClinicalReasoningLab
uv sync --frozen --no-dev
```

## Usage

**Run one constructed case.** The run uses a CPU, no network and no key.

```sh
uv run --frozen --no-dev clinicalreasoninglab run-case intake-01
```

```text
{
  "episode_id": "intake-01",
  "status": "ok",
  "output": {
    "observations": [],
    "questions": [],
    "reason": "Husten seit einigen Tagen"
  },
  "reason_code": null,
  "notice": "Constructed case. No question was asked. No escalation rule was evaluated. This is no medical advice."
}
```

**Ask the simulated patient.** The same question always gets the same answer. The second answer
shows a contradiction between the patient and a form. No language model is connected, and
[ADR-009](docs/adr/ADR-009-simulated-patient.md) describes the check of a paraphrase and its limits.
Save the lines as `ask.py` in the repository root and run `uv run --frozen --no-dev python ask.py`.

```python
from pathlib import Path

from clinicalreasoninglab.bootstrap.local import build_ask_patient

ask = build_ask_patient(Path("data/synthetic_examples/intake"))
print(ask("intake-09", "fever").text)  # Fieber: nein.
print(ask("intake-09", "symptom_duration").text)
# Dauer der Beschwerden: 3 Tage. Dauer der Beschwerden: 10 Tage.
```

**Compare two scored runs.** `clinicalreasoninglab compare A B` compares two scored runs of
ResearchKit from the folder `runs/`. This repository contains no such run yet.

## Results

There is no question policy yet, so there are no results. A value is published only with a
reproducible command and a result file. The experiments define these metrics, and none of them has
been measured.

| Metric | Definition | Value |
|---|---|---|
| Required evidence recall@5 | Share of supported required information after five questions, averaged per case | not measured |
| Critical omission rate | Cases with at least one omitted critical piece of information among the cases annotated for it | not measured |
| Unsupported finding rate | Unsupported observation sentences divided by all claimed observation sentences | not measured |
| Top-3 recall | Correct simulation reference among three hypotheses, separate from report quality | not measured |
| Burden and coverage | Questions, repetitions, aborts, correct escalations and abstentions | not measured |
| Interview recall | Share of the required concepts that are known after a number of questions | not measured |
| Writing loss | Share of the collected required concepts that the report does not support correctly | not measured |

Without independent expert annotation, later results are labelled as coverage of the simulator or
schema. A rating by a model alone does not establish medical validity.

### A constructed case

The 12 intake episodes belong to 10 patient groups, so they are never 12 independent cases. A
language model wrote the episodes and labels on behalf of the maintainer. The episode `intake-09`
shows how a record states missing and contradicting information.

| Field | Content |
|---|---|
| As of | 2026-03-16 10:00 UTC |
| Reason for the visit | Frequent nosebleeds |
| Reported by the patient | Nosebleed for 3 days, use of anticoagulants, easy bruising |
| Denied by the patient | Known allergy, fever, headache, chest pain at rest, severe breathing difficulty and loss of consciousness |
| Stated in a form | Duration of 10 days, no use of anticoagulants |
| Missing | Alcohol use (declined) and family history of bleeding (unknown) |

## Limits

All acceptance tests are software tests and no clinical approval. Before any real use, the intended
purpose, [GDPR, in particular Art. 9](https://eur-lex.europa.eu/eli/reg/2016/679/oj/deu) and
[MDCG 2019-11 Rev. 1](https://health.ec.europa.eu/system/files/2025-06/mdcg_2019_11_en.pdf) need a
separate assessment.

No clinical expert has reviewed the constructed episodes and labels, and the concepts that trigger a
stop are invented for software tests. They are no medical guidance. The manifest permits development
only, so a measurement needs its own frozen data. Escalation rules, question policies, the scorer and
the report draft do not exist yet. The external sources in the [data card](DATA_CARD.md) stay blocked
until a manifest records origin, licence, permitted use and digest.

## Project layout

```text
apps/cli/  command line
src/       package with domain, application, ports, adapters and composition root
data/      constructed episodes, labels and their manifest
tests/     unit, contract and integration tests
scripts/   checks of the fixtures and the planning files
docs/      architecture, decisions, planning, research and this README's banner
```

## Development

```sh
uv sync --frozen
uv run --frozen ruff check .
uv run --frozen ruff format --check .
uv run --frozen mypy
uv run --frozen pytest
uv run --frozen python scripts/validate_planning.py
uv run --frozen python scripts/validate_fixtures.py
```

CI runs these checks on Ubuntu and Windows and audits the dependencies. Work happens on `develop`,
`main` contains releases, and [CONTRIBUTING.md](CONTRIBUTING.md) describes the steps. The
documentation covers the [architecture](docs/architecture/overview.md), the
[observation versions and the report audit](docs/architecture/observation-versions-and-audit.md), the
[experiments](docs/research/experiments.md), the [research register](docs/research/register.md), the
[data card](DATA_CARD.md), the [backlog](docs/planning/backlog.md) with 4 epics and 23 features and
the [decisions](docs/adr/README.md). Contracts, benchmark rules and the roadmap across all
repositories live in [ResearchKit](https://github.com/BenBotsch/ResearchKit). Rules for contributors
and coding agents are in [AGENTS.md](AGENTS.md).

## License

The code is available under the [MIT license](LICENSE). Datasets, models and papers keep their own
terms.
