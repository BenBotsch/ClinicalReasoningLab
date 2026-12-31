# ClinicalReasoningLab

**Simulated clinical interviews with auditable evidence, longitudinal patient records and independently scored report drafts.**

ClinicalReasoningLab examines which follow-up question avoids the most omissions. A virtual patient knows more than the first description reveals. Different interview strategies question the same hidden profile, and an independent scorer compares the results.

> **Status.** This repository contains the plan, constructed episodes with separate labels and a package with a simulated patient that answers single questions. There is no question policy yet, and nothing has been measured. The project is no medical device, gives no medical advice and contains no real patient data.

## First demo

The visitor compares two interviews with the same hidden patient profile. After the end, omitted questions, unsupported findings and differences between hypotheses and actual observations become visible.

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

## Run one constructed case

The installation needs [uv](https://docs.astral.sh/uv/) and access to GitHub. The run itself uses a CPU, no network and no key.

```sh
git clone https://github.com/BenBotsch/ClinicalReasoningLab
cd ClinicalReasoningLab
uv sync --frozen --no-dev
uv run --frozen --no-dev clinicalreasoninglab run-case intake-01
```

The command prints a JSON record with the reason for the visit and empty lists of questions and observations. It is the control that later question policies have to improve on. No escalation rule is evaluated yet. The strategy runs in its own process and cannot open the episodes or the labels through Python. [ADR-010](docs/adr/ADR-010-strategy-process.md) names the limits. `clinicalreasoninglab compare A B` compares two scored runs of ResearchKit from the folder `runs/`. This repository contains no such run yet.

## Ask the simulated patient

```python
from pathlib import Path

from clinicalreasoninglab.bootstrap.local import build_ask_patient

ask = build_ask_patient(Path("data/synthetic_examples/intake"))
print(ask("intake-09", "fever").text)  # Fieber: nein.
print(ask("intake-09", "symptom_duration").text)
# Dauer der Beschwerden: 3 Tage. Dauer der Beschwerden: 10 Tage.
```

The same question always gets the same answer. The second one shows a contradiction between the patient and a form. No language model is connected. [ADR-009](docs/adr/ADR-009-simulated-patient.md) describes the check of a paraphrase and its limits.

## Limits

All acceptance tests are software tests and no clinical approval. Before any real use, the intended purpose, [GDPR, in particular Art. 9](https://eur-lex.europa.eu/eli/reg/2016/679/oj/deu) and [MDCG 2019-11 Rev. 1](https://health.ec.europa.eu/system/files/2025-06/mdcg_2019_11_en.pdf) need a separate assessment.

## Documentation

- [Architecture](docs/architecture/overview.md)
- [Experiments](docs/research/experiments.md) and [research register](docs/research/register.md)
- [Data card](DATA_CARD.md)
- [Backlog](docs/planning/backlog.md) with 4 epics and 23 features
- [Decisions](docs/adr/README.md)
- [All documents](docs/README.md)

Contracts, benchmark rules and the roadmap across all repositories live in [ResearchKit](https://github.com/BenBotsch/ResearchKit).

## Licence

The code is available under the [MIT licence](LICENSE). Datasets, models and papers keep their own terms.
