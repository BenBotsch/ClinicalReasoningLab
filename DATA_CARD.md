# Data card

The repository contains constructed cases only. They describe no real person and contain no names. No independent clinical expert has annotated or reviewed them.

## Constructed cases

| Data | Content | Reader |
|---|---|---|
| `data/synthetic_examples/sim-042-v2.json` | Single example of the internal record from the guide. It is not part of the fixtures. | Everyone |
| `data/synthetic_examples/intake/` | 12 episodes of 10 patient groups with observations, missing facts and states | Answer service, and the adapter that releases the start of a visit |
| `data/labels/required-information.json` | Required and critical concepts of each episode | Scorer only |
| `data/labels/escalation-cases.json` | Expected stop or continuation of each episode | Scorer only |
| `data/labels/stress-cases.json` | Missing units and contradictory statements | Scorer only |
| `data/manifests/clinicalreasoninglab-fixtures.json` | Digest over the episodes and labels, licence and permitted use | Everyone |

The two episodes `intake-01` and `intake-02` belong to one patient, and so do `intake-11` and `intake-12`. The 12 episodes are therefore 10 groups and never 12 independent cases. A split assigns whole groups.

A language model wrote the episodes and labels on behalf of the maintainer. The concepts that trigger a stop are invented for software tests and are no medical guidance. Results on these cases describe coverage of the simulator and no clinical performance. The manifest permits development only, so a measurement needs its own frozen data. [ADR-006](docs/adr/ADR-006-intake-fixtures.md) explains the format.

The command `python scripts/validate_fixtures.py` checks the files. After an intended change it names the new digest for the manifest.

`run-case` enforces the reader column for a strategy, which runs in its own process and cannot open these files through Python. [ADR-010](docs/adr/ADR-010-strategy-process.md) names the limits, in particular for native code and for the runs of ResearchKit.

## External sources

| Source | Planned use | Open before use |
|---|---|---|
| Synthea | Generated FHIR examples | Version, configuration and seed |
| DDXPlus | Standardised questions and answers | Licence, revision, hash |
| GraSCCo | German synthetic documents | Licence, revision, hash |
| PTB-XL | Optional ECG track | Terms of use, split by patient |
| MedMNIST | Optional image tests | Licence per subset |
| MIMIC-IV-Note, MIMIC-CXR | Restricted research track, not planned | Access rights, separate storage, approval by the maintainer |

A source stays blocked until its manifest records origin, licence, permitted use and digest.
