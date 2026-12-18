# Repeating Time Periods Reference Lookups

## Source Basis

- User-provided failure-flow authoring request, 16 October 2026: retrieve failed Data Loader logs and display the actual errors for every Scheduling and WFM Common task; retain correct affected-record identity and existing approval/retry boundaries.

- Generic FSM Baseline, developer-provided text, used for fresh same-task export validation.
- User-provided authoring direction, used for exact Current Name matching during edit.
- User-provided authoring direction, used to identify every exact functional match before a new period is created.

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| verify_repeating_time_periods_fsm_export | A create or edit FSM package is prepared; for edit, Current Name is provided | Fresh Repeating Time Periods FSM export archive; for edit, user-provided Current Name | Require a fresh same-task export with exact-case ASM_SETUP_CSV_METADATA.xml, task-scoped object CSV, valid keys, and approved row scope. For edit, require exactly one exported row whose current Name exactly matches Current Name. | Validated fresh export artifact; for edit, exactly one matching exported row and current values | Stop when the fresh export cannot be obtained or validated, or when Current Name matches zero or multiple rows. |
| find_functionally_matching_repeating_periods | Create after the requested UI configuration is validated and defaulted | Fresh validated Repeating Time Periods FSM export and the requested Period Usage, Period Type, applicable Period Length, Number of Days or Number of Weeks, Sample Start Date, and Start Day | Return every exported period whose period-usage and applicable period-definition values exactly match the validated requested configuration. Name and Description do not determine a functional match. | Every matching period, displayed only with populated UI-exposed values | Return no matches when none exist; stop when the fresh export cannot be obtained or validated. |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| A create or edit FSM package is prepared | Verify the fresh same-task export before task-specific package preparation. |
| An edit is requested | Match Current Name exactly once in the verified fresh export; use that row as the edit target. |
| A create is requested | Find every exact functional match in the verified fresh export before package preparation. |

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| retrieve_failed_repeating_period_load_diagnostics | A failed-load status or diagnostics enters the task failure flow; other failures need no external diagnostic request | Exact accepted request ID or UCM Content ID, selected environment, task identity, failed status/error evidence, and any complete provider diagnostics already returned for this check | Delegate to core.data-loader using python3 scripts/get_data_load_info.py <request-id-or-ucm-content-id> from that skill folder. Reuse its existing monitor-status-and-errors contract and applicable private diagnostic output directory; do not construct alternate REST calls. The provider Fusion responses and downloaded logs are authoritative. | Data-set status and known total/loaded/failed counts; dataSetErrors; ordinary-load failedLines and dataSetAllObjects; FSM ProcessLog; FBDI ESS logs; CX Import business-object errors, as applicable to the provider-returned SourceType; retrieval warnings and saved log links | Require the exact selected environment and matching submission/data-set identity. Follow provider pagination and source-specific diagnostics; read all returned linked logs. Reuse complete diagnostics from this same status check instead of refetching. With no accepted load or no failed-load evidence, return not_applicable without Fusion calls. | Matched outcome and counts, complete or partial actionable error evidence, verified record identity when available, saved log links and diagnostic gaps for the task error disclosure | A missing data set, failed read, inaccessible log, unresolved placeholder or uncertain record identity returns unavailable with partial evidence; never infer success, no errors, a record name or a root cause. Continue to the existing error result without retrying a mutation. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| RTP.VERIFY_FSM_EXPORT | decision | 30 | reference_lookup | resolved->RTP.CHECK_FUNCTIONAL_MATCHES;blocked->RTP.FETCH_LOAD_DIAGNOSTICS;lookup_failure->RTP.FETCH_LOAD_DIAGNOSTICS | RTP.APPLY_DEFAULTS | stop | A Repeating Time Periods create or edit request needs fresh export verification; edit additionally needs exact Current Name matching |
| RTP.CHECK_FUNCTIONAL_MATCHES | decision | 35 | reference_lookup | matches->RTP.CONFIRM_CREATE_AFTER_MATCHES;no_matches->RTP.CHECK_FSM_READINESS;not_applicable->RTP.CHECK_FSM_READINESS;blocked->RTP.FETCH_LOAD_DIAGNOSTICS | RTP.VERIFY_FSM_EXPORT | stop | Create after validation and defaulting; find every exact functional match in the fresh same-task export |
| RTP.FETCH_LOAD_DIAGNOSTICS | step | 79 | reference_lookup | complete->RTP.BLOCKED;unavailable->RTP.BLOCKED;not_applicable->RTP.BLOCKED | none | continue | Execute retrieve_failed_repeating_period_load_diagnostics for a failed Data Loader status before final disclosure; use not_applicable without external calls for non-load failures; retrieval gaps take unavailable and retain partial evidence |
