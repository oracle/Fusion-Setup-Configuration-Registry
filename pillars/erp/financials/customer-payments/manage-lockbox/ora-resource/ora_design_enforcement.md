# Manage Lockbox — Design enforcement

<!-- fscr-supported-operations: update -->
<!-- fscr-update-fields: AR_LOCKBOX::ContactName, AR_LOCKBOX::Telephone -->

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Exact record verification | Error |  | Zero or multiple baseline matches for a requested existing lockbox | Clarify the bank origination number, lockbox number and set; retain leading zeros. | Explicit scope selection |
| Bulk review | Error |  | Duplicate identities, conflicting intents, or a row with unresolved scope | Report each affected row before accepting the design. Preserve all unrelated rows. | Explicit correction |
| Batch size | Information |  | A proposed receipt batch size is being interpreted as import volume | Record the desired number of receipts per processing batch. | Clarify intent |
| Status or dates | Error |  | An automatic scheduling start/end date is being used as the active/inactive flag | Document the intended status separately. Compare requested fields with the exact-task export header. | Clarify intent |
| Contact update | Error |  | ContactName exceeds 30 characters, Telephone exceeds 20, row match is ambiguous, or an identity value changes | Correct the exact request; change only specified contact values and preserve every other field and row. | Explicit correction |
| Create, delete or rekey | Error |  | Service capabilities are declared but the requested CSV insert, rekey or deletion contract remains unqualified | Report the qualification gap before candidate generation. | Separate qualification required |
| Evidence-unresolved field | Warning |  | Exact update field remains unresolved after all deterministic checks and is declared eligible by the adapter | Offer a target evidence review or an explicit application-validation decision restricted to that operation and field. Record the decision and warning in the blueprint and preview. | Separate informed acceptance only |
| Hard blocker | Error |  | Invalid value, key/audit input, malformed package, unresolved identity, unsupported operation, missing required scope, or absent authority | Fix the blocking condition. Application-validation acceptance cannot waive it. | Correct the condition |
| Set and receipt-source prerequisites | Error |  | Missing or ambiguous set, BU, eligible receipt source, receipt method, bank assignment or numbering evidence for the proposed reference change | Require authoritative scoped evidence. An unresolved-field application-validation choice cannot replace an established dependency, correct an invalid assignment, or enable create. | Verified target evidence |
| Bulk update | Error |  | Any row fails preflight, duplicates another identity, or conflicts with another row | Return all affected rows before candidate generation. Recheck the entire design after correction. | Explicit correction |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LB.DESIGN | decision | 50 | design_enforcement | reviewed->LB.GATE;needs_input->LB.CLARIFY | LB.DEFAULTS | stop | Requested facts and prerequisites have been reviewed |
