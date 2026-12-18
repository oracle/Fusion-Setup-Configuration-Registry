# Manage Third-Party Administrators Error Handling

| Failure class | Required response |
|---|---|
| `input_validation` | Identify the field and row, request correction, and stop before preview. |
| `catalog_or_metadata_mismatch` | Stop; do not invent alternate classification values, location code, object, or route. |
| `auth_authz` | Outside the location LOV 403 exception, stop after core's permitted refresh and request authorized access restoration. |
| `transport_environment` or `fusion_api` | Report environment and stage; retry only a known-safe read through core. |
| `artifact_persistence` or `approval_blocker` | Stop; preserve the reviewed artifact, revalidate, and obtain appropriate approval. |
| `process_failed` | Preserve diagnostics and confirmed successes; reconcile state before correction. |
| `process_timeout` | Report environment, operation, process ID, last status, elapsed time, and next status-check path. |

Always report a redacted message, artifact reference where available, and one
safe next action. Never automatically retry a mutation, roll back a load, or
expose secrets, tokens, full rows, or protected identifiers.

Input-only name duplication is advisory: present the design recommendation,
record the decision, and permit acceptance of the final warning before loader
preview. Do not classify that best-practice failure as input_validation or a
load blocker after explicit decision and warning acknowledgement. Pending
decisions or acknowledgement pause handoff with the displayed evidence and safe
resume stage preserved. Mandatory validation failures remain blocking.

HTTP 403 from the location LOV is a non-error `unverified_forbidden`
warning under [reference resolution](ora_reference_lookups.md#reference-lov-http-403).
Preserve input and continue independent checks. Do not throw, append a validation
error, fail reference validation or a dependent gate solely for this 403, refresh
authentication, retry, switch endpoints, or claim verified. Missing required
derived source values remain a separate readiness gap before DAT preparation or
preview; never invent values. Loader metadata and supplied HDL key validation
remain mandatory.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BEN_TPA.GATE_EXECUTION | decision | 50 | execution_gate | ready->BEN_TPA.READY_FOR_APPROVAL;blocked->BEN_TPA.HANDLE_ISSUE | BEN_TPA.FINAL_WARNINGS | stop | Confirm mandatory preflight, final values, decisions, revalidation, and final warning acknowledgement before core.data-loader handoff and preview; retain its separate artifact approval without requesting a duplicate approval here |
| BEN_TPA.HANDLE_ISSUE | step | 90 | error_handler | handled->BEN_TPA.RETURN_ISSUES | none | stop | Disclose mandatory blockers or preserve a pending recommendation decision/acknowledgement and exact evidence for resume; acknowledged input-name duplication is not blocking |
| BEN_TPA.READY_FOR_APPROVAL | terminal | 100 | terminal | none | BEN_TPA.GATE_EXECUTION | stop | Ready for core.data-loader immutable artifact preparation, validation, preview, and separate approval; no upload or initiation is authorized by this terminal |
| BEN_TPA.RETURN_ISSUES | terminal | 110 | terminal | none | none | stop | Blocking issue or pending decision safely disclosed with resume context |
