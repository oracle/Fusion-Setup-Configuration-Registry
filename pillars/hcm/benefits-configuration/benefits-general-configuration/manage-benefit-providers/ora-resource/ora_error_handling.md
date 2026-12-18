# Benefit Provider Error Handling

Follow the parent [skill's preflight, failure, and redaction contract](../SKILL.md#preflight-checks).
Classify failures as `input_validation`, `catalog_or_metadata_mismatch`,
`auth_expired_or_invalid`, `authorization_or_privilege`,
`transport_or_environment`, `fusion_api_error`, `artifact_persistence`,
`approval_blocker`, `process_failed`, or `process_timeout`. Record only redacted
diagnostic metadata and a safe next action; retain core.data-loader's memory-only
artifact and approval boundaries. Never retry mutations automatically or expose
secrets.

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
| BEN_PROVIDER.GATE_EXECUTION | decision | 50 | execution_gate | ready->BEN_PROVIDER.READY_FOR_APPROVAL;blocked->BEN_PROVIDER.HANDLE_ISSUE | BEN_PROVIDER.FINAL_WARNINGS | stop | Confirm mandatory preflight, final values, decisions, revalidation, and final warning acknowledgement before core.data-loader handoff and preview; retain its separate artifact approval without requesting a duplicate approval here |
| BEN_PROVIDER.HANDLE_ISSUE | step | 90 | error_handler | handled->BEN_PROVIDER.RETURN_ISSUES | none | stop | Disclose mandatory blockers or preserve a pending recommendation decision/acknowledgement and exact evidence for resume; acknowledged input-name duplication is not blocking |
| BEN_PROVIDER.READY_FOR_APPROVAL | terminal | 100 | terminal | none | BEN_PROVIDER.GATE_EXECUTION | stop | Ready for core.data-loader immutable artifact preparation, validation, preview, and separate approval; no upload or initiation is authorized by this terminal |
| BEN_PROVIDER.RETURN_ISSUES | terminal | 110 | terminal | none | none | stop | Blocking issue or pending decision safely disclosed with resume context |
