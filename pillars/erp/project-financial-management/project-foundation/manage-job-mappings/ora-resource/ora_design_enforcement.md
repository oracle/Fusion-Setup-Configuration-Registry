# Job Mapping Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | One complete request | Establish exact task/target and six required business choices for every record |
| 2 | Current references | Resolve three distinct sets and current active jobs within those sets |
| 3 | Existing state | Verify every complete key against the same full baseline; omit proven exact matches; create holds changed existing values, update requires an existing key and expected-current job pair |
| 4 | Write consistency | Evaluate the baseline and all requested records for duplicate full keys and conflicting To Jobs without depending on input order |
| 5 | Original native context | Validate current originals and complete native fields before exclusive new-file creation |
| 6 | Owner handoff | Task validation ends at a validated proposal or no-op. A native archive goes through Data Loader's separate workflow and gates |
| 7 | Later result verification | Use original request results and independent complete saved state before claiming completion or preparing a correction |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Each selected job | Error | resolve_job_mapping_jobs | Resolved sets repeat, or a job is not a uniquely verified current active version within its selected set | Report MJM.DISTINCT_SETS or the exact reference failure; source CSV dates do not establish eligibility | Resolve through the owning reference workflow; no prerequisite job or set creation |
| Existing mapping identity | Error | resolve_job_mapping_baseline | From Job plus the three mapping sets has contradictory or duplicate saved keys | Hold contradictory reads as MJM.LOOKUP_INCOMPLETE; exact six-reference matches are ALREADY_MATCHES | Exact matches are read-only and omitted from the archive; all-match requests create no archive or load |
| New mapping | Error | resolve_job_mapping_baseline | An existing full key differs, or the Intermediate Job has a conflicting target within the same set combination | Hold with the exact applicable task code and preserve existing state | Correct the requested business choice and revalidate; no automatic replacement |
| Same From Job and To Job Set across Intermediate Job Sets | Error | resolve_job_mapping_baseline | Saved or requested mappings in different Intermediate Job Sets point to different To Jobs for this From Job and To Job Set | Hold MJM.CROSS_TRIPLE_HELD for conflicting destinations. A distinct full key with the same To Job is eligible for the remaining checks | Verify the destination across the complete saved baseline and whole request |
| Existing-key update | Error | resolve_job_mapping_baseline | Key is absent or saved Intermediate/To differs from expected_current | Hold MJM.UPDATE_TARGET_NOT_FOUND or MJM.STALE_UPDATE; no create fallback | Refresh and review before a new edit |
| Immutable native edit fields | Error | resolve_job_mapping_jobs | Prepared candidate changes an identity field or source-version dates of an unchanged job | Hold MJM.UPDATE_VERSION_HELD; permit only Intermediate/To and changed jobs version dates | Requalify references; no rekey or date input |
| From Job replacement intent | Error | resolve_job_mapping_baseline | Requested business operation changes the portable key but the declared native route carries no original-key or relationship-row binding | Hold MJM.EXECUTION_UNSUPPORTED before preparation and identify the missing identity mechanism | Owner must qualify a supported original-identity route; never substitute a new row plus retained old row |
| Single-field update | Error | resolve_job_mapping_baseline | Retained other job differs from its saved value, or a To-only replacement conflicts with any saved peer other than self | Materialize the retained choice explicitly; To-only replacement is eligible only when all applicable saved-peer checks pass | Use the same complete-row preparation and verification as a combined edit |
| Persisted shared peers | Error | resolve_job_mapping_baseline | Desired target conflicts with any saved peer except this same key, including peers also in this batch | Hold MJM.SHARED_TARGET_CONFLICT even if the proposed final group agrees; native validation reads saved peers before writes | Select a compatible relationship; no ordered rewrite workaround |
| Native preparation | Error | resolve_job_mapping_native_context | Original task, target, completed state, schema, release, hashes, baseline equality or system date context is missing or inconsistent | Use only the current bound native originals; hold empty or unqualified context | Obtain the missing owner evidence; do not rewrite metadata or invent a date |
| Native row | Error | resolve_job_mapping_jobs | Any required native value is blank, null, omitted, inconsistent with its role's mapping set or contrary to its verified job version | Fill all 16 fields through the task's explicit mapping below | Derive from verified identities; no literal null token or source-date substitution |
| Request relationships | Error | resolve_job_mapping_baseline | Two records resolve to the same full mapping key or disagree on a shared Intermediate target within the same set combination | Report MJM.DUPLICATE_REQUEST_KEY or MJM.SHARED_TARGET_CONFLICT with all affected record indices; hold the whole request | Do not collapse duplicate aliases, select a subset or manufacture an update |
| Changed and exact-match records | Error | resolve_job_mapping_baseline | Any requested record fails its applicable checks, even if other records are valid or already match | Produce no archive on any failure; otherwise package every changed row in request order and disclose all omitted exact matches | An all-match request returns ALREADY_MATCHES; create never overwrites existing mappings; update replaces only selected expected-current rows |
| Task-rule binding | Error | | The matched task context does not resolve this manifest/current registry, the plan is incomplete, or Task Hook reports skipped/not-applicable rules | Hold with MJM.EXECUTION_UNSUPPORTED; the owning task-validation workflow must establish the current exact binding and applicable rule evaluation | Resolve through the owning workflow before preview |
| Original or unrelated state | Error | resolve_job_mapping_saved_state | After-export loses or duplicates a key, changes an unselected row, fails a selected full-row replacement, omits a create or introduces an unexpected key | Compare all expected keys and all original rows; retain per-key results and missing/unexpected keys, including partial success | Native imports may save only part of a batch; no assumed rollback, automatic correction or whole-package replay |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_job_mapping_jobs | Before proposal | Three exact job/set identities, verified current active/effective state and source-version dates | ora_reference_lookups.md |
| resolve_job_mapping_baseline | Before matching and new-key checks | Complete exact-task current native mappings | ora_reference_lookups.md |
| resolve_job_mapping_native_context | Before native preparation | Current originals, their exact hashes and established native date context | ora_reference_lookups.md |
| resolve_job_mapping_saved_state | Later result verification | Independent full after-export, original baseline and exact expected row | ora_reference_lookups.md |

## Native Field Mapping

Retain the original physical header order. Supply one complete row for every
validated new or updated mapping in one CSV and preserve the original ASM metadata.
Do not include proven existing exact matches. The native table contains the following
fields, in this exact order:

JobCode, SetCode3, EffectiveStartDate, EffectiveEndDate, SetCode, JobCode1,
EffectiveStartDate1, EffectiveEndDate1, SetCode4, SetCode1, JobCode2,
EffectiveStartDate2, EffectiveEndDate2, SetCode5, SetCode2, SysEffectiveDate.

| Native Columns | Source | Required Relationship |
|---|---|---|
| JobCode, SetCode3, EffectiveStartDate, EffectiveEndDate, SetCode | Verified From Job, its set and current version | SetCode3 equals SetCode |
| JobCode1, EffectiveStartDate1, EffectiveEndDate1, SetCode4, SetCode1 | Verified To Job, its set and current version | SetCode4 equals SetCode1 |
| JobCode2, EffectiveStartDate2, EffectiveEndDate2, SetCode5, SetCode2 | Verified Intermediate Job, its set and current version | SetCode5 equals SetCode2 |
| SysEffectiveDate | Established current native export context | Copy that verified context; no business-date or empty-baseline default |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MJM.MATCH | decision | 50 | design_enforcement | changed->MJM.DESIGN;matches->MJM.ALREADY_MATCHES;issues->MJM.ERROR | MJM.DEFAULTS | stop | Evaluate every key against the complete baseline and request; all exact matches take matches, any eligible new or updated rows take changed, and every conflict holds the whole request |
| MJM.DESIGN | step | 60 | design_enforcement | passed->MJM.READY;issues->MJM.ERROR | MJM.MATCH | stop | Validate create or update consistency, exact native context and preservation contract; validation success is not an import approval or saved-state result |
