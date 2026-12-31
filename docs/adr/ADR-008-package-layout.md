# ADR-008 Layers and module paths of the package

Status: accepted

Date: 2026-12-31

## Context

The repository guide names a folder per module, while older features named single files and a folder `plugins/`. The first package has to settle this.

## Decision

- Each module of the domain is a folder below `domain/`, as in the [architecture](../architecture/overview.md). The similarity of cases becomes the additional folder `domain/similarity/`.
- Rules and question policies that need no foreign library belong to `domain/interview_policy/`. A policy with a language model belongs to `adapters/local_llm/`. There is no folder `plugins/`.
- `domain`, `ports` and `application` import only each other from the outside to the inside and a short list of modules from the standard library. An addition to this list is a decision.
- Adapters import neither use cases nor the composition root. Only `bootstrap/` imports adapters.
- The command line is the package `clinicalreasoninglab_cli` in `apps/cli/`. It belongs to the same wheel and gets all use cases from `bootstrap/`.
- An interview gets an `Opening`, which has no field for a hidden fact. The patient group stays with the runner.

## Consequences

A test reads the imports of each file. It does not see an import through `__import__` and does not separate processes. The adapter for the episodes reads the whole file, including the hidden facts, and passes on the opening only. The process of a strategy could still open the file or the labels, until [CL-01-03](../planning/features/CL-01-03-visibility-and-as-of.md) separates the stores.

## Origin

The layers come from the repository guide. The list of permitted imports, the command line in the same wheel and the paths of the older features are new. The maintainer accepted them on 31 December 2026.
