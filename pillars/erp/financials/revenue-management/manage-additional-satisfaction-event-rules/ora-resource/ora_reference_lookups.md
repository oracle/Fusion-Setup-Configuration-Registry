# Additional Satisfaction Event Rule Choice Evidence

Task: Manage Additional Satisfaction Event Rules (ORA_MANAGE_ADDITIONAL_SATISFACTION_EVENT_RULES).

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| resolve_ase_event_code | Normalize an explicitly supplied event | Customer acceptance=ORA_CUSTOMER_ACCEPTANCE; Payment=ORA_PAYMENT; Proof of delivery=ORA_PROOF_OF_DELIVERY | Trimmed case-insensitive exact label or exact package code; SRC-ASE-LOOKUP-SEED / SRC-ASE-UIVO | AdditionalSeTypeCode | Stop unresolved or ambiguous input; never guess |
| resolve_ase_basis_code | Normalize a supplied fulfillment basis | Contract date=ORA_CONTRACT_DATE; First fulfillment date=ORA_FIRST_FULFILLMENT_DATE; Fully satisfied date=ORA_FULLY_SATISFIED_DATE | Trimmed case-insensitive exact label or exact package code; SRC-ASE-LOOKUP-SEED / SRC-ASE-UIVO | AseFulfillmentDateTypeCode | Stop unresolved or ambiguous input |
| resolve_ase_enabled_code | Normalize supplied enabled intent | Yes=Y; No=N | Trimmed case-insensitive label or exact package code; SRC-ASE-UIVO and observed task UI | EnabledFlag | Ask for explicit Yes/No intent |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Code normalization | Local label-to-code mapping is distinct from current environment lookup verification. Do not claim that a mapped code is currently enabled from seed evidence alone. |
| Current event or basis verification | UI source is VrmLookupVO over VRM_LOOKUPS, filtered enabled and active by dates and lookup type. Types ORA_VRM_ADDL_SATIS_EVENTS and ORA_VRM_DATE_ADDL_SATIS_EVENT. SRC-ASE-LOOKUP-VO / SRC-ASE-UIVO. |
| Automated live lookup | Evidence remains Partial: no task-specific verified public resolver or import-side membership validator established. Keep automated resolver non-executable; return evidence_unresolved before live preview when verification is required. |
| Generic standardLookups resource | Official resource existence does not prove applicability to VRM view application10455. Do not turn generic endpoint zero results into an invalid-business-value finding. |
| Configured DFF or condition attribute | Require exact configured context and value-source evidence. No invented lookup endpoint or fallback. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ASE_CHOICES | step | 40 | evaluate_result | pass->ASE_ENFORCE;missing->ASE_RETURN_ISSUES;invalid->ASE_RETURN_ISSUES | ASE_DEPENDENCIES | stop | Selected task; evaluate only the documented applicability conditions |
