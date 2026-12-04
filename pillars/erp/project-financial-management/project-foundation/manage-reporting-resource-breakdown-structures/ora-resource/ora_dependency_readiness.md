# Reporting RBS Dependencies

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Current task state and schema | Completed target-bound native template and complete baseline, including protected planning rows |
| 2 | New resource choices | Independently resolve every requested reference and any explicit class; root-only and description-only requests create no reference dependency |
| 3 | Original source and validated 26.10 workflow | Prepare original task input before final archive validation, then normal Data Loader validation and ordered Task Hook rules |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| RRBS.BASELINE | Current template and complete setup | Yes | Every request | Verify | Owning task export artifacts and completed receipts | inspect_reporting_rbs_state | Protect every existing graph and bind native schema | Obtain current task artifacts | Schema and state |
| RRBS.REFERENCES | Existing named resources and explicit class choices | Conditional | Children supplied on create or proposed validation | Lookup | Independently authorized pre-existing references or owning category export; declared live person/job GET when applicable | resolve_reporting_resource_references | No guessed reference, class or prerequisite creation | Clarify exact business choice when ambiguous; stop on failed or incomplete lookup | Canonical native references |
| RRBS.JOB_SET | Explicit staged Job Set follow-up | Yes | Job child requested | Verify | Independently resolved JobSetName and matching Job set references; original business-only follow-up intent | resolve_reporting_resource_references | Child JobCode/SetCode alone does not set the version Job Set | Hold completion after Stage 1; require terminal success, independent export and a fresh Stage 2 Loader gate | Matching set and pending follow-up |
| RRBS.JOB_CHILD_SET | Consistent Job and version set | Yes | Job child requested | Lookup | Supplied working-version JobSetName and independently resolved set and Job | resolve_reporting_resource_references | Job identity must belong to the intended version set | Use supplied JobSetName when child SetName is omitted; resolve an explicit child SetName and require the same native SetCode | Matching SetCode |
| RRBS.JOB_SET_UPDATE | Unique set and exact existing version | Yes | Explicit update_job_set | Lookup | Same-target completed task export and original job_set GET evidence | inspect_reporting_rbs_state | The version SetCode is independent of a child JobCode/SetCode | Resolve uniquely; block on missing evidence, ambiguous translations or any version other than one WORKING version 1 | Exact SetCode and unchanged graph |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Applicable state/reference proof is complete | Continue to design gate; no write yet |
| Missing | Artifact, identity or reference is unknown | Hold affected load; no valid subset |
| Unsupported | Requested operation/type has no declared mapping | Preserve state; no replacement route |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| RRBS.DEPENDENCIES | step | 50 | resolve_dependency | ready->RRBS.DESIGN;missing->RRBS.ISSUES | RRBS.REFERENCES | stop | Verify applicable evidence; create no prerequisites |
