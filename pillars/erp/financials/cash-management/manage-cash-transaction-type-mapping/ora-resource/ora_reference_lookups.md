# Cash transaction type mapping reference lookups

All live lookups are read-only and run only when the active project route reaches its authorized reference step. A documented path does not itself authorize an external call.

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| find_receipt_method_by_exact_name | MappingType is RECEIPT | Exact business PmtRctMthdKey; authorized environment context | GET /fscmRestApi/resources/11.13.18.05/receiptMethods | items.Name, items.ReceiptMethodId, hasMore, offset, limit | Safely encode q exact Name equality from PmtRctMthdKey; retrieve all result pages and compare exact Name values. Never infer a value from display-label similarity. | Preserve the exact receipt Name in CSV PmtRctMthdKey. Importer NameAltKey resolves internal ReceiptMethodId; do not put that ID in the CSV. | Client preflight stops for missing reference; importer zero-match validation is not assumed. Client preflight stops on more than one exact match across all pages; never choose the first row. |
| find_disbursement_method_by_exact_code | MappingType is DISBURSEMENT | Exact business PmtRctMthdKey; authorized environment context | GET /fscmRestApi/resources/11.13.18.05/disbursementPaymentMethodsLOV | items.PaymentMethodCode, items.PaymentMethodName, hasMore, offset, limit | Safely encode q exact PaymentMethodCode equality from PmtRctMthdKey; retrieve all result pages and compare exact PaymentMethodCode values. Never infer a value from display-label similarity. | Preserve exact PaymentMethodCode in CSV PmtRctMthdKey; importer copies this code. PaymentMethodName is display-only. | Client preflight stops for missing reference; importer zero-match validation is not assumed. Client preflight stops on more than one exact match across all pages; never choose the first row. |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Query construction | Encode exact q equality safely; use fields, limit and offset; follow every page while hasMore is true. Never concatenate untrusted query syntax. |
| Failed authorization, transport, schema or pagination | Stop as unresolved; do not classify as zero matches or silently fall back. |
| Receipt Name resolved | Keep the name in CSV; importer resolves ReceiptMethodId internally. |
| Payment method label supplied | Require unambiguous documented code resolution and confirmed intent before serialization. |
| TrxType membership | CE_TRX_TYPE EO membership is validated during FSM import; seeded values are examples, not an exhaustive environment population. Exact public CE lookup exposure remains unqualified. When relying on this authoritative FSM validation, label membership unverified until application validation completes; never present a seed example, schema-compatible ZIP or developer approval as prevalidated target membership. |
| MappingType membership | TRX_TYPE_MAPPING source seed/hook supports DISBURSEMENT and RECEIPT; normalize evidenced labels case-insensitively to codes. Do not invent PAYROLL, PMT or RCT CSV categories. |
| Environment context | Recheck deployed route, release and privileges before candidate preparation; documentation is not environment verification. |

## Release and Lookup Qualification

The supplied task ZIPs record `ProcessRelease=11.13.27.01.0`. The reviewed implementation and seed excerpts identify a fixed source revision. Neither establishes seed membership, resolver availability or importer behavior on another deployed release. `26.10.main` identifies the Git target and is not proof of the Fusion release running in a target environment.

For each operation, verify the exact deployed release and current receipt/payment-method references through the authorized project route. Match the requested code/name in that environment; do not infer availability from database columns, another release's seed file, a prior import or an unchanged CSV header. Preserve the declared FSM membership-validation fallback and its uncertainty until the actual result is known. Do not invent a public lookup endpoint or substitute Parse Rule Sets field lookups for this task's references.

## Unresolved Reference Boundaries

| Gap ID | Applicable Fields | Runtime Result | Source IDs |
|---|---|---|---|
| RESOLVER-PAYROLL | PaymentTypeName, LegislationCode | Block payroll serialization and reference changes until zero/multiple-match and exact category contract are qualified | CODE-04; CODE-10 |
| MAPPING-OWNERSHIP | SeededFlag | Block business seed-marker edits; preserve current ownership | CODE-01; CODE-18; CODE-22 |
| IDENTITY-BOUNDARY | ActiveFlag, MappingType, PmtRctMthdKey | Block unqualified identity/status/category transitions; keep baseline fields for TrxType-only updates. This is an update-transition boundary, not a prohibition on supplying identity during create. | CODE-01; CODE-02; CODE-10 |

Sources: CODE-04/05/10/11/17/21/23. Documented collection contracts: [26D disbursement methods](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-disbursementpaymentmethodslov-get.html), [26C receipt methods](https://docs.oracle.com/en/cloud/saas/financials/26c/farfa/op-receiptmethods-get.html). Receipt documentation uses reviewed 26C fallback after 26D page was inaccessible; no deployed-release equivalence is implied. MigratorHelper internals were not located on the reviewed branch.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CTTM.REFERENCE | step | 40 | reference_lookup | pass->CTTM.DESIGN;blocked->CTTM.STOP | CTTM.DEPENDENCY | stop | Applicable task request |
