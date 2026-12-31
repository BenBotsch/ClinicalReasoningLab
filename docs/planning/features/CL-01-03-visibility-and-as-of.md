---
id: CL-01-03
title: "Visibility rules and as-of date"
epic: CL-01
status: done
priority: p1
owner: unassigned
depends_on: [CL-01-02]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CL-01-03 Visibility rules and as-of date

Epic [CL-01](../epics/CL-01-patient-model.md) Synthetic simulator and FHIR adapter

## Goal

Show each component only what it may know at that time.

## Scope

- Five data areas with their visibility
- Filter by `as_of`
- Reference diagnosis and required list in a store that only the scorer can read

## Not in scope

The limits of the epic apply.

## Acceptance

- [x] An observation after the as-of date is never visible
- [x] The model process cannot read the reference store

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `no_future_observation`
- `reference_store_denied`

## Expected artifacts

- `docs/architecture/overview.md`

## Depends on

- [CL-01-02](CL-01-02-deterministic-patient.md) Deterministic patient simulator

## Source

[Chapter 6](../../source/06-clinicalreasoninglab.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Implemented with [ADR-010](../../adr/ADR-010-strategy-process.md), which needs the confirmation of the maintainer. `read_episode` applies the as-of date for every adapter. A strategy runs in its own process that can read installed code only, and `ReferenceFiles` turns its process into a scorer. `test_no_future_observation` compares all 12 episodes with their files, and three stored versions are later than the as-of date. `test_reference_store_denied` runs 23 attempts, for example relative paths, links, copies, other processes and the adapters themselves. The committed file of `intake-01` and all three label files are denied as well.
- 2026-12-31: All checks passed locally on Windows with Python 3.12 and 3.13 and on Linux with Python 3.12, with 239 tests each. Thirty-eight defects were built into copies of the code. The first run missed five of them. Four were gaps in the tests, which were closed. The fifth has no effect on Windows, where another rule refuses the same call, and the tests on Linux find it.
- 2026-12-31: Of the five data areas, the patient, the current visit and the reference are enforced. Comparable cases and report drafts do not exist yet, so their rows in the architecture remain rules. The port `RecordPort.as_of` belongs to CL-01-05.
- 2026-12-31: Known limits. The guard sees only what Python reports. Native code and hostile code with the rights of the same user are not stopped. `research run` of ResearchKit does not use the guard, which CL-02-06 has to solve. A strategy with a model file, a cache or a question to the patient needs an extension. There is no time limit for a case. ResearchKit needed no change. Time and memory were not measured, although each case now starts an interpreter. Baseline, model and memory limit of the definition of done do not apply, because the feature compares no method and loads no model. A strategy that ends its process early leads to a failed case and is tested. No CI run exists yet for this change, because it was not pushed.
- 2026-12-31: The maintainer accepted ADR-010.
