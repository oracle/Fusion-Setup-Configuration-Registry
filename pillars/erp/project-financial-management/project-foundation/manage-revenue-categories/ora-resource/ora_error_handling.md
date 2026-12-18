# Revenue Category Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing/invalid inputs | Classify input_validation; report row and field; no partial package |
| Spaced code awaiting decision | Apply the owning design rule: strongly recommend an underscore-separated replacement, explain possible API access/update problems, and ask for confirmation without offering the keep-spaces alternative initially. If the user explicitly insists on the exact code, record the decision; do not rename existing identities or treat acknowledgment as load approval |
| Negative or fractional supplied DisplaySequence | Apply input/design owner results; ask for a positive whole number such as 10 or 20 and wait before preview. Never round, take absolute values or substitute a value; zero is accepted and omitted existing sequences are preserved |
| Wrong task/schema/native scope | Classify catalog_or_metadata_mismatch; stop; preserve source artifacts |
| 401/403 | Owning auth/client may refresh a cached token once; then auth_expired_or_invalid or authorization_or_privilege; no task-owned token logic |
| Read transport failure | transport_or_environment; only owner-bounded read retry; no absence conclusion |
| Fusion API error | fusion_api_error; capture sanitized status, endpoint path, ECID and error summary |
| Required export unknown status with ZIP | Apply the owning Async evidence disposition in ora_reference_lookups.md, inspecting existing async downloads first. A bound successful terminal process log plus all download, archive, scope and freshness checks can resolve acquisition without a status waiver. Preserve raw status/exit. Unresolved or contradictory evidence still blocks; no automatic resubmission, invented owner success or silent schema-mode switch |
| Export/live audit-only differences | Apply the owning Audit reconciliation rule; retain raw markers and counts, compare business fields independently and scope customer-provenance checks to requested updates. Never block an absent-code create solely on unrelated audit-string differences or erase genuine business drift/seed protection |
| Native clear/parser ambiguity | Require explicit clear_fields for allowed customer optional fields and apply references/native-fsm-contract.md; reject ambiguous null/blank or conflicting values; no guessed sentinel or conversion into preservation |
| Job timeout | process_timeout; stop polling; record task/environment/process, last status, elapsed wait and supported next check; ask before retry |
| Terminal failed/completed errors | process_failed; retrieve owner ProcessLog/status when available; retain per-code errors and partial successes |
| Lost response or partial import | UNKNOWN/PARTIALLY_CONFIGURED; reconcile original operation through authorized status/independent reads; no blind replay, rollback or cleanup |
| Saved state mismatch | FAILED or VERIFICATION_PENDING; distinguish requested and observed fields, omitted-field/unrelated-row drift; do not claim completion |
| Cannot persist | artifact_persistence; stop handoff and report safe recovery; never resubmit external operation to recreate local output |
| Missing live approval | approval_blocker; retain the owner-generated preflight and preview without submission; never manufacture approval or a task-validation envelope |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| MISSING | Required input, evidence, privilege or active context absent | Resolve named owner gate |
| UNSUPPORTED | Requested action outside bounded scope | Separate reviewed authoring scope |
| FAILED | Known validation, catalog, auth, transport, API, process or persistence failure | Return exact class and diagnostics |
| UNKNOWN | Outcome uncertain | Reconcile without replay |
| VERIFICATION_PENDING | Accepted/saved but independent evidence incomplete | Authorized read-only verification |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Proposal | Exact target, code-level operation, supplied/defaulted values, preserved omissions, no-ops and blockers |
| Live preview | Owning Loader approval-required Markdown verbatim after preflight and Task Hook rules pass; contextual approval bound to the exact immutable artifact/preview; only owner-generated approval and verified archive envelope may be submitted |
| Outcome | Accepted initiation, terminal process result, per-code verified saved state, preservation and availability separately; sanitized errors array on partial/failure |
| Diagnostics | Project run record with status, stage, failure_class, message, recommended_action, environment, artifact_refs and known external job IDs; no credentials/tokens/private keys/opaque links or full raw responses; protected transient preflight/preview/approval envelopes stay under owner controls and out of business reports; persist the required redacted Loader/Task Hook final evidence |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Failed route | No direct REST mutation, browser save, alternate loader, internal framework Python function or private adapter |
| Unknown write | No automatic resubmission, rollback, deletion or implicit upsert |
| Auth and artifacts | No token/cache in repository/project, secret output, unsafe ZIP extraction, symlink output or silent overwrite |
| Source gaps | No fabricated defaults, parent, provenance, parser result, qualification or approval |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| REVCAT.PREVIEW | step | 70 | execution_gate | ready->REVCAT.VALIDATED;issues->REVCAT.ISSUES | REVCAT.DESIGN | stop | Confirm proposal/source gates only; later owning Loader preview and live approval remain mandatory |
| REVCAT.VALIDATED | terminal | 80 | terminal | none | REVCAT.PREVIEW | stop | Return VALIDATED_FOR_PREVIEW, never saved/completed |
| REVCAT.NO_CHANGE | terminal | 90 | terminal | none | REVCAT.DESIGN | stop | Return ALREADY_CONFIGURED only with complete exact state comparison |
| REVCAT.ISSUES | terminal | 100 | terminal | none | none | stop | Return named blocker/failure and one safe next action |
