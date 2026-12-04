# Manage Banks Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Country lookup returns zero or multiple active matches | Stop and request one exact Country; do not invent a code |
| Create duplicate lookup finds the requested HomeCountry + BankName | Stop as already existing; do not generate a create candidate |
| Update lookup returns zero exact original-selector matches | Stop with target-not-found and retain the lookup receipt |
| Update lookup returns multiple exact original-selector matches | Stop with target-ambiguity; do not choose a row automatically |
| Unrelated duplicate rows are returned | Ignore them unless they match the requested portable identity |
| Filtered export is unavailable, stale, mismatched, nonterminal, or failed | Stop the live path; do not fall back to a full current-data export |
| Template contains current data or update source is stale | Invalidate the source package and obtain a fresh operation-appropriate export |
| Candidate does not contain exactly one requested row | Reject and rebuild; do not remove or select rows silently |
| Field or package validation fails | Return the field, rule, safe value summary, and corrective action without exposing internal implementation controls |
| Data Loader result is uncertain | Check the existing process through Core Data Loader; never retry a write automatically |
| Targeted verification is missing, duplicated, or mismatched | Record the exact reconciliation failure and stop before any retry |
| Rename leaves an unchanged original identity or lacks the desired identity | Preserve the source, candidate, process, and verification artifacts; stop and diagnose without automatic retry |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Broad export is the only available source | Do not use it as the live sparse candidate source |
| Address, contact, branch, account, or BankAdminEmail request | Do not include it in this task |
| Sensitive bank values appear in diagnostics | Do not persist raw taxpayer IDs, bank numbers, or complete customer rows in reusable files or logs |
| A server-side rule is not modeled offline | Do not expose technical switches or claim guaranteed server acceptance |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BANK.READY_FOR_HANDOFF | terminal | 50 | terminal | none | BANK.ENFORCE_SCOPE | stop | One-row candidate checks passed for Core Data Loader preview; no Fusion write occurs here |
| RETURN_ISSUES | terminal | 60 | terminal | none | none | stop | Any validation, lookup, dependency, design, or package blocker requires a safe stop |
