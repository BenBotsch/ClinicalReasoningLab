---
id: CL-01-02
title: "Deterministic patient simulator"
epic: CL-01
status: planned
priority: p1
owner: unassigned
depends_on: [CL-01-01, CL-01-06, RK-02-06, RK-04-04]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CL-01-02 Deterministic patient simulator

Epic [CL-01](../epics/CL-01-patient-model.md) Synthetic simulator and FHIR adapter

## Goal

Answer the same question consistently from frozen facts.

## Scope

- Answer service as the only component with access to the hidden facts
- Optional language model that varies the wording only

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] The same question returns a consistent answer
- [ ] A paraphrase adds no new fact

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `consistent_answer`
- `paraphrase_adds_no_fact`

## Expected artifacts

- `src/clinicalreasoninglab/domain/patient_sim/`

## Depends on

- [CL-01-01](CL-01-01-clinical-interview-fixtures.md) Constructed clinical interview fixtures
- [CL-01-06](CL-01-06-package-and-local-cli.md) Installable package and local command line
- [RK-02-06](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-02-06-cli.md) Command line for validate, run and compare
- [RK-04-04](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-04-04-answer-simulator.md) Answer simulator for fair comparison

## Source

[Chapter 6](../../source/06-clinicalreasoninglab.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: CL-01-06 added as a dependency, because the simulator needs the package.
- 2026-12-31: Path of the artifact changed with CL-01-06, see [ADR-008](../../adr/ADR-008-package-layout.md). The scope is unchanged.
