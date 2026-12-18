# Audit-list errors and governed handoff

## Assignment-only delegation

For an explicit `AUDIT_LIST` Business Unit assignment-only request routed from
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
| Root Name duplicates existing rule | EO uniqueness can surface FND_CMN_OBJECT_NAME_EXISTS; disclose affected field and stop on actual EO rejection; existing root identity is first mapped through the reviewed helper |
| Enabled criterion missing threshold/list-days | EO conditional validation uses FND_CMN_CMPLT_FLDS; identify missing related values; do not invent them |
| Generic import helper failure | Helper key substitution wraps failures as JboException; readXML records row/processing errors in MigratorStatus; task AM catches exceptions. Preserve diagnostics and stop the attempt; no automatic retry. Field-specific currency/flag failures remain unqualified |
| Process timeout or uncertain import outcome | Disclose identifiers/status through approved process evidence and reconcile before any separately approved retry |
| UI Edit/Delete disabled | Check assignment status evidence and privilege independently; disabled control alone does not prove authorization failure |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Input validation | Source-proven required/type/value/date condition fails | Ask for corrected business input |
| Auth/authz | Exact server permission denial or authorized identity check establishes it | Use the security/authentication workflow; do not broaden access automatically |
| Process timeout | Existing submitted request has not reached a terminal state | Read-only monitor/reconcile through active workflow; no resubmission |
| Authoring gap | Applicable field-resolver contract incomplete | Return exact evidence_unresolved field and required source/verification action; an explicit governed application-validation choice can address only eligible uncertainty, never hard controls |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Before preview | Task, intended operation, normalized business identity, changed values, preservation scope and unresolved blockers |
| Before import | Current Data Loader immutable preview and current session approval must bind the exact environment and candidate |
| Failure | Sanitized error, affected field/record, known process state, verified effects and one safe next action |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Uncertain side effect | No automatic retry, cancellation, overwrite or duplicate submission |
| Sensitive evidence | Never persist credentials, OAuth material or protected payloads in task artifacts |
| Missing applicable field contract or public endpoint | No invented implementation, alternate transport, first-match selection or hidden default |
| Incomplete registry | No claim of executable readiness from compilation alone |

Sources: SRC-CODE-AUDLIST-ROOT-EO; SRC-CODE-AUDLIST-ASSIGN-EO; SRC-CODE-AUDLIST-ASSIGN-EOIMPL; SRC-CODE-AUDLIST-AMIMPL; current repository Run Book/Data Loader contract. Exact links and authority boundaries: ../references/source-register.json.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| AUDLIST_HANDOFF | step | 9 | execution_gate | success->AUDLIST_DONE;failure->AUDLIST_ERRORS | AUDLIST_DESIGN | stop | Always |
| AUDLIST_DONE | terminal | 10 | terminal | none | AUDLIST_HANDOFF | stop | Rules validated; returns to governing workflow only |
| AUDLIST_ERRORS | step | 11 | error_handler | failure->AUDLIST_RETURN_ISSUES | none | stop | An upstream validation or authoring gate fails |
| AUDLIST_RETURN_ISSUES | terminal | 12 | terminal | none | AUDLIST_ERRORS | stop | Return affected facts and unresolved blockers |
