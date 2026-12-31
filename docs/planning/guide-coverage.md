# Coverage of the repository guide

This table shows where each section of the [repository guide](../source/clinicalreasoninglab-guide.md) is maintained. Rules that apply to all labs are maintained in ResearchKit and are linked instead of copied.

| Section of the guide | Maintained in |
|---|---|
| Introduction and guiding question | [README](../../README.md), [experiments](../research/experiments.md) |
| 1 Goal and first demo | [README](../../README.md), [CL-02-05](features/CL-02-05-two-interviews-demo.md) |
| 1 Internal data and adapters | [Architecture](../architecture/overview.md), [CL-01-04](features/CL-01-04-fhir-adapter.md), [CL-01-07](features/CL-01-07-ddxplus-adapter.md) |
| 1 Experiments C1 to C3, metrics, extensions, literature | [Experiments](../research/experiments.md), [register](../research/register.md), features of CL-02 to CL-04, [CL-04-04](features/CL-04-04-german-documents.md) for GraSCCo |
| 1 Acceptance and legal limits | [README](../../README.md), [CL-02-01](features/CL-02-01-escalation-rules.md), [CL-03-04](features/CL-03-04-mutation-suite.md) |
| 2 Available information, audit and reference test | [Observation versions and report audit](../architecture/observation-versions-and-audit.md), [CL-01-05](features/CL-01-05-versioned-replay.md), [CL-03-05](features/CL-03-05-two-way-report-audit.md) |
| 2 Expert acceptance | [Experiments](../research/experiments.md), [CL-02-07](features/CL-02-07-adjudicated-checklist.md) |
| 3 Boundaries, modules, layout and interface | [Architecture](../architecture/overview.md), [CL-01-06](features/CL-01-06-package-and-local-cli.md) |
| 3 Design patterns | [ResearchKit architecture](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/architecture/overview.md) |
| 4 Study plan | [Study plan](../research/study-plan.md), [CL-02-06](features/CL-02-06-intake-protocol.md) |
| 4 Data model, metric format, API, CLI, MCP, run states and database | [ResearchKit contracts](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/architecture/data-contracts.md) |
| 4 Adaptive interviews | [ResearchKit interviews](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/architecture/adaptive-interviews.md) |
| 5 Benchmark, statistics and new methods | [ResearchKit benchmarks](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/architecture/benchmarking.md), local rules in the [study plan](../research/study-plan.md), stress tests in [CL-02-04](features/CL-02-04-omission-report.md) |
| 5 Research register | [Register rules](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/research/register-process.md), [local register](../research/register.md) |
| 6 Operation, threats, CI and recovery | [ResearchKit operations](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/architecture/operations-and-security.md) |
| 7 Epics | [Backlog](backlog.md) and the four epic files |
| 7 First issue | [CL-01-05](features/CL-01-05-versioned-replay.md) |
| 7 Instructions for coding agents | [AGENTS.md](../../AGENTS.md) |
| 7 Definition of done | [Definition of done](definition-of-done.md) |
| 7 Release report | [Report template](../research/report-template.md) |

## Differences between the guide and the plan

| Topic | Guide | Plan of this repository |
|---|---|---|
| ID of the first issue | CL-01-01 is the replay of an encounter | CL-01-01 stays with the fixtures, because IDs never change. The replay is CL-01-05 |
| Question policies in CL-02 | The epic table names three | Experiment C1 and the features cover four |
| Backlog folder | `docs/backlog/` | `docs/planning/` |
| Constructed cases | `data/fixtures/` | `data/synthetic_examples/`, as in [AGENTS.md](../../AGENTS.md) |
| Module paths | Folders per module, such as `domain/interview_policy/` | Older features name single files such as `domain/escalation.py` and the folder `plugins/`. [CL-01-06](features/CL-01-06-package-and-local-cli.md) has to settle this when it creates `src/` |
| Issue labels | `type:feature`, `scope:clinicalreasoninglab`, `priority:high` | Feature files carry epic, status and priority. The labels are not used, because planning happens in files |
| Benchmark and release workflows | `benchmark.yml` and `release.yml` | Shown in the target layout, but no feature plans them yet |
| HTTP API of the lab | `apps/api/` | Shown in the target layout, but no feature plans it yet |
