# Learning Objective and Ideal Learner

Source: [Oracle 26D Learning Objectives and Ideal Learner Details](https://docs.oracle.com/en/cloud/saas/readiness/hcm/26d/lear-26d/26D-learning-wn-f50732.htm).
The current target's root REST Describe and registered UCM template expose
`learningItemObjective` and `learningItemIdealLearner` as optional strings with
length 500 and no lookup. Historical target snapshots do not prove release-wide
absence. Do not select behavior using a 26D/27A version threshold.

## Intake and evidence

Use one normalized request per item. `inputs` accepts the exact technical names
or the existing `objective`/`Objective`/`objective_preview_only` and
`ideal_learner`/`Ideal Learner`/`ideal_learner_preview_only` aliases. Conflicting
aliases fail validation. Values are preserved exactly; non-string or blank
values are invalid, and explicit clearing is not supported. Absent values stay
absent. For `inputs.mode=demo`, generate both values before final preparation.

`self_paced_text_fields` in the foundation contract is derived from these inputs
for create/update; `scope.self_paced_text_fields=false` cannot disable it. Batch
adapters must retain each row's values and validate every selected row.

The existing collector reuses same-run Describe and loader reads, including
failures. Its `foundations.self_paced_text_fields` evidence retains relevant
root metadata and the existing target/principal/operation/Run Book/request
binding and expiry. It is owner-collected evidence, not a user-provided grant.
The assessor returns per-field capability, operation, limit and reason, plus
`root_values`, `omissions`, issues and capability/decision fingerprints.

- Supported: matching string metadata, root UCM column, registered attribute,
  no LOV/lookup and writable for the selected operation. Apply the smallest
  declared REST and loader length; never truncate text.
- Unsupported: confirmed absence from all three sources, or explicit
  non-writability for the operation. Retain text in the preview.
- Unverified: incomplete/failed reads, contradictory sources, duplicate
  definitions or unknown type/length/writability. Block final preparation.

For ADF create metadata, explicit `creatable` takes precedence; otherwise use
`updatable` with `allowChanges=always` or `inCreate`. Update requires
`updatable=true` and `allowChanges=always`. This field-level assessment does not
prove parent operation support or override provider-managed-item edit rules,
access, identity, CAP, content or other task prerequisites.

## Omission and exact artifact validation

After the user accepts omission of a confirmed unsupported field, record
`text_field_omissions` on the normalized request as a mapping from its exact
technical name to its exact preview text. This is an attributed user decision,
not an automatic default or a substitute for final load approval. Never create
this mapping without that decision. A supported field cannot be omitted this
way; unverified capability cannot be waived as unsupported.

Map `root_values` only to the `learningSelfPacedItems` parent. Never map either
field into content, descriptions, DFFs or another attribute. Omit accepted
unsupported columns entirely; an empty cell is not an omission/clear contract.
For batches with differing omission sets, prepare compatible artifacts rather
than inserting blank cells to bypass this check.

Before the existing Task Hook/loader approval, validate the actual final DAT or
ZIP bytes for each row, using its exact `inputs.learningItemNumber` and the
shared loader's `artifact_sha256`. The CLI supports:

```text
catalog_preflight.py --request FINAL_REQUEST.json --evidence PROVIDER_EVIDENCE.json --stage final --artifact FINAL.zip
```

The helper reads bytes only; it does not build, approve, upload or initiate.
For this text-mapping check, archives must contain DAT members. The Learning
validator sets no archive byte ceiling; Core Data Loader currently has no
configured byte ceiling for this DAT/ZIP route. No automatic splitting or row
dropping occurs.
Require one matching parent row with MERGE and the requested POST/PATCH action,
exact supported values, absent unselected/omitted fields, and no text-field
columns in any child section. The shared loader still owns complete DAT/schema
validation; this focused check cannot make a partial artifact load-ready.

The final result contains `self_paced_text_artifact.artifact_evidence`. An owner
may retain that unchanged as `foundations.self_paced_text_artifact` for final
assessment; never manufacture it. Its request, artifact hash, capabilities,
decisions, source and expiry must match. Any changed text, decision, metadata or
artifact requires new preparation before the existing single exact-load
approval. No reads or revalidation are added after approval.

During the automatic post-load results workflow, resolve the exact persisted
item through the existing owner, then use `compare_readback` on its root values.
Compare every supported submitted value exactly. Omitted fields are not clears;
do not infer their stored value. Report differences without automatic repair.

## Completion boundaries

Passing these checks means field capability and artifact mapping are validated,
not that a load was submitted, processing completed, or readback succeeded.
No new mutation route, role grant, provider-item override, or release assumption
is introduced. Other catalog tasks and source-identification restrictions retain
their own contracts.
