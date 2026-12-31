---
id: CL-01-06
title: "Installable package and local command line"
epic: CL-01
status: done
priority: p1
owner: unassigned
depends_on: [CL-01-01, RK-02-06]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CL-01-06 Installable package and local command line

Epic [CL-01](../epics/CL-01-patient-model.md) Synthetic simulator and FHIR adapter

## Goal

Create the package in which all later features live and run one constructed case from the command line.

## Scope

- `pyproject.toml`, `uv.lock` and the layout from the [architecture](../../architecture/overview.md)
- Use cases `run_case` and `compare` behind a local command line
- Composition root in `bootstrap/` as the only place that creates concrete clients
- CI that builds the package and installs it in a fresh environment on Windows and Ubuntu

## Not in scope

The limits of the epic apply. The export of reports belongs to [CL-03-03](CL-03-03-report-draft.md). HTTP API, benchmark workflow and release workflow are not part of this feature.

## Acceptance

- [x] A fresh clone runs one constructed case on a CPU without network access and without a private key
- [x] The domain layer imports no vendor SDK, no database and no interface code
- [x] No local workspace import hides a missing wheel
- [x] The same contract tests run against the test double and the ResearchKit implementation

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `installed_wheel_runs_case`
- `domain_import_boundary`
- `contract_double_and_real`

## Expected artifacts

- `pyproject.toml` and `uv.lock`
- `src/clinicalreasoninglab/`
- `apps/cli/`
- `.github/workflows/`

## Depends on

- [CL-01-01](CL-01-01-clinical-interview-fixtures.md) Constructed clinical interview fixtures
- [RK-02-06](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-02-06-cli.md) Command line for validate, run and compare

## Source

[Sections 3, 6 and 7](../../source/clinicalreasoninglab-guide.md) of the repository guide.

## History

- 2026-12-31: Created from the repository guide. No implementation and no measurement yet.
- 2026-12-31: Added the package, the command line with `run-case` and `compare`, and a CI matrix for Ubuntu and Windows. The import rules and the module paths are in [ADR-008](../../adr/ADR-008-package-layout.md), and the source of ResearchKit is in [ADR-007](../../adr/ADR-007-researchkit-commit.md). Both wait for the maintainer.
- 2026-12-31: The named tests are `test_installed_wheel_runs_case`, `test_domain_import_boundary` and `test_contract_double_and_real`, which exists for the case runner and for the comparison. The wheel test builds the wheel from the source archive, installs it with the locked dependencies into an empty environment, refuses every socket of the process and runs outside the repository.
- 2026-12-31: On Windows with Python 3.12.7, 121 tests, ruff, mypy, the planning check, the fixture check and pip-audit passed. On Ubuntu under WSL with Python 3.12.15, the same checks except pip-audit passed with 118 tests, before three tests for the exit code were added. There, `intake-01` also ran in a network namespace without a connection. The commands of the README worked in a fresh local clone on Windows. The workflow itself has not run on GitHub yet.
- 2026-12-31: Of 15 faults that were injected into the code, 14 were noticed at first. The exit code of a failed case had no test, which was added. A missing dependency and a missing package in the wheel were both noticed by the wheel test.
- 2026-12-31: Negative finding. The exported runner of ResearchKit cannot run a single development case, because it needs a protocol, a split and a dataset that permits evaluation. The adapter therefore uses functions that `bb_bench` does not export.
- 2026-12-31: Known limits. The only strategy asks no question, and no escalation rule is evaluated. `compare` was tested with a small arithmetic dataset of ResearchKit, because this repository has no scored run. The strategy runs in a process that could open the episodes and the labels, which CL-01-03 has to prevent. Python 3.13 is permitted and was not tested. Nothing has been measured.
- 2026-12-31: Effect on ResearchKit. No file was changed. An exported function that runs one case without a study would remove the dependence on inner modules.
- 2026-12-31: Points of the definition of done that do not apply are the published result, the split, migration and the model card, because there is no measurement, model or earlier version yet. An interruption by the user is not handled, because nothing is stored.
- 2026-12-31: The maintainer accepted ADR-007 and ADR-008.
- 2026-12-31: The [CI run](https://github.com/BenBotsch/ClinicalReasoningLab/actions/runs/53039746743) of commit `3a18673` passed on `ubuntu-24.04` and `windows-2025`, including all 121 tests and pip-audit. The feature was closed.
