# Study plan of the pilot

The pilot compares a fixed order of questions with selection by information gain. The plan is a template from the guide. No run exists, and [CL-02-06](../planning/features/CL-02-06-intake-protocol.md) turns it into a frozen protocol.

```json
{
  "schema_version": "1.0",
  "study_id": "cl-pilot-001",
  "protocol": "clinical.intake@1",
  "dataset": "clinicalreasoninglab-fixtures@1",
  "split": "patient_id@1",
  "group_key": "patient_id",
  "variants": [
    {"id": "fixed_order", "revision": "1"},
    {"id": "information_gain", "revision": "1"}
  ],
  "primary": "required_recall_at_five@1",
  "direction": "max",
  "seeds": [17, 29, 43],
  "network": "disabled",
  "fixed": {
    "max_questions": 5,
    "language": "de",
    "allow_future": false
  }
}
```

Before the first run, every symbolic ID is resolved to a real version, its rights and its hash. Fixtures test the mechanics only. Meaningful measurements need their own frozen manifests for development and test.

## Rules for this study

- Hypothesis, scope, exclusions, minimum improvement, primary metric and maximum acceptable harm are fixed before the first result.
- The split separates patients with all their visits, and clinics if applicable. The evaluation uses a bootstrap over patients.
- The stress tests cover missing units and contradictory statements.
- All variants query the same hidden facts under the same budget.

The [benchmark rules](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/architecture/benchmarking.md) and the [contracts](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/architecture/data-contracts.md) in ResearchKit apply as well.

## Open before the freeze

| Point | Why it is open |
|---|---|
| Group key | The plan uses `patient_id`, while the internal record and the encounter use `patient_group` |
| Question budget | The plan stops after 5 questions, while experiment C1 also measures after 3 and 10 |
| Variants | The plan names two variants, while experiment C1 compares four |
| Seeds | Repeating a deterministic policy with other seeds adds no evidence |
| Minimum improvement and acceptable harm | The guide requires both and gives no values |
