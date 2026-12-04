# Payables lookup REST errors and verification

Scope: AP_MANAGE_PAYABLES_LOOKUPS, Financials / Payables.
Use the [Payables transport contract](../references/generic-lookup-writes.md#write-transport),
which reuses Core services, for transport errors, safe diagnostics and bounded recovery.

## Error Situations

| Situation | What Should Happen |
|---|---|
| CODE_UPDATE_UNSUPPORTED | Stop at intake before authentication, discovery, live reads, preview or approval; do not use Core, FSM, create/upsert or another category as a workaround; receipts and approvals cannot enable this operation |
| FSM_IMPORT_REQUIRED from the REST checker | Route view-200 code creation to references/fsm-code-create.md; do not send any lookup-code REST POST or treat this receipt as FSM validation |
| View-200 creation export omits the parent or lacks required parent context | Use the conditional REST resolver in the reference rules; stop if it cannot establish the required exact current context. Duplicate or conflicting evidence remains a blocker |
| Independently verified parent is missing from a completed task export | Report limited export coverage and continue code-only preparation under the design rules; do not classify the parent as missing, recreate it or require an exported parent row solely because this export omitted it |
| Code-only candidate fails current CSV or Data Loader validation | Stop before upload with the specific unresolved mapping or parent-member omission contract, exact affected identity and safe resume step; do not claim an import rejection when none was submitted |
| Parent or code evidence belongs to another view | Reject mismatched evidence under the reference rules; report expected and observed identity without treating the row as a collision, a verified parent or successful readback |
| FSM package, task support, approval or verification evidence is missing | Stop the import with the exact prerequisite; no direct lookup REST fallback |
| Missing or malformed request | Return the affected field and correction; do not silently coerce |
| BOSS reference scope or environment/client binding is missing or changed, or Fusion selfDetails fails | Stop before taxonomy; report the failed service and stage. Never send a BOSS token to selfDetails, substitute Fusion scope for taxonomy or infer BOSS identity |
| 401 or 403 | Report auth/authz; do not interpret inaccessible data as absence |
| Missing or ambiguous existing parent, type-update target or read item address | Resolve that specific context for a supported operation; never guess opaque resource keys; expected absence of a new type uses its create workflow |
| Type-create collision, wrong query scope or unresolved module | Stop before POST; do not convert create into update or change the requested view |
| Type POST persists unexpected identity, module or ownership | Report partial/unverified execution; no automatic child creation, compensating delete or second type POST |
| Child code POST is unavailable for a view | Evaluate parent-type POST against its separate type-create contract |
| Identity discovery returns multiple distinct type/view candidates | Ask the user to choose using the returned view IDs and owning applications; no first-match or AP-ID assumption |
| Identity discovery returns zero matches or incomplete/invalid evidence | Report not found or the evidence/auth failure; do not ask the user to supply SQL or a guessed view as the normal resolution path |
| Unsupported body field or policy conflict | Return the field/rule and current evidence |
| CODE_NOT_VISIBLE from code audit retrieval | Report that the selected API did not expose the code; do not assert absence, ask for absence proof, substitute parent audit values, or switch category to bypass visibility |
| Fusion rejects a request | Retain sanitized HTTP status, error and request identifier; disclose partial effects |
| Timeout or uncertain write outcome | Reconcile the original request with reads before considering another write |
| Verification differs from requested state | Report incomplete verification and the exact differences |

## Disclosure Rules

Classify failures using the repository taxonomy: input_validation for malformed
requests or policy failures, authorization_or_privilege for denied access,
auth_expired_or_invalid for rejected authentication, transport_or_environment
for HTTP timeouts/connectivity, fusion_api_error for rejected operations or
invalid service responses, artifact_persistence for evidence I/O, and
approval_blocker for missing or stale write approval. These synchronous requests
do not start or poll background jobs. Use the shared request timeout and
single-request write transport; an uncertain write is not safe to replay.

| Gate | What Must Be Shown |
|---|---|
| Preview | Exact selected environment, resource, method, body, intended effect and rule results |
| Mutation | Current approval bound to the preview fingerprint |
| Completion | Fresh resource values satisfy the supported requested changes; type updates preserve unrelated values against captured before-state; disclose unverified readback |
| Failure | Failure class, sanitized identifiers, partial result and safe resume action |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Lookup-code update is requested | No live lookup, request preparation, approval or execution; no fallback through another skill or route |
| Write is uncertain | No automatic POST, PATCH or DELETE replay |
| Request changed after approval | No reuse of stale approval |
| GET succeeds | Do not infer permission to mutate |
| HTTP write succeeds | Do not report verified completion until the follow-up GET is reconciled |

Recovery is a new explicitly reviewed REST operation using current state. Never assume an
automatic compensating write. Keep credentials and protected payloads out of diagnostics.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| APLKP.GATE | decision | 60 | execution_gate | ready->APLKP.RETURN_VALIDATION;blocked->APLKP.ERROR | APLKP.DESIGN | stop | Return rule readiness to the selected REST workflow or Core Data Loader FSM preflight; preparation alone is not readiness to import |
| APLKP.RETURN_VALIDATION | terminal | 65 | terminal | none | APLKP.GATE | stop | Return validation results; the selected caller retains package validation, preview, approval, execution and verification |
| APLKP.ERROR | step | 70 | error_handler | disclosed->APLKP.RETURN_ISSUES | none | stop | Disclose the exact rule, reference, approval or REST failure |
| APLKP.RETURN_ISSUES | terminal | 80 | terminal | none | none | stop | Return blocking issues and a safe resume action |
