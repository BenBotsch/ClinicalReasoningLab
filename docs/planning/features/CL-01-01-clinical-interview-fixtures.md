---
id: CL-01-01
title: "Constructed clinical interview fixtures"
epic: CL-01
status: done
priority: p1
owner: unassigned
depends_on: [RK-01-06]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CL-01-01 Constructed clinical interview fixtures

Epic [CL-01](../epics/CL-01-patient-model.md) Synthetic simulator and FHIR adapter

## Goal

Supply the second real use case that the shared interview module in RK-04 needs.

## Scope

- Constructed episodes with observations, missing facts and states
- Episodes with missing units and with contradictory statements for the stress tests
- Required information and escalation cases as separate files
- Patient group as split unit

## Not in scope

The limits of the epic apply.

## Acceptance

- [x] No fixture contains real patient data
- [x] Missing expert annotation is stated in the data card
- [x] The fixtures are usable before RK-04 exists

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `fixture_schema`
- `no_reference_in_episode`

## Expected artifacts

- `data/synthetic_examples/`
- `data/labels/`
- `data/manifests/clinicalreasoninglab-fixtures.json`
- `scripts/validate_fixtures.py`
- `DATA_CARD.md`

## Depends on

- [RK-01-06](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-01-06-schema-export-and-compatibility.md) Schema export with valid, invalid and older examples

## Source

[Chapter 6](../../source/06-clinicalreasoninglab.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Set to ready, because RK-01-06 is done in ResearchKit.
- 2026-12-31: Episodes for the stress tests added from the repository guide.
- 2026-12-31: Added 12 constructed episodes of 10 patient groups, three label files, a manifest and `scripts/validate_fixtures.py`. The tests `test_fixture_schema` and `test_no_reference_in_episode` cover the named criteria. The format and its assumptions are in [ADR-006](../../adr/ADR-006-intake-fixtures.md), which waits for the maintainer.
- 2026-12-31: On Windows with Python 3.12.7, 41 tests, the planning check and the fixture check passed. Each of the 39 rules of the fixture check was disabled once. At first 23 of them were not noticed, so tests were added, and then all 39 were noticed. The contract code of ResearchKit accepts the manifest and yields the same digest. That comparison ran locally and is not part of CI. The changed state has not run on Linux or in the GitHub CI yet.
- 2026-12-31: Negative finding. The first draft of `intake-11` had a required concept without any answer at the as-of date. The case was corrected, and the check now rejects this.
- 2026-12-31: Known limits. The separation of the readers is a rule and not enforced before CL-01-03. No clinical expert has reviewed the cases. Nothing has been measured.
- 2026-12-31: Effect on ResearchKit. The fixtures supply the clinical use case for RK-04-01. The state `contradictory` is derived from two statements and not stored, so the projection there has to compute it. No file in ResearchKit was changed.
- 2026-12-31: Points of the definition of done that do not apply are the CPU demo, the baseline, cancellation, the memory limit, the published result, the built package, migration, the short demo and the model card, because there is no program, model or earlier version yet.
- 2026-12-31: The maintainer accepted ADR-004 and ADR-006 and the feature was closed.
