# Manage Regulatory Bodies Error Handling

| Failure class | Trigger | Required response |
|---|---|---|
| input_validation | Missing, invalid, or conflicting business input or source row | Identify the field and row, request correction, and stop before preview. |
| catalog_or_metadata_mismatch | Organization metadata, the effective-dated location LOV result, or operation support is missing or ambiguous | Stop and record the capability gap; do not invent a classification code, guess a location code, or substitute another object or route. |
| auth_authz | Authentication remains invalid after core's permitted refresh, or a required privilege is denied outside the location LOV 403 exception | Stop and request authorized reauthentication or access restoration. The reference LOV exception below takes precedence. |
| transport_environment | Selected environment or required read is unavailable | Report the environment and stage; retry only a known-safe read through core. |
| fusion_api | A selected read returns an actionable Fusion error | Preserve the redacted message and correct the request before retrying. |
| artifact_persistence | Reviewed source, immutable archive, or approval binding cannot be preserved | Stop; do not upload an unreviewed rebuild. |
| approval_blocker | Approval is missing, stale, or bound to different source/environment/task context | Revalidate and obtain approval for the unchanged current artifact. |
| process_failed | Load fails, completes with errors, is partial, or has uncertain outcome | Preserve diagnostics and confirmed successes; reconcile state before considering correction. |
| process_timeout | Monitoring reaches its observation deadline | Report environment, operation, process ID, last status, elapsed wait, and next status-check path. |

For the location LOV HTTP 403, record non-error `unverified_forbidden`
and continue independent checks under
[reference resolution](ora_reference_lookups.md#reference-lov-http-403). Do not
fail validation or a dependent gate solely for this 403, refresh, retry, switch
endpoints, use partial results, or invent derived values. Missing required HDL
values remain a separate source-readiness gap before DAT preparation or preview;
metadata and supplied HDL key validation remain mandatory.

HTTP 403 from the location LOV is a warning, not an auth_authz failure or
invalid input. Preserve supplied values and report the affected row/reference
without claiming it verified. Denied loader metadata reads remain blocking. Do not perform organization identity reads or require application row-existence evidence; validate supplied HDL keys and effective-date intent against loader metadata and leave target resolution to Fusion HDL during load.

For every failure, report the environment, operation, stage, failure class,
redacted message, artifact reference when available, and one safe next action.
Never automatically retry a mutation, roll back a load, or expose secrets,
tokens, full source rows, or protected identifiers.

Input-only name duplication is advisory: present the design recommendation,
record the decision, and permit acceptance of the final warning before loader
preview. Do not classify that best-practice failure as input_validation or a
load blocker after explicit decision and warning acknowledgement. Pending
decisions or acknowledgement pause handoff with the displayed evidence and safe
resume stage preserved. Mandatory validation failures remain blocking.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BEN_REGBOD.GATE_EXECUTION | decision | 50 | execution_gate | ready->BEN_REGBOD.READY_FOR_APPROVAL;blocked->BEN_REGBOD.HANDLE_ISSUE | BEN_REGBOD.FINAL_WARNINGS | stop | Confirm mandatory preflight, final values, decisions, revalidation, and final warning acknowledgement before core.data-loader handoff and preview; retain its separate artifact approval without requesting a duplicate approval here |
| BEN_REGBOD.HANDLE_ISSUE | step | 90 | error_handler | handled->BEN_REGBOD.RETURN_ISSUES | none | stop | Disclose mandatory blockers or preserve a pending recommendation decision/acknowledgement and exact evidence for resume; acknowledged input-name duplication is not blocking |
| BEN_REGBOD.READY_FOR_APPROVAL | terminal | 100 | terminal | none | BEN_REGBOD.GATE_EXECUTION | stop | Ready for core.data-loader immutable artifact preparation, validation, preview, and separate approval; no upload or initiation is authorized by this terminal |
| BEN_REGBOD.RETURN_ISSUES | terminal | 110 | terminal | none | none | stop | Blocking issue or pending decision safely disclosed with resume context |
