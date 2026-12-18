# Transfer Price Schedule Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Input or design conflict | Identify the exact header/line, field and rejected value. Stop before preview; correct input and revalidate |
| Missing or failed reference read | Report missing versus ambiguous versus inaccessible distinctly; preserve the receipt and never treat failure as absence |
| Header accepted and a line rejected | A header may already be committed; invalid-reference lines can be excluded while other rows proceed. Enumerate every persisted, rejected and unverified header/line independently |
| Lost response, timeout or missing receipt | Report the operation as unknown with its last known ProcessId/status and artifact. Reconcile the same process and target state; never replay or submit a replacement automatically |
| Terminal success but mismatched readback | Report failed acceptance or partial result with intended and observed values; no downstream assignment handoff |
| Changed target, values, references or package | Invalidate prior preview/approval and return through the normal Task Hook workflow |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Input validation or catalog mismatch | Wrong scope, native shape, task or field | Correct the exact input/identity; rebuild and revalidate |
| Auth/authz or transport/environment | Reference or execution service denies access or fails | Restore the declared route; do not switch mechanism |
| Fusion API, process failed or timeout | Service rejects, process fails or remains pending | Retain ProcessId, logs and per-row diagnostics; resume GET/status/readback only |
| Artifact persistence or approval blocker | Durable receipt or immutable approval unavailable | Stop before write; recover evidence or obtain approval for the exact revised artifact |
| Partial or unknown result | Some rows persist or verification is incomplete | Preserve all known outcomes; prepare a corrective plan with distinct approval |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Preview | Exact target and task, create operation, new names, every header/line field, supplied versus defaulted values, excluded scope, preserved state, native package SHA-256 and declared route |
| Submission | Design approval is separate from core.data-loader's runtime approval. Return ordered Task Hook findings through the installed Loader workflow for its exact final upload artifact, then use its prescribed preview and single artifact-specific approval. Let the Loader persist and verify its immutable artifact and preflight/Task Hook envelopes; do not create substitute approval evidence or require a retained process. Missing or changed protected artifacts or target/Run Book context require fresh validation and approval. Preserve permitted sanitized acceptance identifiers and task-owned preparation references before any separately selected status check |
| Completion | Terminal status, actual localized diagnostics, every business identity and independent readback, baseline preservation and next action; accepted request or loaded-row count alone is not verified completion |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Existing identity or replay | Do not update, merge, clear, delete, rename or replay through this skill |
| Partial/unknown import | Do not claim atomic rollback, automatically delete a header, or retry a state-changing request |
| Unverified route or technical context | Do not guess native fields, use direct REST writes, switch to UI/FBDI/HDL/ESS or override missing task validation |
| Sensitive information | Do not print tokens, authorization headers, credentials, private keys or unnecessary customer export contents |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TPS.EXECUTION_GATE | decision | 6 | execution_gate | prepared->TPS.DONE;blocked->TPS.ISSUES | TPS.DESIGN | stop | Return validated task results to the owning validator; require normal Data Loader preparation, immutable preview, approval and durable receipt before any import. Validation alone never submits |
| TPS.DONE | terminal | 7 | terminal | none | TPS.EXECUTION_GATE | stop | Return successful validation results and the declared execution handoff; import acceptance and independent business verification remain separate |
| TPS.ISSUES | terminal | 8 | terminal | none | none | stop | Return accumulated input, reference, dependency, design or execution-gate issues; no mutation |
