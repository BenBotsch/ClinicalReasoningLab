# Observation versions and report audit

This document describes which information was available at the time of an interview and how a report is checked in both directions. The filter by availability exists in `domain/encounter/visibility.py`. The rest is not implemented yet and belongs to [CL-01-05](../planning/features/CL-01-05-versioned-replay.md) and [CL-03-05](../planning/features/CL-03-05-two-way-report-audit.md).

## Which information was available

A simulated finding is collected at 09:00, released at 11:00 and corrected at 13:00.

| Replay at | Visible value |
|---|---|
| 10:00 | None, the finding is not released yet |
| 12:00 | The first released version |
| 13:00 | The corrected version |

An export that contains only the last version is therefore unsuitable for the study.

```mermaid
flowchart TD
    S["Synthetic case record"] --> F["Versions and availability"]
    F --> V["View at the time of the interview"]
    V --> A["Observations and answer states"]
    A --> D["Report draft"]
    D --> P["Search each statement in the source material"]
    V --> Q["Search required information in the report"]
    P --> R["Error list with severity"]
    Q --> R
    G["Isolated gold annotation"] --> Q
```

## Domain objects

| Object | Fields | Boundary |
|---|---|---|
| Encounter | patient_group, encounter_id, started_at, cutoff, language | No later visits |
| ObservationVersion | id, revision, effective_at, available_at, status, value, unit, missing_reason | Time and availability are separate, default values are never invented |
| Question | concept_id, text, allowed_answers, priority, burden, stop_rule | The user confirms free text |
| Claim | source_ids, polarity, temporality, certainty, experiencer | Family history and own observation are kept apart |
| GoldChecklist | required, critical, alternatives, adjudication | Accessible in the scorer only, after completion |

The [definitions of FHIR R4](https://www.hl7.org/fhir/R4/observation-definitions.html) distinguish missing values from actual observation values. An adapter must not replace a missing numeric value with zero as a measurement. FHIR profiles and local mandatory fields are validated separately. The first version has read access to synthetic data only. [MedAgentBench](https://arxiv.org/abs/2501.14654) gives ideas for checking tool calls on a virtual record.

## Audit in two directions

A draft can contain only true statements and still omit an essential finding. One pass therefore goes from the text to the sources, and a second pass goes from the reference to the text. [Omission Blindness in AI Clinical Notes](https://arxiv.org/abs/2608.31016) motivates the separate check for omissions.

Let $G$ be the required concepts, $A_k$ the concepts known after $k$ questions and $B$ the concepts that the report supports correctly.

$$
R_k=\frac{|A_k\cap G|}{|G|},\qquad
O_{report}=\frac{|(A_k\cap G)\setminus B|}{|A_k\cap G|}.
$$

$R_k$ measures the interviewer and $O_{report}$ measures the loss during writing. An empty denominator makes the value undefined.

The following numbers are a calculation example and no project result. Five required concepts, four collected and three transferred give an interview recall of 80 percent, a writing loss of 25 percent and a total coverage of 60 percent. The split shows which component needs improvement.

## Reference example

The example comes unchanged from the guide. Copy it to a file `demo.py` and run `python demo.py` with Python 3.12. The assertions check small constructed cases. They passed on 31 December 2026.

```python
def visible(events, cutoff):
    result = {}
    seen = set()
    for concept, collected, available, revision, value in events:
        if available < collected or (concept, revision) in seen:
            raise ValueError("invalid timeline")
        seen.add((concept, revision))
        if available <= cutoff and (concept not in result or revision > result[concept][0]):
            result[concept] = (revision, value)
    return {k: v for k, (_, v) in result.items() if v is not None}

def audit(required, available, report):
    known = set(available) & required
    supported = {k for k in report if k in available and report[k] == available[k]}
    return {"missing_interview": required - known,
            "missing_report": known - supported,
            "unsupported": set(report) - supported}

events = [("a", 9, 11, 1, 7), ("a", 9, 13, 2, 8), ("b", 9, 9, 1, False)]
assert visible(events, 10) == {"b": False}
assert visible(events, 12)["a"] == 7
assert visible(events, 13)["a"] == 8
check = audit({"a", "b", "c"}, visible(events, 12), {"a": 8})
assert check == {"missing_interview": {"c"}, "missing_report": {"a", "b"},
                 "unsupported": {"a"}}
```

The example uses discrete hours and normalised values. A real adapter has to go further.

- It counts revisions per observation ID and not per concept.
- It compares units, data type and negation explicitly.
- It keeps a declined answer in the event log without treating it as a clinically negative finding.
