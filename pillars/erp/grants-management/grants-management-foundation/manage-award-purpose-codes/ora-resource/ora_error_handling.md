# Award Purpose Codes Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Input conflict or incomplete scope | Identify the failed rule and stop before preview or submission |
| Approval declined or changed scope | Stop. Reconcile changed evidence before requesting a new approval |
| Write fails or result is uncertain | Stop remaining writes and independently reconcile through supported reads. Preserve known successful results |
| DFF pending after verified bases | Report PARTIALLY_CONFIGURED with actual base results and pending DFF intent |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| BLOCKED | Invalid input or incomplete evidence | Resolve the identified blocker |
| FAILED | Fusion confirms a rejection | Record the safe error summary and reconcile saved state |
| UNKNOWN | Timeout, response loss or indeterminate result | Read back exact state before planning any correction |
| VERIFICATION_PENDING | A write response arrived and saved state has not been established | Perform independent verification |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Approval | Exact target, endpoint and changed values. For staged create, show all base operations and exact pending DFF values together |
| Completion | Approved versus observed values, protected-state verification and per-code base and DFF outcomes |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Interrupted or failed write | No automatic write retry, base create replay, deletion, or alternate write route |
| Validate-only or exact no-op | No execution request |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| GMS.AWARD_PURPOSE_CODES.READ_VERIFIED | terminal | 45 | terminal | none | GMS.AWARD_PURPOSE_CODES.CODES | stop | Return ITEM_READ_VERIFIED and the saved base fields from the independently verified item GET |
| GMS.AWARD_PURPOSE_CODES.PREVIEW | step | 70 | execution_gate | ready->GMS.AWARD_PURPOSE_CODES.VALIDATED;issues->GMS.AWARD_PURPOSE_CODES.BLOCKED | GMS.AWARD_PURPOSE_CODES.DESIGN | stop | Return the proposal for the selected Apps Common Lookups workflow. The proposal grants no approval |
| GMS.AWARD_PURPOSE_CODES.VALIDATED | terminal | 80 | terminal | none | GMS.AWARD_PURPOSE_CODES.PREVIEW | stop | Report VALIDATED_FOR_PREVIEW |
| GMS.AWARD_PURPOSE_CODES.NO_CHANGE | terminal | 90 | terminal | none | GMS.AWARD_PURPOSE_CODES.DESIGN | stop | Report ALREADY_CONFIGURED with no writes |
| GMS.AWARD_PURPOSE_CODES.BLOCKED | terminal | 100 | terminal | none | none | stop | Report the blocker and a safe next action |
