---
id: CL-01-06
title: "Installable package and local command line"
epic: CL-01
status: in_progress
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

- [ ] A fresh clone runs one constructed case on a CPU without network access and without a private key
- [ ] The domain layer imports no vendor SDK, no database and no interface code
- [ ] No local workspace import hides a missing wheel
- [ ] The same contract tests run against the test double and the ResearchKit implementation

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
