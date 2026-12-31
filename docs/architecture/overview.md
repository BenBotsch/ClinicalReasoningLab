# Architecture

ClinicalReasoningLab is a modular monolith whose reference store is separated from the model process. The shared interview mechanics come from ResearchKit. Mandatory questions, escalation and medical priorities stay here.

## Internal record and FHIR

[sim-042-v2.json](../../data/synthetic_examples/sim-042-v2.json) shows the internal record. It is not a complete FHIR resource. An adapter maps measurements to [Observation](https://hl7.org/fhir/R4/observation.html), groups of findings to [DiagnosticReport](https://hl7.org/fhir/R4/diagnosticreport.html), answers to QuestionnaireResponse and origin to Provenance. LOINC is used for suitable measurement codes, UCUM for units, DICOM for images and ICD-10-GM for documented diagnoses. SNOMED CT and UMLS depend on their terms of use. OMOP is examined as a separate output layer for research networks.

## Visibility

| Data area | Visible to | Check |
|---|---|---|
| Patient simulator | Answer service only | Facts are frozen, the same question gets a consistent answer |
| Current visit | Interview and report | Only observations known by the as-of date |
| Reference diagnosis and required list | Scorer only | Storage separated from the model process |
| Comparable cases | Released training cohort only | Not the same patient, no later information |
| Report draft | Review view | Each sentence leads to an observation, a source or an explicit hypothesis |

## Report

The report contains reason, history, documented observations with time and unit, open points, separate hypotheses with counterarguments and the review status. Values are rounded on display only. A later negative test must not change an earlier report. Statements without support are marked or removed. Literature, patient statement and objective measurement remain different types of evidence, and the version and scope of a guideline are recorded.

If a unit is missing, no value may be called normal or abnormal.
