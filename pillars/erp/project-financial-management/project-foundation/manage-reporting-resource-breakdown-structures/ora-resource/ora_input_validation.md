# Reporting RBS Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Identity and intent | TargetEnvironment, operation=create, update, update_job_set, validate or read, exact Name | Hold | Ask for target, operation or name; never invent them | Every request | |
| Create dates | StartDateActive, optional EndDateActive, ISO YYYY-MM-DD | Hold missing start | Ask for the calendar start; no workstation date | Create or proposed-create validation | |
| Children | Ordered resources array, or legacy categories array; absence or empty array means root-only; null is invalid | Use no children | Do not invent a category | Create or proposed-create validation | resolve_reporting_resource_references |
| Category | ExpenditureCategoryName; optional ResourceClassCode and Alias | Hold missing category name | Resolve the named existing category; omitted class stays blank | Category child | resolve_reporting_resource_references |
| Resource Class | type=resource_class and explicit class business choice normalized to ResourceClassCode; optional Alias | Hold missing class identity | Resolve the Resource Class itself; never substitute a category | Resource Class child | resolve_reporting_resource_references |
| Other resources | type=person, organization, nonlabor or expenditure_type with exact Name; type=job with exact Name and optional SetName; optional Alias | Hold missing identity | Resolve the business choice independently; Alias is not evidence of identity | Applicable child | resolve_reporting_resource_references |
| Person | Any person child | Hold if unresolved | Require exact worker identity and one current primary email from worker child emails; supplied candidate must match. Request a proper primary address if missing or ambiguous. Identity-only or historical work-email evidence cannot authorize a package. Native validation and independent PersonNumber/UI readback remain required | Person create or proposed validation | resolve_reporting_resource_references |
| Description update | operation=update, exact existing Name and explicitly supplied nonblank Description only | Hold | Clarify the target or changed description; do not infer another change | Update | inspect_reporting_rbs_state |
| Job Set update | operation=update_job_set, TargetEnvironment, exact existing Name and nonblank JobSetName only | Hold | Resolve the requested set independently; require exactly one REPORTING header and one WORKING version 1, with no other versions and consistent uncustomized translations | Explicit Job Set update | inspect_reporting_rbs_state |
| Staged Job create | JobSetName plus typed Job Name and optional SetName; all resolved Job references must match that set | Hold | Resolve the set and each Job independently; prepare separate business-only follow-up intent before final archive validation | Create with Job | resolve_reporting_resource_references |
| Positive bulk | One target, complete baseline, distinct names and valid create or existing update requests | Hold entire package | Validate all requests and references before original ZIP; reject repeated Name or any invalid member | Bulk | inspect_reporting_rbs_state |
| Current artifacts | Completed same-target template, complete current baseline, receipts and independently authorized reference evidence | Hold | Owning export workflow obtains the missing evidence | Every request | inspect_reporting_rbs_state |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Text | Name is nonblank and at most 240 characters; Description at most 2000; supplied Alias nonblank and at most 240; preserve exact text, no truncation | Supplied text | |
| Dates | Real ISO calendar dates; end on or after start; blank optional end means absent on create; null or malformed dates rejected | Supplied create dates | |
| Presence | Omitted or empty Description means native empty on create; omitted class means native empty, not an inferred class; null values require clarification | Create | |
| Resource identity | Require distinct typed references and unique aliases including the root; allow nested children or flat explicit outlines; reject null children, missing/conflicting outline parents, repeated resource dimensions and duplicate references | Supplied children | |
| Operation fields | Update changes explicitly supplied nonblank header Description and/or Job Set; reject rename, clear, date, child or flag changes rather than silently discard them | Update | |
| Job Set operation | Change only version SetCode; reject extra fields, custom or ambiguous translations, nonworking or multiple versions | update_job_set | |
| Read and validate | Read returns current complete state without preparation; validate-only returns findings and no approval/upload/initiation | Read or validate | inspect_reporting_rbs_state |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Current state or reference proof is missing, partial or ambiguous | Blocked | Obtain the named authoritative evidence; no prepared load | inspect_reporting_rbs_state |
| Requested resource or explicit class is unresolved | Blocked | Resolve exact business identity; create no prerequisite or valid subset | resolve_reporting_resource_references |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| RRBS.INPUT | step | 10 | validate_input | valid->RRBS.STATE;invalid->RRBS.ISSUES | none | stop | Normalize supplied business intent and validate operation-specific fields |
