# Schedule and Shift Options Reference Lookups

## Source Basis

- User-provided failure-flow authoring request, 16 October 2026: retrieve failed Data Loader logs and display the actual errors for every Scheduling and WFM Common task; retain correct affected-record identity and existing approval/retry boundaries.

- AC5 successful-load readback and comparison with the exact approved changes, user-provided authoring request.
- Schedule and Shift Options Technical Design Document for FSCR, Confluence page 21805560036
- Workforce Scheduling Common Applications provider-dependency contract, user-provided

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| retrieve_failed_schedule_options_load_diagnostics | A failed-load status or diagnostics enters the task failure flow; other failures need no external diagnostic request | Exact accepted request ID or UCM Content ID, selected environment, task identity, failed status/error evidence, and any complete provider diagnostics already returned for this check | Delegate to core.data-loader using python3 scripts/get_data_load_info.py <request-id-or-ucm-content-id> from that skill folder. Reuse its existing monitor-status-and-errors contract and applicable private diagnostic output directory; do not construct alternate REST calls. The provider Fusion responses and downloaded logs are authoritative. | Data-set status and known total/loaded/failed counts; dataSetErrors; ordinary-load failedLines and dataSetAllObjects; FSM ProcessLog; FBDI ESS logs; CX Import business-object errors, as applicable to the provider-returned SourceType; retrieval warnings and saved log links | Require the exact selected environment and matching submission/data-set identity. Follow provider pagination and source-specific diagnostics; read all returned linked logs. Reuse complete diagnostics from this same status check instead of refetching. With no accepted load or no failed-load evidence, return not_applicable without Fusion calls. | Matched outcome and counts, complete or partial actionable error evidence, verified record identity when available, saved log links and diagnostic gaps for the task error disclosure | A missing data set, failed read, inaccessible log, unresolved placeholder or uncertain record identity returns unavailable with partial evidence; never infer success, no errors, a record name or a root cause. Continue to the existing error result without retrying a mutation. |
| resolve_current_schedule_common_setups | Any update request | Selected ParameterCode and displayed setup-option name | GET {FA_HOST}/hcmRestApi/resources/11.13.18.05/scheduleCommonSetups?onlyData=true | SetupParamId, ParameterCode, ParameterName, ParameterValue, ValueType | Require exactly one returned row matching the selected ParameterCode and setup-option identity | SetupParamId, current ParameterValue, ValueType | Stop when no exact row or more than one matching row is returned |
| resolve_content_type | CONTENT_TYPE is updated | Selected ContentTypeName or ContentTypeId | GET {FA_HOST}/hcmRestApi/resources/11.13.18.05/contentTypesLOV?q={encoded-q}&orderBy=ContentTypeName&onlyData=true | ContentTypeId, ContentTypeName | Restrict to the documented fixed IDs 103, 104, and 109; then require one exact provider result | ParameterValue as a comma-delimited selection of ContentTypeId values | Stop when a selected value is absent or ambiguous |
| resolve_setup_option_common_lookup | RESPONSIBILITY_TYPE, SKILL_TYPE, WORKER_SEARCH_FIELDS, PARTIAL_SHIFT_SWAP, or FLEX_DURATION_SWAP is updated | Exact lookupType and selected Meaning | Invoke hcm.workforce-scheduling-management.workforce-scheduling-common.manage-common-lookups through core.fusion-api.apps-common.lookups manage-lookups, passing lookupType only and never LookupCode | Provider-returned LookupType, LookupCode, Meaning, active/selectable state, and provider validation evidence | Pass one documented lookupType unchanged: PER_RESPONSIBILITY_TYPES for RESPONSIBILITY_TYPE; ORA_HTS_JOB_PROFILE_TYPES for SKILL_TYPE; ORA_HTS_ASSIGN_WORKER_LOV for WORKER_SEARCH_FIELDS; ORA_HTS_PARTIAL_SHIFT_SWAP for PARTIAL_SHIFT_SWAP; ORA_HTS_FLEX_DURATION_SWAP for FLEX_DURATION_SWAP. Require one exact active selectable Meaning match. | ParameterValue from the provider-returned LookupCode | Stop for a provider gap, no match, or many matches; do not construct a Common Lookup request in this consumer. |
| retrieve_saved_schedule_common_setups | A requested status/read check has confirmed successful completion of the exact approved load with no failures or errors | Approved target environment and every submitted SetupParamId, ParameterCode, and normalized ParameterValue retained from the exact approved change | GET {FA_HOST}/hcmRestApi/resources/11.13.18.05/scheduleCommonSetups?onlyData=true | SetupParamId, ParameterCode, ParameterName, ParameterValue, ValueType | Require exactly one fresh returned row matching both SetupParamId and ParameterCode for every approved setting; never reuse the pre-load lookup result. An incomplete collection cannot establish a missing row or full verification | Fresh saved values and business labels for every approved setting, associated with the approved expected values | Stop verification for a failed read, incomplete response, missing row, or duplicate match; do not infer saved values from loader success or the approved summary |

## Successful-Load Readback

This lookup is selected only by the successful-load branch of SSO.VALIDATE. Use the shared Fusion REST client from the task-rule execution workflow. Do not invoke it during preapproval validation or automatically after load initiation.

## Default Candidate Lookup Scope

On the update branch, the existing lookup conditions include eligible default candidates selected under ora_defaulting_rules.md. Resolve each candidate's business meaning exactly as an explicit selection, including every member of a proposed multi-selection. For Responsibility Type, resolve the existing Schedule Manager meaning; do not select an arbitrary responsibility or create one. For Enabled swap defaults, require a verified provider meaning corresponding to Enabled; never assume a stored Boolean or lookup code. A missing or ambiguous candidate blocks the proposal without substitution. These rules do not alter the successful-load readback branch.

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| A current setup-option row is selected | Resolve its immutable SetupParamId before any preview or update handoff. |
| A lookup-backed parameter is updated | Delegate through hcm.workforce-scheduling-management.workforce-scheduling-common.manage-common-lookups with its documented exact lookupType, then use one provider-returned LookupCode. |
| The Common Lookup provider returns a gap or ambiguity | Stop and disclose the provider evidence; do not call or construct a Common Lookup REST request from this consumer. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When | Resolver |
|---|---|---|---|---|---|---|---|---|
| SSO.LOOKUP.CURRENT | step | 3 | reference_lookup | resolved->SSO.LOOKUP.CONTENT_TYPE;no_match->SSO.FETCH_LOAD_DIAGNOSTICS;many_matches->SSO.FETCH_LOAD_DIAGNOSTICS | SSO.DEPENDENCIES | stop | Any update request | resolve_current_schedule_common_setups |
| SSO.LOOKUP.CONTENT_TYPE | step | 4 | reference_lookup | resolved->SSO.LOOKUP.COMMON;not_applicable->SSO.LOOKUP.COMMON;no_match->SSO.FETCH_LOAD_DIAGNOSTICS;many_matches->SSO.FETCH_LOAD_DIAGNOSTICS | SSO.LOOKUP.CURRENT | stop | CONTENT_TYPE is updated | resolve_content_type |
| SSO.LOOKUP.COMMON | step | 5 | reference_lookup | resolved->SSO.DEFAULTS;not_applicable->SSO.DEFAULTS;provider_gap->SSO.FETCH_LOAD_DIAGNOSTICS;no_match->SSO.FETCH_LOAD_DIAGNOSTICS;many_matches->SSO.FETCH_LOAD_DIAGNOSTICS | SSO.LOOKUP.CONTENT_TYPE | stop | A Common Lookup-backed parameter is updated | resolve_setup_option_common_lookup |
| SSO.READBACK | step | 12 | reference_lookup | resolved->SSO.VERIFY_SAVED;no_match->SSO.FETCH_LOAD_DIAGNOSTICS;many_matches->SSO.FETCH_LOAD_DIAGNOSTICS;read_failed->SSO.FETCH_LOAD_DIAGNOSTICS | SSO.VALIDATE | stop | Confirmed successful-load verification only | retrieve_saved_schedule_common_setups |
| SSO.FETCH_LOAD_DIAGNOSTICS | step | 16 | reference_lookup | complete->SSO.ERROR;unavailable->SSO.ERROR;not_applicable->SSO.ERROR | none | continue | Execute retrieve_failed_schedule_options_load_diagnostics for a failed Data Loader status before final disclosure; use not_applicable without external calls for non-load failures; retrieval gaps take unavailable and retain partial evidence | retrieve_failed_schedule_options_load_diagnostics |
