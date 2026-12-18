# Transaction grouping reference lookups

The offline runtime makes no network requests. A fresh complete exact-task export is authoritative for existing portable identities only; it does not prove a new reference is valid. Reviewed source definitions describe UI mechanisms, not public APIs or proven import lookup enforcement.

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| find_grouping_by_interface_column | A child references a parent or an existing grouping is updated | Validated fresh complete exact-task baseline and same-candidate grouping creates; SRC-CS-IMPORT / SRC-CS-BO | Exact InterfaceColumn, unique across baseline and candidate | Exact portable parent InterfaceColumn; no surrogate ID | No parent: ask for an existing grouping or explicit same-candidate parent create. More than one: stop; never select the first. |

## Reference mechanisms

| Field | Status | Source-reviewed mechanism | Match context | Output | Unresolved boundary |
|---|---|---|---|---|---|
| ORA_CE_CP_DIMENSION_SOURCE.SourceSystemType | Partial | CeLookupPVO1 / ORA_CE_CP_SYSTEM_TYPE | LookupCode | canonical application code | TBD: exact supported automatic read-only API and import enforcement. Require candidate-specific authoritative environment evidence; no invented path or SQL execution. |
| ORA_CE_CP_DIMENSION_SOURCE.Source | Partial | CeLookupPVO2 / ORA_CE_CP_DIMENSION_SOURCES | LookupCode | canonical source code | TBD: exact supported automatic read-only API and import enforcement. Require candidate-specific authoritative environment evidence; no invented path or SQL execution. |
| ORA_CE_CP_DIMENSION_SOURCE.SourceTable | Partial | CeLookupPVO: lookup type equals selected Source | Source + LookupCode | canonical table code | TBD: exact supported automatic read-only API and import enforcement. Require candidate-specific authoritative environment evidence; no invented path or SQL execution. |
| ORA_CE_CP_DIMENSION_SOURCE.SourceColumn | Partial | SelectTableColumnPVO joins FND_TABLES and FND_COLUMNS; column_type V/CHAR; table_name from SourceTable after ORA_ | SourceTable + CName | exact column code | TBD: exact supported automatic read-only API and import enforcement. Require candidate-specific authoritative environment evidence; no invented path or SQL execution. |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Known enabled application choices | ORA_FUSION_APPLICATIONS / Oracle Fusion Applications; ORA_OTHER_APPLICATIONS / Other. ORA_EBS is disabled in reviewed seeds. EDM FUSION/EBS/THIRD_PARTY comments are not CSV codes. |
| Known source choices | Use the seven enabled source codes and labels in the descriptor, including Payroll Payment. Seeds and UI establish choice mechanisms; environment verification remains required. |
| Source and table dependence | Use only the selected source-specific table choices recorded below; ORA_CE_BANK_BRANCHES_V is disabled. |
| New or changed reference | No baseline occurrence proves arbitrary new values. Keep conditional resolver blockers until the routed reference workflow supplies authoritative evidence. |
| Other application | TBD Source/null/NOVALUE import representation and nullable child identity. Preserve this scoped blocker; a UI display fallback is not a CSV contract. |

## Source table choices

| Source | Enabled source tables |
|---|---|
| ORA_CE_CP_AP_INVOICE_SRC_TBLS | ORA_AP_INVOICES_ALL, ORA_AP_PAYMENT_SCHEDULES_ALL |
| ORA_CE_CP_AP_PAYMENT_SRC_TBLS | ORA_AP_CHECKS_ALL, ORA_CE_BANK_ACCOUNTS |
| ORA_CE_CP_AR_INVOICE_SRC_TBLS | ORA_AR_PAYMENT_SCHEDULES_ALL, ORA_RA_CUSTOMER_TRX_ALL |
| ORA_CE_CP_AR_RECEIPT_SRC_TBLS | ORA_AR_CASH_RECEIPTS_ALL, ORA_CE_BANK_ACCOUNTS |
| ORA_CE_CP_BANK_STMT_SRC_TBLS | ORA_CE_BANK_ACCOUNTS, ORA_CE_STATEMENT_LINES |
| ORA_CE_CP_EXTN_TRX_SRC_TBLS | ORA_CE_BANK_ACCOUNTS, ORA_CE_EXTERNAL_TRANSACTIONS |
| ORA_CE_CP_HR_PAYROLL_SRC_TBLS | ORA_CE_BANK_ACCOUNTS, ORA_PAY_PAYROLL_ACTIONS, ORA_PAY_PRE_PAYMENTS |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TG.REFERENCES | step | 30 | evaluate_result | pass->TG.DEPENDENCIES;fail->TG.ISSUES | TG.INPUT | stop | create or update |

## Evidence

- SRC-CS-IMPORT: CubeExtensibilitySetupServiceAMImpl.java; reviewed implementation source, exact revision and link retained in developer evidence. This is not a runtime API.
- SRC-CS-BO: SetupBusinessObjectSD.xml; reviewed implementation source, exact revision and link retained in developer evidence. This is not a runtime API.
- SRC-CS-UICVO: CashPositionDimensionSourceVO.xml; reviewed implementation source, exact revision and link retained in developer evidence. This is not a runtime API.
- SRC-CS-LOOKUPS: CeLookupTypeSD.xml; reviewed implementation source, exact revision and link retained in developer evidence. This is not a runtime API.
- SRC-CS-COLUMNS: SelectTableColumnPVO.xml; reviewed implementation source, exact revision and link retained in developer evidence. This is not a runtime API.
- SRC-CS-ROW: CashPositionDimensionSourceVORowImpl.java; reviewed implementation source, exact revision and link retained in developer evidence. This is not a runtime API.
