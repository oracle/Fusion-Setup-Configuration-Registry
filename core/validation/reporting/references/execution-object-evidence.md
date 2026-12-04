# Execution object counts (validation-owned extension v1.0)

Reporting accepts an optional top-level `execution_evidence` member on a run.
The local adapter validates it separately, then validates the remaining run
against the unchanged shared run schema. Consumers using only that schema must
omit the extension or use this reporting adapter. Historical reports remain
valid. Reporting makes no live calls and accepts only sanitized reviewed
evidence, never raw loader sessions or customer records.

```json
{
  "schema_version": "1.0",
  "complete": true,
  "objects": [
    {
      "execution_id": "synthetic-request-1",
      "object_id": "synthetic-source-row-1",
      "object_type": "Synthetic setup",
      "outcome": "created",
      "evidence_refs": ["sanitized-result-reference"]
    }
  ]
}
```

Allowed outcomes are `created`, `failed`, `updated`, `unchanged` and `unknown`.
Use a stable sanitized source/attempt identity for a failed object without a
created record ID. IDs describe execution outcomes at one consistent object
granularity; do not count both an aggregate business object and its component
rows as independent objects. `complete` attests that every execution object in
the stated run scope is represented. An empty complete list explicitly means
zero objects; an absent list does not.

Both top cards and detailed object rows use this evidence. Unknown outcomes or
incomplete coverage make totals `Unknown / Not recorded`; known observed counts
remain visible below them. A failed check or task does not imply a failed
object. Successful loading does not prove business-value correctness. Counts
do not change check readiness, task completion or cleanup disposition.

For legacy single-transaction evidence without this extension, the existing
`new_primary_count` supplies a creation count only. Failed-object count stays
unknown; transaction FAIL is not evidence that no record was created. Other
legacy reports show unknown counts. Explicit object evidence takes precedence
over transaction counters for the same run.

The executive index deduplicates `(execution_id, object_type, object_id)` across
selected validation reports. Different executions count separately, even for
the same object ID. Identical observations merge evidence references; conflicting
outcomes are rejected. Duplicate rows inside one run are rejected. Historical
check counts continue to count all selected check results. Legacy creation
observations deduplicate by request ID (or run/test identity when absent);
use request ID as `execution_id` when reporting that execution in the new format.
Unknown/missing observations prevent a complete total. Prevalidation reports
do not contain execution outcomes and do not contribute zero-object claims.

The immutable published run retains the extension; `index.json` additionally
contains derived `execution_objects` with totals, known counts, missing-source
count and the consolidated detailed rows. Existing input/hash, environment,
requirement-baseline and publication safeguards remain enforced.
