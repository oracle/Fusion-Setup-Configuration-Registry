# Balance Exceptions error handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Valid shared OAuth token exists for the selected profile | Reuse it through the shared client; do not require an application browser login or force a new OAuth login for creation |
| API authentication is unavailable or a cached token is rejected | Follow shared authentication recovery; interactive OAuth may be needed for API access, independently of application browser login; do not retry dispatched writes |
| Template export, network, TLS, timeout, or process failure without authentication evidence | Preserve the actual failure class and diagnostics; do not infer token expiry, force login, disable certificate verification, or fall back to UI creation |
| A create/import name exceeds 80 characters | Stop as input_validation before package creation or load approval; state the actual length and maximum, identify the field/row when applicable, and request a corrected name without truncating it |
| Existence query returns no exact match | Report not_found only after complete successful paging; this is not a failure for check-only and not permission to skip create validation |
| Existence query fails or identity/paging is uncertain | Report blocked with the appropriate failure class; do not report absence or ask the business user for a HAR |
| Required input, lookup result, or compatibility rule is missing or invalid | Stop, identify the affected field, and return the safe corrective action |
| FSM returns PAY_HPCM_LEGCODE_LDG_MAND | The import row contains both legislation and LDG scope; preserve the failed request and ProcessLog. For the requested LDG-scoped source, prepare a corrected version with LegislationCode blank, re-evaluate every captured parent row through the FSM import scope gate, and obtain fresh Data Loader approval; never automatically resubmit |
| FSM task capability or template ZIP does not match the selected pod | Stop as a catalog mismatch; do not infer headers, keys, action values, or delete behavior |
| Read-only lookup is unauthorized or unavailable | Stop as auth/authz or transport/environment failure and retain redacted evidence |
| FSM export/import process fails | Persist redacted ProcessLog and status evidence under the implementation project when a project workflow is active; do not retry an import automatically |
| FSM polling times out | Stop with environment, operation, task code, process ID, last status, elapsed wait, and next-check path |
| Another internal Payroll Generic mutation is proposed | Refuse that route; creation remains FSM/Data Loader |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| MISSING | Required user input, exact lookup result, target-pod evidence, or explicit approval is absent | Request the precise missing item |
| FAILED | Validation, catalog, auth/authz, transport/environment, Fusion API, process, or artifact persistence failure occurs | Preserve redacted diagnostics and follow the documented recovery path |
| UNSUPPORTED | Requested action would infer a public endpoint, hidden UI contract, or unsupported FSM layout | Use task-level FSM evidence or obtain a separately approved workflow |
| ALL_GOOD | Validation and design gates pass and the request is ready for the selected FSM execution workflow | Continue only through the selected task-level FSM workflow |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Before live FSM import | Exact target pod, task code PAY_MANAGE_BALANCE_EXCEPTIONS, immutable ZIP/hash, intended operation, validation result, and explicit-approval request |
| After a failed or timed-out FSM process | Environment, task code, process ID, last status, elapsed wait, artifact references, redacted ProcessLog/status evidence, and next safe action |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Display-name lookup has zero or many matches | Do not automatically select a candidate or populate an identifier/code field |
| FSM template/schema is unavailable | Do not manufacture a CSV, ZIP, payload, action value, or key syntax |
| Live import approval is absent or stale | Do not submit or retry an import |
| Report execution is requested without separately approved payroll-flow workflow | Do not submit Run Balance Exception Report |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BE.EXECUTION_GATE | decision | 60 | execution_gate | ready->BE.READY_FOR_FSM;missing->BE.RETURN_ISSUES | BE.ENFORCE_DESIGN | stop | Design enforcement passed |
| BE.READY_FOR_FSM | terminal | 70 | terminal | none | BE.EXECUTION_GATE | stop | FSM execution is selected and all gates pass |
| BE.RETURN_ISSUES | terminal | 80 | terminal | none | none | stop | Any validation, lookup, dependency, design, or execution gate returns an issue |
| BE.EXISTS | terminal | 81 | terminal | none | BE.CHECK_EXISTENCE | stop | One exact existing exception is confirmed; report it and stop duplicate creation |
| BE.NOT_FOUND | terminal | 82 | terminal | none | BE.CHECK_EXISTENCE | stop | Check-only query completed successfully with no exact LDG match |
