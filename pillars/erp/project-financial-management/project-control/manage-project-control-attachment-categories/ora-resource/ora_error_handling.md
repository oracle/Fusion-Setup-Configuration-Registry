# Attachment category execution and recovery

## Error Situations

| Situation | What Should Happen |
|---|---|
| Task rules passed | Return validation results to invoking owner; success of this graph is not native submission or saved-state success |
| Owner execution handoff | Require genuine task/target/sequence, verified Core retained preflight, final immutable ZIP/SHA256 and evaluated ordered ruleResults before build-data-load-preview. Approval is obtained by the owning workflow after preview. Use public approval/archive verification and pass taskValidationEnvelope unchanged to retained-preflight submission; no task-local upload/import/status implementation |
| No change needed | Return verified ALREADY_MATCHES with exact compared evidence; skip mutation |
| Native process failure | Retain original process and per-file/row diagnostics through owner; the first failed file stops later files; earlier batch commits may survive and pending work may roll back; compare each requested row and preserve partial successes |
| Lost response or timeout | Unknown outcome; use same-process status recovery when requested; never replay POST/import |
| Display name changed by native conflict handler | Suffixed/truncated or otherwise changed UserName fails exact business outcome; reconcile instead of silently accepting |
| Post-state mismatch | Report failed/unknown records and remaining assertions; no automatic corrective load or cleanup deletion |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Bad fields, duplicates, incompatible column intentions or malformed native shape | Correct inputs before new preview |
| catalog_or_metadata_mismatch | Wrong task, target, template or member/alias | Resolve exact catalog/template binding |
| auth_authz | Expired authorization or denied access | Delegate to authentication/privilege owner |
| transport_environment | Unavailable target or response loss | Preserve known state; use owner recovery |
| fusion_api | Native validation/server error | Retain redacted original diagnostic |
| process_timeout | Terminal status not observed in owner window | Report same process, last status, elapsed wait and next-check path |
| process_failed | Terminal failure or partial commit | Independent reconciliation before corrective approval |
| artifact_persistence | Durable export/result save failed | Report failure; preserve available refs |
| approval_blocker | Missing genuine context or owner approval | Stop before mutation |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Before owner preview | Exact requested category keys, fields, clears and pairs; preserve Data Loader final-preview presentation contract |
| After terminal process | Per-record created/updated/reused/failed/unknown; exact requested state and preservation comparisons; job success alone insufficient |
| Durable outcomes | Project-owned sanitized results and original native request identifiers; retain only Core-prescribed preflight/validation outputs, keeping returned envelopes unchanged and redacting sensitive payloads |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Missing selected route/context/readback | No fabricated context, direct core-function calls, browser fallback or guessed endpoint |
| Retry or compensation | No automatic POST/import replay; no cleanup deletion; no package-wide rollback claim |
| Credentials or sensitive logs | Do not print or persist tokens, secrets, private keys, authorization headers or sensitive payloads |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PCAC.EXECUTION_GATE | step | 60 | execution_gate | passed->PCAC.RULES_READY;failed->RETURN_ISSUES | PCAC.DESIGN | stop | Every request |
| PCAC.RULES_READY | terminal | 65 | terminal | none | PCAC.EXECUTION_GATE | stop | Task rules satisfied; return to invoking owner for preview, not saved-state completion |
| RETURN_ISSUES | terminal | 70 | terminal | none | none | stop | A prior node fails or required evidence/approval is missing |
