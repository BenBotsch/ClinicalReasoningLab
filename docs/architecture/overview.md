# Architecture

ClinicalReasoningLab is a modular monolith whose reference store is separated from the model process. The shared interview mechanics come from ResearchKit. Mandatory questions, escalation and medical priorities stay here.

## Boundaries

The domain is independent of the interface, databases, model vendors and the network. VoiceDesk provides the pattern for extraction and rules. LexReason and this repository share the interview state, while safety rules and clinical references stay local.

```mermaid
flowchart TD
    UI["React or CLI"] --> UC["Use cases"]
    UC --> DOM["ClinicalReasoningLab domain"]
    UC --> PORT["Domain ports"]
    IMP["Adapters and strategies"] --> PORT
    BOOT["Composition root"] --> IMP
    BOOT --> UC
    UC --> RK["ResearchKit contracts"]
    RUN["Benchmark runner"] --> UC
    RUN --> SC["Separate scorer with references"]
```

The arrows show dependencies. The runner hands immutable predictions to the scorer after completion only. The model process has no access to the hidden references.

## Modules

| Module | Interface | First contract test |
|---|---|---|
| `encounter` | `RecordPort.as_of` | Future values are hidden |
| `patient_sim` | `PatientPort.answer` | A negation stays stable in the replay |
| `interview_policy` | `Policy.next_question` | A safety stop comes before optimisation |
| `report_audit` | `ReportAuditor.audit` | Omissions are counted apart from inventions |

[Observation versions and report audit](observation-versions-and-audit.md) describes the domain objects behind these interfaces.

## Target layout

Names of packages and interfaces are planning decisions. A folder is created by the feature that fills it.

```text
ClinicalReasoningLab/
  apps/{cli/,api/,web/}
  src/clinicalreasoninglab/
    domain/{encounter/,patient_sim/,interview_policy/,report_audit/,similarity/}
    application/{run_case.py,compare.py,export_report.py}
    ports/
    adapters/{synthea_fhir/,ddxplus/,local_llm/,terminology/}
    bootstrap/
  protocols/clinical.intake/v1/{protocol.yaml,metrics.yaml,splits.json}
  data/{labels/,manifests/,synthetic_examples/}
  research/{papers/,hypotheses/,ablations/,findings/}
  tests/{unit/,contracts/,integration/,regression/,e2e/}
  reports/{figures/,tables/,limitations.md}
  docs/{architecture/,adr/,examples/,planning/}
  .github/workflows/{checks.yml,benchmark.yml,release.yml}
  pyproject.toml, uv.lock, MODEL_CARD.md
```

The [coverage table](../planning/guide-coverage.md) lists where this layout differs from the guide and from older features.

## Current state

The package contains the start of a visit, six ports, the use cases `run_case`, `compare` and `ask_patient`, and the command line. [ADR-008](../adr/ADR-008-package-layout.md) names the permitted imports of each layer, and `tests/unit/test_import_boundary.py` checks them.

| Port | Implementation | Contract tests |
|---|---|---|
| `EpisodeSource` | JSON files | `tests/contracts/test_episode_source.py` |
| `CaseRunner` | Runner of ResearchKit | `tests/contracts/test_case_runner.py` |
| `RunComparer` | Comparison of ResearchKit | `tests/contracts/test_run_comparer.py` |
| `PatientPort` | Hidden facts of ResearchKit | `tests/contracts/test_patient.py` |
| `ReferenceSource` | JSON files, for the scorer only | `tests/contracts/test_reference_store.py` |
| `Paraphraser` | None yet | Test double in `tests/unit/test_wording.py` |

`run_case` gives a strategy only the reason, the language and the as-of date, and runs it in its own process ([ADR-010](../adr/ADR-010-strategy-process.md)). The only strategy asks no question. `ask_patient` answers a single question from the facts that were known at the as-of date ([ADR-009](../adr/ADR-009-simulated-patient.md)). The escalation rules and the question policies follow with their own features.

## Interface

The left column shows the dialogue, the middle shows available observations only, and the right column shows the draft with its sources. The gold view opens after completion only.

## Use of ResearchKit

The packages in use are `bb-research-contracts`, `bb-research-bench`, `bb-research-interview` and `bb-research-testkit`. The packages for evidence and uncertainty are optional. This repository keeps its own lockfile and installs published wheels instead of relative paths. Until the wheels are published, they are built from one commit ([ADR-007](../adr/ADR-007-researchkit-commit.md)). Until a package is released, its contract is tested with local test doubles. The same interface tests then run against the test double and the released implementation.

Shared interfaces are protocols with typed inputs and results. A new strategy gets an approved [entry point](https://packaging.python.org/en/latest/specifications/entry-points/), an immutable ID, a version and a contract test. Nothing is imported from arbitrary user text. A change to a shared package is tested with a mini run in each affected consumer before its release. The [uv workspace](https://docs.astral.sh/uv/concepts/workspaces/) covers the central packages only.

ResearchKit maintains the rules for [design patterns](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/architecture/overview.md), [contracts and interfaces](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/architecture/data-contracts.md), [adaptive interviews](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/architecture/adaptive-interviews.md) and [operations and security](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/architecture/operations-and-security.md).

## Internal record and FHIR

[sim-042-v2.json](../../data/synthetic_examples/sim-042-v2.json) shows the internal record. It is not a complete FHIR resource. An adapter maps measurements to [Observation](https://hl7.org/fhir/R4/observation.html), groups of findings to [DiagnosticReport](https://hl7.org/fhir/R4/diagnosticreport.html), answers to QuestionnaireResponse and origin to Provenance. LOINC is used for suitable measurement codes, UCUM for units, DICOM for images and ICD-10-GM for documented diagnoses. SNOMED CT and UMLS depend on their terms of use. OMOP is examined as a separate output layer for research networks.

## Visibility

| Data area | Visible to | Check | State |
|---|---|---|---|
| Patient simulator | Answer service only | Facts are frozen, the same question gets a consistent answer | Enforced by `SimulatedPatient` and the process of the strategy |
| Current visit | Interview and report | Only observations known by the as-of date | Enforced by `read_episode` for every adapter. The report does not exist yet |
| Reference diagnosis and required list | Scorer only | Storage separated from the model process | Enforced by `ReferenceFiles` and the process of the strategy |
| Comparable cases | Released training cohort only | Not the same patient, no later information | Rule only, no such data exists yet |
| Report draft | Review view | Each sentence leads to an observation, a source or an explicit hypothesis | Rule only, no report exists yet |

```mermaid
flowchart LR
    EP["Episodes"] --> RE["read_episode, filter by as-of date"]
    RE --> OP["Start of the visit"]
    RE --> PA["Simulated patient"]
    OP --> ST["Process of the strategy"]
    ST --> PR["Prediction"]
    LA["Reference store"] --> SC["Process of the scorer"]
    PR --> SC
```

The strategy process refuses every file outside the installed code, starts no program and has no network. This stops mistakes and ordinary attempts. Native code and a user with the same rights can still reach the files, so hostile code needs a separate account or a container. The scorer itself follows with CL-02, and `research run` does not use this guard yet. [ADR-010](../adr/ADR-010-strategy-process.md) lists all limits.

## Report

The report contains reason, history, documented observations with time and unit, open points, separate hypotheses with counterarguments and the review status. Values are rounded on display only. A later negative test must not change an earlier report. Statements without support are marked or removed. Literature, patient statement and objective measurement remain different types of evidence, and the version and scope of a guideline are recorded.

If a unit is missing, no value may be called normal or abnormal.
