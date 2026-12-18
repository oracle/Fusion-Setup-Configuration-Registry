# Matching-rule lookup contracts

Authority: Oracle Fusion FSM metadata and the reviewed service AM/VO/shared EO at FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261201.1800.S; latest reviewed Financials Help is 26D. These are source contracts, not persisted-state qualification for another release. Run Book owns intake/orchestration; core.data-loader owns immutable preview, approval, processing and writes. This resource performs no direct Fusion write.

These rows describe Oracle source authority and evidence evaluation. They do not declare user-entered values to be an authoritative local master or invent a live lookup endpoint. Fusion import remains authoritative where its validator is proven.

## Lookup Operations

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_recon_matching_type | Matching type supplied or defaulted | Exact MatchType code or unambiguous business label; Oracle CE_RECON_MATCH_TYPE system seed | FSM import via core.data-loader owns EO list validation; no separate supported public GET was located | LookupCode, Meaning | Match exact code or case-insensitive English label from reviewed source; 0:M differs from M:0; the UI-only REVERSAL exclusion is not imported | MatchType canonical code | Unknown/ambiguous value: ask for the exact intended type; do not pick a similar code |
| resolve_recon_statement_grouping | StmtGroupby supplied for a grouped statement side | Ordered selected attributes and verified selected-environment grouping evidence; CE_RECON_STMTLN_GROUPBY source seed | Evidence review against source lookup/UI and fresh exact-task evidence; no invented REST path or direct write | LookupCode, Meaning | Normalize each selected atom then join with commas in requested order. Reject unknown/duplicate atoms. Import token-membership validation remains unproven; nonempty EO validation is proven | StmtGroupby canonical comma-list | Partial contract: block the affected field until exact evidence and the task semantic checks resolve it |
| resolve_recon_transaction_grouping | TrxGroupby supplied for a grouped transaction side | Ordered selected attributes and verified selected-environment grouping evidence; CE_RECON_TRX_GROUPBY source seed | Evidence review against source lookup/UI and fresh exact-task evidence; ORA_GL codes require profile evidence | LookupCode, Meaning | Normalize each atom without treating the whole comma-list as one enum. Preserve order. Require CE_GL_RECON_ENABLED=Y for ORA_GL codes | TrxGroupby canonical comma-list | Partial contract: ask for missing exact evidence; no candidate while material input is unresolved |

## Matching Type Codes

| Code | Business Label | Source IDs |
|---|---|---|
| 0:M | Zero Amount | SRC-ADE-03-01, SRC-ADE-02-08 |
| 1:1 | One to One | SRC-ADE-03-01, SRC-ADE-02-08 |
| 1:M | One to Many | SRC-ADE-03-01, SRC-ADE-02-08 |
| M:0 | Statement net zero amount | SRC-ADE-03-01, SRC-ADE-02-08 |
| M:1 | Many to One | SRC-ADE-03-01, SRC-ADE-02-08 |
| M:M | Many to Many | SRC-ADE-03-01, SRC-ADE-02-08 |
| REVERSAL | Reversal | SRC-ADE-03-01, SRC-ADE-02-08 |

## StmtGroupby Source Atoms

| Code | Business Label | Authority Boundary |
|---|---|---|
| BANK_TRANSACTION_CODE | Bank Transaction Code | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| BOOKING_DATE | Transaction date | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| COUNTERPARTY_AGENT_IDENTIFIER | Counterparty Agent Identifier | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| COUNTERPARTY_AGENT_NAME | Counterparty Agent Name | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| COUNTERPARTY_IBAN | Counterparty IBAN | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| COUNTERPARTY_IDENTIFIER | Counterparty Identifier | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| COUNTERPARTY_NAME | Counterparty Name | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| CREDITOR_REFERENCE | Creditor Reference | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| CURRENCY_CODE | Transaction currency | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| MANDATE_IDENTIFICATION_NUMBER | Mandate Identification | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| MESSAGE_IDENTIFIER | Message Identifier | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| ORIG_BANK_ACCOUNT_ID | Counterparty bank account | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| PAYMENT_INFO_IDENTIFIER | Payment Information Identifier | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| RECON_REFERENCE | Reconciliation reference | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| STRUCTURED_PAYMENT_REFERENCE | Structured Payment Reference | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| TRX_CODE_ID | Transaction Code Identifier | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| TRX_TYPE | Transaction type | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| VALUE_DATE | Value date | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| VALUE_DATE_STRING | Value date in string format | System seed at reviewed ADE label; selected-release/environment qualification remains required |

## TrxGroupby Source Atoms

| Code | Business Label | Authority Boundary |
|---|---|---|
| AUTHORIZATION_REFERENCE_NUMBER | Authorization Reference Number | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| BANK_DEPOSIT_NUMBER | Bank deposit number | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| BATCH_NAME | Remittance batch number | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| BUSINESS_UNIT_ID | Business unit | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| COUNTERPARTY_BANK_ACCOUNT_NUM | Counterparty Bank Account Number | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| COUNTERPARTY_IBAN | Counterparty IBAN | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| CPARTY_BANK_ACCOUNT_ID | Counterparty bank account | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| CPARTY_NAME | Counterparty name | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| END_TO_END_IDENTIFIER | Payment Reference Number | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| JOURNAL_LINE_DESCRIPTION | Journal Line Description | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| LOCKBOX_NUMBER | Lockbox Number | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| LOGICAL_GROUP_REFERENCE | Logical Group Number | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| ORA_GL_BATCH | Journal Batch Name | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| ORA_GL_JOURNAL | Journal Name | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| PAYMENT_FILE_REFERENCE | Payment file identifier | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| PAYMENT_INSTRUCTION_ID | Payment instruction identifier | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| PAYMENT_PROCESS_REQUEST_NAME | Payment Process Request Name | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| PAYMENT_SERVER_ORDER_NUMBER | Payment Server Order Number | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| PAY_RECEIPT_METHOD | Payment method | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| RECEIPT_BATCH_NAME | Receipt batch number | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| RECEIPT_CLASS_NAME | Receipt class | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| RECON_MATCH_DATE | Reconciliation match date | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| RECON_MATCH_REFERENCE | Reconciliation reference | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| RECON_MATCH_TYPE | Transaction type | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| STRUCTURED_PAYMENT_REFERENCE | Structured Payment Reference | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| TRANSACTION_SOURCE | Transaction source | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| TRX_CURRENCY_CODE | Transaction currency | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| TRX_DATE | Transaction date | System seed at reviewed ADE label; selected-release/environment qualification remains required |
| UNIQUE_REMITTANCE_IDENTIFIER | Unique Remittance Identifier | System seed at reviewed ADE label; selected-release/environment qualification remains required |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Unavailable public preflight | Do not invent an endpoint. A source-proven FSM validator may run only through the normal immutable-candidate approval route; an availability failure is not a zero match |
| Grouping authority gap | Retain the field blocker and obtain exact source/environment evidence; unchanged baseline values remain preserved |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CE.RMR.LOOKUPS | step | 40 | evaluate_result | pass->CE.RMR.DESIGN;fail->CE.RMR.RETURN_ISSUES | CE.RMR.DEPENDENCIES | stop | Selected matching-rule task validation |
