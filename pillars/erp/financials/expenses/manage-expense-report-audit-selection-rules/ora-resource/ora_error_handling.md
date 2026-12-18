# Audit selection errors and governed handoff

## Assignment-only delegation

For an explicit `AUDIT_RULE` Business Unit assignment-only request routed from
[the assignment skill](../../manage-expense-report-audit-and-receipt-rule-assignments/SKILL.md), apply its
[ora_error_handling.md](../../manage-expense-report-audit-and-receipt-rule-assignments/ora-resource/ora_error_handling.md)
controls at this resource. Require its exact owning-task template, fresh
baseline, complete current-request history and reference evidence, and a
preservation manifest proving all rule definitions and other members unchanged.
The definition-specific rules below apply to rule-definition mutations; their
lookups and defaults do not apply to unchanged retained definitions. Never
select this delegation from a populated child CSV alone or permit mixed
definition/assignment mutations. Unresolved assignment qualifications remain
blocking; this section grants no validation waiver or execution approval.
Core Data Loader owns the final immutable preview and later approval.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Input or known-invalid rule | Return all row/cell issues; no candidate or dropped values |
| Missing reference evidence | Distinguish unavailable/ambiguous/absent; keep affected fields blocked |
| Fusion process timeout/failure | Preserve original request/process identity and available redacted logs; stop before retry |
| Uncertain submission | Never resubmit; recover and monitor original request through core |
| Fusion success with Run Book sync failure | Retain actual Fusion outcome and separate synchronization blocker |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Failure in the corresponding stage | Persist redacted diagnostics and route to the owning workflow |
| catalog_or_metadata_mismatch | Failure in the corresponding stage | Persist redacted diagnostics and route to the owning workflow |
| auth_or_authorization | Failure in the corresponding stage | Persist redacted diagnostics and route to the owning workflow |
| transport_or_environment | Failure in the corresponding stage | Persist redacted diagnostics and route to the owning workflow |
| fusion_api | Failure in the corresponding stage | Persist redacted diagnostics and route to the owning workflow |
| process_timeout | Failure in the corresponding stage | Persist redacted diagnostics and route to the owning workflow |
| process_failed | Failure in the corresponding stage | Persist redacted diagnostics and route to the owning workflow |
| artifact_persistence | Failure in the corresponding stage | Persist redacted diagnostics and route to the owning workflow |
| approval_blocker | Failure in the corresponding stage | Persist redacted diagnostics and route to the owning workflow |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Before import | Exact environment, operation, affected identities, immutable core preview and any specific accepted uncertainty |
| After initiation | Accepted request identity only; do not claim completion |
| After verification | Passed, failed, blocked, skipped and not-applicable cases separately; retained data and cleanup truthfully |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Credentials/session state | Never persist secrets. Follow the selected core retention contract: retain its required file envelopes unchanged; never persist memory-only session payloads/previews/hashes/approval records |
| Task helpers | No direct API writes, alternate browser import, role/privilege changes or synchronization jobs |
| Prior approval | No replay after approved artifact/context changes, memory-only session loss/expiry or ambiguous initiation; follow the selected core for source handling |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| EXMAS_HANDOFF | step | 6 | execution_gate | success->EXMAS_READY;failure->EXMAS_RETURN_ISSUES | EXMAS_DESIGN | stop | Current core governance handoff |
| EXMAS_READY | terminal | 7 | terminal | none | EXMAS_HANDOFF | stop | Preparation only; not import approval |
| EXMAS_RETURN_ISSUES | terminal | 8 | terminal | none | none | stop | Any failed or incomplete prerequisite |
