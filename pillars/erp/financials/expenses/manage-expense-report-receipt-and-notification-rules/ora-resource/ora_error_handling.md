# Receipt rule errors and completion

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| RECEIPT.ERROR | step | 60 | error_handler | pass->RECEIPT.DONE;fail->RECEIPT.ISSUES | RECEIPT.DESIGN | stop | Task validation conclusion |
| RECEIPT.DONE | terminal | 65 | terminal | none | RECEIPT.ERROR | stop | Applicable task validation checks passed |
| RECEIPT.ISSUES | terminal | 70 | terminal | none | none | stop | Any failed or incomplete gate |

## Error Situations

| Situation | What Should Happen |
|---|---|
| Duplicate rule name | Show the duplicate-name message returned by Fusion and confirm the correct rule name. SRC-RECEIPT-PRIMARY-EO |
| Invalid positive day value | Show the invalid-value message returned by Fusion and ask for a corrected value. SRC-RECEIPT-PRIMARY-EO |
| Date bounds or assignment overlap | Report the Fusion message with the affected assignment key. SRC-RECEIPT-ASSIGN-EO |
| FSM receipt-rule export reports access denied | Stop and retain sanitized service/process diagnostics. Verify authenticated account and effective service privilege; a visible job-role assignment alone is not proof of effective service authorization. SRC-RECEIPT-WS-SECURITY |
| Import behavior remains unverified | Report the precise missing contract. Do not replace uncertainty with an unsupported-product claim or an invented endpoint. |
| Submission fails or outcome is unknown | Stop before retry. Use the active core status workflow with original accepted identity; do not resubmit automatically. |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Input validation | Known-invalid type, value, identity or package shape | Correct input before candidate creation |
| Evidence unresolved | Lifecycle, lookup or omission semantics not qualified | Obtain exact source or the permitted field-specific governed decision |
| Auth/authz | Service permission denied | Verify target account and effective privilege through the routed diagnostics workflow |
| Process failed or timeout | Fusion process rejects or stops completing | Use current loader/status contract; retain permitted diagnostics and do not retry a write automatically |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Validation conclusion | Exact task, operation, keys, checks and unresolved fields; RECEIPT.DONE means task validation only, never import completion. |
| Current core handoff | Run Book owns orchestration. Data Loader owns processing, immutable preview, approval and writes; defer session retention and accepted-initiation behavior to the selected core. |
| Completion | Persisted-state verification is required; no deletion or end-date success inferred from current export absence. |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Unknown identity, audit/key mutation or proven-invalid input | Do not bypass these controls with a generic uncertainty override |
| Unresolved operation | Do not invent create/update capability to satisfy a test or adapter gate |
| Lost or expired loader session | Do not replay approvals or persist a recovery envelope; follow current core protocol |
