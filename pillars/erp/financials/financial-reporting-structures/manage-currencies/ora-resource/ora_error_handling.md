# Manage Currencies errors and disclosure

Source: supplied prompt, governance/error-handling-guidelines.md and the existing
Data Loader contract. This file owns diagnostics; it does not submit imports.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CUR.DONE | terminal | 60 | terminal | none | CUR.DESIGN | stop | Applicable task validation passed; return results, not approval or import completion |
| CUR.RETURN_ISSUES | terminal | 90 | terminal | none | none | stop | Any input, choice, lookup, dependency or design failure; return accumulated issues |

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing business choice | Identify affected row/field and ask for business intent; do not ask for derivable task/object/territory technical codes |
| Technical contract or coverage gap | Leave unspecified contract cells blank and report import verification pending; permit a clearly marked unverified preparation CSV after applicable checks pass. No target classification, import, failed-import discovery or silent waiver without evidence |
| Catalog/package mismatch | Stop with effective task context, source header/type mismatch and supported next action |
| Auth or transport failure | Core auth may refresh a rejected cached token once for safe reads; stop after that or on missing privileges; no alternative environment |
| Oracle error or uncertain submission | Preserve existing request IDs and original sanitized diagnostic; stop before any retry or alternate route |
| Timeout or failed job | Bound observation at 300 seconds with 15-second intervals only when authorized; retain last status and same-request next-check path. Retrieve ProcessLog/status when available; do not resubmit |
| Partial success | Preserve successes and per-record errors array with non-success status; no automatic rollback or deletion |
| Persistence failure | Report artifact_persistence and preserve safe diagnostics without leaking source rows or secrets; do not declare success |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Missing choices, type/length/date/precision/batch errors | Correct affected input before preview |
| catalog_or_metadata_mismatch | Wrong task/package, unknown contract or incomplete coverage | Resolve technical evidence and regenerate/validate resources |
| auth_expired_or_invalid | Rejected cached token | Core auth single safe-read recovery only |
| authorization_or_privilege | Missing privilege or persistent 403 | Resolve target access; stop |
| transport_or_environment | DNS, VPN, timeout, target mismatch | Diagnose selected environment; no mutation replay |
| fusion_api_error | Fusion rejects a declared operation | Preserve sanitized status/body/ECID and correct cause |
| process_timeout | Authorized polling window expires | Report last status, elapsed wait and same-request next-check path |
| process_failed | Terminal job errors | Retrieve ProcessLog/status and retain partial results |
| artifact_persistence | Unsafe path, failed write, invalid artifact | Resolve workspace issue before readiness |
| approval_blocker | Missing loader approval, unsafe overwrite or unapproved retry | Stop at owning workflow gate |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Preparation/readiness result | Mandatory identity and resolved choices; derived values/sources; applied defaults/evidence; intentionally blank optionals; conditional results; conflicts and coverage; audit handling; business-decision versus technical-gap blockers. Use existing validation/preparation structures |
| Loader preview and initiation | Preserve core.data-loader's exact prescribed reporting and persisted-preflight/Task Hook approval flow; submit only the retained approved artifact with its verified envelopes; do not introduce another approval question or leak internal task-hook details |
| Failure evidence | Selected environment, operation/task, stage, failure class, safe message, recommended action, artifact references and external IDs in project diagnostics; follow loader's public output contract |
| Timeout | ProcessId/requestId, last status, elapsed wait and next-check path in retained diagnostics; user-facing status follows owning workflow |
| Verification | Per-record requested versus observed field differences, no-op/created/failed/pending status and remaining evidence gaps; job success is not matching UI proof |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Unresolved readiness | No import, guessed endpoint, copied audit identity, assumed export coverage or fabricated verification |
| Retry | No automatic upload/import/POST/PATCH/DELETE/ESS replay; only known safe-read recovery through core services |
| Out-of-scope request | No regional fields, flexfields, rates, ledgers, deletion, renaming, SQL or new runtime |
| Sensitive data | Never print/persist credentials, tokens, private keys, authentication caches or customer setup rows in tracked examples |
