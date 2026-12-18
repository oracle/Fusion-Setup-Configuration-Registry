# Search Index ESS Input Validation

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SIDX.INPUT | step | 10 | validate_input | valid->SIDX.REFERENCES;invalid->SIDX.RETURN_ISSUES | none | stop | Every search-index preparation, submission or resume request |

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Target and task | Active project target and exact task code/name | Collect the missing business target | Use the selected workflow's environment; never a copied pod | Every request | |
| Operation | Submit a new refresh, or resume a known request | Derive resume from supplied request ID; otherwise prepare a new submission | Clarify genuinely conflicting submit/resume intent | Every request | |
| Existing request | Previously returned requestId or the active workflow's linked index-request receipt | Existing tracking cannot be selected without its identity | Reuse the supplied/retained request, not a manufactured ID | Resume or dependent-request review | inspect_index_request |
| Exact approval | Approved target and immutable fixed request through the owning workflow | Preparation may continue; submission has no approval | Present exact target, job set, payload and anticipated index impact at the execution boundary | New submission only | |

## ESS Parameter Intent Resolution

This is a parameterless business job set. There is no CSV, upload workbook,
resource/pool/BU selector, qualification value, full/incremental mode or effective
date business parameter to populate. The following rows map user intent to the
actual request/workflow fields rather than inventing a column contract.

| Parameter / Workflow Field | User Intent | Handling |
|---|---|---|
| jobDefinitionId | Refresh or maintain the project resource search index | Fixed JobSet://oracle/apps/ess/projects/resourceManagement/setup/MaintainMatchEngineJobSet |
| application | Selected Fusion ESS application | Fixed FscmEss; not an application name the implementer must invent |
| product | Project Resource Management process context | Fixed PJR |
| Business request parameters | Scope refresh to a resource, pool, BU, qualification, effective date or full/incremental mode | No such caller business parameter is defined; preserve unsupported scope intent and report SIDX.SCOPE_UNSUPPORTED rather than submit a different scope |
| requestId | Check, track or resume the previously submitted refresh | Positive returned index request identity; selects tracking, never another submission |
| Submission Notes / description | Keep optional explanatory notes with the request | Preserve explicit notes as description only when the selected core workflow accepts them; do not invent a length limit |
| Execution timing | Run now or propose a future/recurring maintenance window | Immediate fixed-request preparation is supported; optional scheduling remains with the selected scheduler owner and must not silently become immediate |
| Notification intent | Notify a named recipient under an explicit condition | Preserve requested recipient/condition for the owning scheduler's supported contract; not a business job parameter or authorization to send a message here |
| wait_seconds | Bound how long this invocation waits for status | Positive integer from selected workflow; timeout means resume the known request later |
| poll_interval_seconds | Choose the status-check interval | Positive integer from selected workflow; do not invent index-refresh frequency |
| Expected business verification | Optionally compare a supplied search observation with a known saved change | Only when requested and supplied; not an executable lookup, submission prerequisite or submit payload field |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Exact task | Use PJR_SUBMIT_PROCESS_TO_MAINTAIN_PROJECT_RESOURCE_SEARCH_INDEX and its fixed JobSet identity | Every request | |
| Parameterless payload | Omit requestParameters and reject caller-invented business parameters; infrastructure defaults remain owned by the deployed job metadata | New immediate refresh | |
| Request identity | requestId must be a positive integer, excluding booleans; an existing ID selects resume | Existing request supplied | inspect_index_request |
| Conflicting operation | Explicit submit plus requestId is conflicting intent; do not submit a replacement | Submit/resume conflict | |
| Polling values | wait_seconds and poll_interval_seconds must be positive integers, excluding booleans | Polling requested | |
| Optional fields | Omission adds no notes, recurrence or notification; blank/null does not mean cancellation or clearing | Optional scheduler intent | |
| Scope | No caller resource, pool, BU or qualification filter is inferred from the reason for refreshing | New submission | |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Known index request already covers the saved upstream change | Verify | Inspect that exact request and actual child outcome before proposing another refresh | inspect_index_request |
| Prior response is uncertain | Verify | Preserve known facts and let the owning workflow reconcile before any new submission | inspect_index_request |
| No known request or business reference supplied | Satisfied | Prepare the fixed parameterless job request; do not add unrelated currencies/person/pool lookups as mandatory prerequisites | |
