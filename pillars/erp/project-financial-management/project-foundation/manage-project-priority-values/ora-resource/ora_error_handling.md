# Project Priority Values Error Handling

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
| Customer preview | Environment, exact lookup type, operations, codes, before and after business values, defaults and any pending DFF values. Disclose possible partial saves |
| Internal execution record | Exact method, endpoint, body and preview fingerprint, with opaque item identities retained in runtime memory only |
| Completion | Approved versus observed values, protected-state verification and per-code base and DFF outcomes |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Interrupted or failed write | No automatic write retry, base create replay, deletion, or alternate write route |
| Validate-only or exact no-op | No execution request |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFPR.NATIVE_PREVIEW | step | 28 | execution_gate | ready->PJFPR.NATIVE_READY;issues->PJFPR.BLOCKED | PJFPR.NATIVE_CHECK | stop | Return qualified native inputs to the Data Loader Task Hook. Data Loader owns preview authorization and dispatch |
| PJFPR.NATIVE_READY | terminal | 29 | terminal | none | PJFPR.NATIVE_PREVIEW | stop | Report native input ready for the owning workflow with evidence and verification expectations |
| PJFPR.READ_VERIFIED | terminal | 45 | terminal | none | PJFPR.CODES | stop | Return ITEM_READ_VERIFIED and the saved base fields from the independently verified item GET |
| PJFPR.PREVIEW | step | 70 | execution_gate | ready->PJFPR.VALIDATED;issues->PJFPR.BLOCKED | PJFPR.DESIGN | stop | Return the proposal for the selected Apps Common Lookups workflow before requesting approval |
| PJFPR.VALIDATED | terminal | 80 | terminal | none | PJFPR.PREVIEW | stop | Report VALIDATED_FOR_PREVIEW |
| PJFPR.NO_CHANGE | terminal | 90 | terminal | none | PJFPR.DESIGN | stop | Report ALREADY_CONFIGURED with no writes |
| PJFPR.BLOCKED | terminal | 100 | terminal | none | none | stop | Report the blocker and a safe next action |
