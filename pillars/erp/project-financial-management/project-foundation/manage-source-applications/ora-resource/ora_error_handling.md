# Source Application Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Invalid/conflicting row or incomplete reference | Block whole request before any selected write; report named row/requirement |
| Code with spaces awaiting decision | Strongly recommend underscores and explain possible API access/update problems, including DFF updates; ask whether to use the suggestion or keep the exact spaced code. No testing/environment details in the prompt; no claim that Oracle universally rejects spaces |
| Spaced code would require DFF/context writes | State that these writes are unsupported by this skill. Keep-spaces approval does not waive the limit. Stop the whole request before any base creation/submission, retain all DFF intent, and ask for a replacement only for a new code. Preserve existing codes and any already saved partial results |
| Negative or fractional DisplaySequence | Ask for a positive whole number such as 10 or 20 and wait; never silently round or take absolute values. Distinguish integer API requirements from the skill recommendation for positive values |
| Denied, failed or incomplete GET | Classify auth/authz, transport or Fusion API failure; never infer absence |
| Native mismatch or missing parent row | Catalog/schema or input-validation blocker; no invented parent, header removal, altered metadata or route substitution |
| Changed source, target or baseline before Loader preview | Reconcile and cancel affected preparation/session; new preview required |
| Lost/expired Loader handle or changed request | Cancel; new supported session and approval; no persisted approval replay |
| Rejected upload/import | Preserve accepted parts, errors and identifiers; no automatic retry |
| Timeout, response/receipt loss | UNKNOWN; stop writes and reconcile original operation through supported status/read routes |
| Partial import | Report persisted, rejected and unverified codes separately with errors array; never assume atomic rollback |
| Accepted import lacks matching readback | VERIFICATION_PENDING or FAILED, not business completion |
| Preserved state differs | Report changed prior rows/parent controls; no automatic deletion or rollback |
| Local artifact persistence fails | Stop affected handoff, preserve existing outputs and reconcile local files without resubmitting Fusion work |
| DFF failure after base creation | PARTIALLY_CONFIGURED with base_state and dff_state per code; retain successful creation, stop writes and reconcile; never rerun FSM/create to fix DFF |
| Unknown DFF or unsupported metadata | Block before base creation; retain user intent and identify field/context gap, no stripping or route fallback |
| REST response loss or failure | Stop mutation sequence; retain known outcomes, reconcile via item and full expanded reads, and require new exact approval for any correction |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| MISSING | Input, access, reference, active task context or runtime approval unavailable | Resolve named gate through its owner |
| UNSUPPORTED | Request exceeds declared create/no-op/DFF-update scope | Separate reviewed workflow |
| FAILED | Known input, catalog, auth/authz, transport/environment, Fusion API, process failure or artifact persistence failure | Disclose exact class and safe diagnostics |
| UNKNOWN | External mutation outcome uncertain | Reconcile original operation without resubmission |
| VERIFICATION_PENDING | Acceptance/terminal status lacks complete matching saved-state verification | Continue authorized read-only verification |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Original preparation | Per-code intended values/defaults/omissions/no-ops and preservation requirements; not Loader internal preview/approval material |
| Runtime preview | For FSM display the owning Loader business preview exactly; for REST display exact target, identities, method, payload and before/after DFF effects and obtain explicit approval immediately before execution |
| Outcome | Separate accepted initiation, terminal job state, per-code observed values, availability and preservation; retain known IDs and errors under project policy |
| Confidentiality | No credentials, tokens, auth codes, opaque links or raw client settings; do not persist Loader internal payloads/previews/approvals |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Unsupported execution | No browser write, undeclared lookup-code mutation, arbitrary HTTP, alternate loader or private core-function adapter; only explicitly selected DFF branches may use core REST writes |
| Partial/uncertain result | No blind replay, implicit overwrite, automatic cleanup or assumed rollback |
| Created code | No implied project import, integration provisioning or smoke-test success |

Use bounded core-client requests (default 60 seconds) and the owning workflow's
polling bounds. On timeout report environment, task, known request/process ID,
last status, elapsed wait and next supported status check. Only the owning read
client may perform its documented authentication recovery; never replay a write.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SRCAPP.PREVIEW | step | 70 | execution_gate | ready->SRCAPP.VALIDATED;issues->SRCAPP.ISSUES | SRCAPP.DESIGN | stop | Require selected phase prerequisites: native source mapping only for FSM; deployed DFF evidence for REST. Return a proposal only; later exact runtime approval remains required by the selected owner |
| SRCAPP.VALIDATED | terminal | 80 | terminal | none | SRCAPP.PREVIEW | stop | Return VALIDATED_FOR_PREVIEW; no import or business completion |
| SRCAPP.NO_CHANGE | terminal | 90 | terminal | none | SRCAPP.DESIGN | stop | Return ALREADY_CONFIGURED for complete exact no-op comparison |
| SRCAPP.ISSUES | terminal | 100 | terminal | none | none | stop | Return named blocker/failure and one safe next action |
