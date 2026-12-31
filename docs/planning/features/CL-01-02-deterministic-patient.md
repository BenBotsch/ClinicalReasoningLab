---
id: CL-01-02
title: "Deterministic patient simulator"
epic: CL-01
status: done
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

- [x] The same question returns a consistent answer
- [x] A paraphrase adds no new fact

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
- 2026-12-31: `SimulatedPatient`, the use case `ask_patient` and the check of a paraphrase were added with [ADR-009](../../adr/ADR-009-simulated-patient.md), which needs the confirmation of the maintainer. `test_consistent_answer` asks for every concept of all 12 episodes in two orders and with a second simulator. `test_paraphrase_adds_no_fact` uses a scripted double that adds a symptom, and further cases change a value, a unit, a negation, a time or the certainty. All checks passed locally on Windows with Python 3.12 and 3.13 and on Linux with Python 3.12, with 207 tests each. Thirty-eight defects were built into copies of the code. The first run missed three of them because of gaps in the tests, and one defect was not valid code. After the correction, the tests found all of them.
- 2026-12-31: The packages of ResearchKit moved to the commit `67e3178`, whose CI run passed. The testkit and the interview package are now needed at runtime. The code of the runner and the contracts is unchanged between both commits. ResearchKit itself needed no change.
- 2026-12-31: Known limits. No language model is connected, so no paraphrase of a real model was checked and the share of rejected sentences is unmeasured. The check compares words and rejects every synonym. The simulator already leaves out what was not known at the as-of date, because no component may see future observations. The other components and the separation of the stores remain in CL-01-03. A strategy in the same process could still read the memory or the files. Time and memory were not measured. Baseline, model, memory limit and cancellation of the definition of done do not apply, because the feature compares no method and writes no files. No CI run exists yet for this change, because it was not pushed.
- 2026-12-31: The maintainer accepted ADR-009.
