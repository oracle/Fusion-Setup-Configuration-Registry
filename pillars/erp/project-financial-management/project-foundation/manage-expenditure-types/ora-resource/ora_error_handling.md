# Expenditure Type Error Handling and Handoff

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing, invalid or held input | Return exact fields/record and corrective action; build no submission artifact for a held branch |
| Failed/incomplete target read | Report target, declared resource or owning export, scope, status and missing evidence. Do not report absence, invent data or use an arbitrary fallback |
| Existing exact identity | Hold create; preserve current data and reconcile the record or obtain an explicitly chosen new name |
| Update identity conflict or set-code replacement | Hold the update with the exact reason before creating a submission artifact. Report a no-op when all requested values already match |
| Reference or native schema mismatch | Stop the affected preparation and show the exact field/header/key, supplied value and expected target evidence; refresh only through its owning workflow |
| Import validation failure | Retain task/target, immutable digest, external IDs, row-level messages and logs; identify the failing parent/child and hold completion |
| Timeout or lost response/receipt | Report last known state and reconcile/poll the same operation before another submission; do not replay a write |
| Partial acceptance or readback mismatch | Preserve known successful state and error evidence. Compare actual parent/class/set values; no automatic rollback or passing result is claimed. Any correction requires a new preview and loader approval |
| Unsupported write route | Refuse direct product REST writes, arbitrary upload/import or UI fallback; use the selected core.data-loader FSM route only |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Missing/invalid input, unsupported operation or excess records | Return precise corrections without a submission |
| catalog_mismatch | Wrong target/task or unsupported current CSV flag | Correct selected task/environment evidence |
| auth_authz | Read/import access is rejected | Use the declared authentication/access workflow; never interpret denial as absence |
| transport_environment | Request, network or artifact retrieval fails | Retain diagnostics and retry only safe declared reads after correction |
| artifact_persistence | Package, receipt or status evidence cannot be safely retained | Hold submission or reconcile an already accepted request; never issue a replacement write to recover a missing file |
| approval_blocker | Immutable approval missing, declined, stale or mismatched | Obtain the owning loader's exact-action approval once for the current artifact |
| process_failed_or_timeout | Import fails, remains nonterminal or has uncertain result | Retain IDs/status/logs and reconcile before any new action |
| verification_incomplete | Native/header/child readback is missing or differs | Hold business completion and report the exact discrepancy |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Validated preparation | Exact target/task/operation, each name, canonical references, normalized flags/date/UOM mapping, native schema/baseline evidence, unverified tax eligibility and all blockers |
| Runtime preview | Complete parent/class/set/tax changes, preserved/held fields, package path/digest and selected core.data-loader FSM action; preview and approval belong to that exact target/operation/bytes |
| Submission/status | Durable data-set/migration/request IDs, timestamps, latest or terminal state, logs, row errors and partial successes |
| Completion | Independently compared parent and every requested class/set/tax child for every supplied/defaulted value and relevant preserved state. Preparation, loader acceptance and terminal execution remain distinct results |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Missing evidence or held scope | No invented source, local authority, input, reference, schema, API, identifier or operation |
| Approval not current | No upload/import or direct REST mutation; no reuse of approval for changed bytes/target/action |
| Uncertain or failed prior execution | No automatic resubmit, upsert, rollback or mechanism change |
| Testing handoff | Do not describe compiler/schema validation or a prepared Run Book as a successful create; report not-run until actual terminal success and matching readback |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ETYPE.HANDOFF | decision | 80 | execution_gate | prepared->ETYPE.DONE;not_ready->ETYPE.ISSUES;declined->ETYPE.REFUSAL | ETYPE.DESIGN | stop | Return locally assembled preparation after DESIGN; shared validators and core Data Loader immutable approval remain required before any later write |
| ETYPE.DONE | terminal | 90 | terminal | none | ETYPE.HANDOFF | continue | Preparation is complete; this terminal does not claim a Fusion submission or runtime success |
| ETYPE.ISSUES | terminal | 100 | terminal | none | none | continue | Return actionable validation/read/dependency/evidence issues without a write |
| ETYPE.REFUSAL | terminal | 110 | terminal | none | none | continue | Held operation, identity conflict, failed design gate or declined execution |
| ETYPE.UPDATE_HANDOFF | decision | 84 | execution_gate | prepared->ETYPE.UPDATE_DONE;not_ready->ETYPE.ISSUES;declined->ETYPE.REFUSAL | ETYPE.UPDATE_DESIGN | stop | Return the exact update package and before/after preview to the existing validators and core Data Loader approval workflow |
| ETYPE.UPDATE_DONE | terminal | 92 | terminal | none | ETYPE.UPDATE_HANDOFF | continue | Update preparation complete; no import or readback is claimed |
| ETYPE.UPDATE_NOOP | terminal | 94 | terminal | none | ETYPE.UPDATE_DESIGN | continue | All requested update values already match; no package or loader call |
