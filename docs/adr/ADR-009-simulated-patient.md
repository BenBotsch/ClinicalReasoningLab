# ADR-009 Simulated patient and wording of its answers

Status: accepted

Date: 2026-12-31

## Context

The patient must give the same answer to the same question, and a language model may vary the wording without adding a fact. The guide does not say how this is checked. ResearchKit provides hidden facts and their answers in `bb-research-testkit`.

## Decision

- `SimulatedPatient` is the only implementation of `PatientPort`. It builds the hidden facts of ResearchKit from an episode and returns the statements about one concept. The facts are read with the first question and stay in memory.
- The patient knows only the latest revision that was available at the as-of date, as in [ADR-004](ADR-004-observation-versions.md). [CL-01-03](../planning/features/CL-01-03-visibility-and-as-of.md) applies this rule to the other components and separates the stores.
- A number and its unit form one value in ResearchKit, `{"value": 3, "unit": "d"}`. A missing unit is `null`.
- A concept that the episode does not mention leads to `not_collected`.
- The structured answer belongs in the record of an interview. The text is only its display. The plain text is German and comes from a fixed table of labels.
- A paraphraser gets the plain text and the language and nothing else. Its text is used only if it consists of the words of the plain text and a short list of filler words, contains the whole label and keeps all values in their order. Otherwise the plain text is used.
- `bb-research-testkit` and `bb-research-interview` become dependencies of the package. Only adapters import them. All four packages come from one commit, as in [ADR-007](ADR-007-researchkit-commit.md).

## Alternatives

A second language model could judge whether two sentences mean the same. Its judgement could be wrong or change, so it cannot guarantee anything. A free text without a check would be more natural, but an interview strategy could read an invented symptom in it.

## Consequences

The check does not understand language. It rejects many harmless sentences, for example each synonym, so the possible variation is small. A new filler word can weaken the check and needs a test.

An error of the paraphraser ends the call. A misspelled concept looks like a missing fact. The labels are translations for software tests and have not been reviewed by a clinical expert.

The facts stay in the memory of the process. A strategy in the same process could still reach them or the files.

## Origin

The guide demands frozen facts and a model that varies the wording only. All other choices were made during CL-01-02. The maintainer accepted them on 31 December 2026.
