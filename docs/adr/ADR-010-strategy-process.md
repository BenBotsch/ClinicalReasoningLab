# ADR-010 Own process for a strategy and one place for the as-of date

Status: accepted

Date: 2026-12-31

## Context

[ADR-001](ADR-001-isolated-reference.md) and [ADR-002](ADR-002-as-of-visibility.md) say who may see what, but not how this is enforced. Until now a strategy ran in the process that reads the episodes, and it could open every file of the repository.

## Decision

- A strategy runs in its own new process. It receives the name of its entry point, the episode ID, the seed and the visible input. The patient group and the location of the data are not passed on.
- This process can read the Python installation, the installed packages and files with the suffix of a Python module. Every other file is refused, so a new data folder is protected without being listed. Writing, moving and linking files, starting programs and using the network are refused as well.
- The guard is an audit hook of Python. The process also claims the role of a strategy in ResearchKit, so it can never become a scorer.
- `ReferenceFiles` is the only class that reads the labels. Whoever creates it turns the process into a scorer until it ends. No use case with an interview or a report gets the port `ReferenceSource`.
- `read_episode` removes every observation that was released after the as-of date and every replaced revision. All adapters read episodes through this function, so no component behind it can receive a later value.
- A strategy is named by an entry point such as `package.module:Name`. The name comes from the composition root and never from the text of a user.

## Alternatives

A list of protected folders would be shorter, but it would miss a copy or a new folder. A second user account or a container would protect against hostile code as well. Both need a setup on each computer, and the local demo is meant to run without one. ResearchKit offers `check_unreadable` for a study with such an account.

## Consequences

The guard prevents mistakes and ordinary attempts. It is no protection against hostile code, because native libraries can open files without a report to Python, and the strategy has the rights of the same user. A strategy that needs a model file, a cache or a temporary file cannot run yet. The feature that adds such a strategy has to name the additional folder. Data inside the Python installation would be readable.

Each case starts a new interpreter. There is no time limit yet, so a strategy that never ends blocks the command as before.

`research run` of ResearchKit starts strategies by itself and does not use this guard. [CL-02-06](../planning/features/CL-02-06-intake-protocol.md) has to close this gap before a study runs. A question policy needs a channel to the simulated patient, because it can no longer create one in its own process.

## Origin

The guide demands a separate store and a test for it. The means were chosen during CL-01-03. The maintainer accepted them on 31 December 2026.
