# Matching-rule design enforcement

Authority: Oracle Fusion FSM metadata and the reviewed service AM/VO/shared EO at FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261201.1800.S; latest reviewed Financials Help is 26D. These are source contracts, not persisted-state qualification for another release. Run Book owns intake/orchestration; core.data-loader owns immutable preview, approval, processing and writes. This resource performs no direct Fusion write.

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: CE_RECONCILIATION_RULE::ActiveFlag, CE_RECONCILIATION_RULE::AmountMatchFlag, CE_RECONCILIATION_RULE::ApSourceFlag, CE_RECONCILIATION_RULE::ArSourceFlag, CE_RECONCILIATION_RULE::CeSourceFlag, CE_RECONCILIATION_RULE::DateMatchFlag, CE_RECONCILIATION_RULE::Description, CE_RECONCILIATION_RULE::ExtSourceFlag, CE_RECONCILIATION_RULE::GlSourceFlag, CE_RECONCILIATION_RULE::MatchType, CE_RECONCILIATION_RULE::MatchingRuleName, CE_RECONCILIATION_RULE::PaySourceFlag, CE_RECONCILIATION_RULE::ReferenceIdMatchFlag, CE_RECONCILIATION_RULE::StmtGroupby, CE_RECONCILIATION_RULE::TrxGroupby, CE_RECONCILIATION_RULE::TypeMatchFlag -->
<!-- fscr-update-fields: CE_RECONCILIATION_RULE::ActiveFlag, CE_RECONCILIATION_RULE::AmountMatchFlag, CE_RECONCILIATION_RULE::ApSourceFlag, CE_RECONCILIATION_RULE::ArSourceFlag, CE_RECONCILIATION_RULE::DateMatchFlag, CE_RECONCILIATION_RULE::Description, CE_RECONCILIATION_RULE::ExtSourceFlag, CE_RECONCILIATION_RULE::GlSourceFlag, CE_RECONCILIATION_RULE::MatchType, CE_RECONCILIATION_RULE::PaySourceFlag, CE_RECONCILIATION_RULE::ReferenceIdMatchFlag, CE_RECONCILIATION_RULE::StmtGroupby, CE_RECONCILIATION_RULE::TrxGroupby, CE_RECONCILIATION_RULE::TypeMatchFlag -->

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Normalize the complete business request | Resolve all material questions and validate every row atomically |
| 2 | Apply product conditions | Check source, grouped sides, matching-criterion eligibility, profile and preservation |
| 3 | Return validation outcome | Passing these checks does not authorize an import; Run Book/Data Loader own the later immutable preview and approval |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? | Source IDs |
|---|---|---|---|---|---|---|
| MatchType is not M:0 | Error |  | No selected source flag is Y after sourced defaults | Ask which business transaction source is intended | Only after business input | SRC-ADE-01-05 |
| MatchType=M:0 | Error |  | Design requests Ap/Ar/Pay/Gl/Ext source flag Y, although EO DML clears these five flags | Show required N values in the complete normalized design. Include them as explicit derived changes before approval; do not silently lose unrequested source values | Source-backed normalization shown in design | SRC-ADE-02-07 |
| Grouped matching | Error |  | M:1/M:M lacks statement grouping, or 1:M/M:M lacks transaction grouping | Ask only for the missing grouping side; do not infer grouping from a business sample | Only from resolved intent/evidence | SRC-ADE-01-05 |
| Date, type or reference criterion enabled for grouped matching | Error |  | Corresponding attribute is absent on a grouped side | Ask whether to add the missing group attribute or remove the criterion; no silent change | Only after business choice | SRC-ADE-05-01, SRC-DOC-HELP-26D |
| DateMatchFlag=Y with MatchType 1:M or M:M | Error |  | TRX_DATE is absent from grouping or lacks current selected-environment evidence; the reviewed seed's RECON_MATCH_DATE is a distinct token | UI code checks TRX_DATE and exact-task export observations corroborate persisted use. Require its exact environment evidence; never substitute RECON_MATCH_DATE. Preserve unrequested legacy values | No inferred substitution | SRC-ADE-05-01, SRC-ADE-03-01, SRC-FSM-PACKAGE |
| Update | Error |  | Missing/ambiguous/stale target, no actual change, key/audit change, or unrequested baseline drift | Obtain a fresh exact-task export and an exact correction; preserve unrelated rows and all unrequested values | Never silently | SRC-ADE-01-05, SRC-ADE-02-02 |
| Lifecycle | Error |  | End-date, physical delete or rename is requested through an unqualified CSV operation | Explain the exact boundary; ActiveFlag update is available. Status is not deletion and cannot be called cleanup of a create | No inferred operation | SRC-ADE-02-05, SRC-ADE-02-03 |

## Conditional Evidence Boundaries

| Gap ID | Applicable Fields | Runtime Result |
|---|---|---|
| RESOLVER-STMT-GROUPING | StmtGroupby | Conditionally blocked until selected-environment grouping evidence resolves the Partial lookup contract; preserve an unrequested baseline value |
| RESOLVER-TRX-GROUPING | TrxGroupby | Conditionally blocked until selected-environment grouping/profile evidence resolves the Partial lookup contract; preserve an unrequested baseline value |
| MAPPING-ADVANCED-CRITERIA | JoinCondition | Conditionally blocked for missing authoritative UI-generated predicate and resolved typed intent; complete inferred grammar is TBD. Retain governed unresolved-update application validation, never an audit/key/known-invalid bypass |

A change in matching type does not imply the UI row setter's grouping resets on the service import path. Preserve unrequested grouping/criteria; show any source-proven required transformation in the normalized design. Maximum supported volume and string-size units remain unqualified, not invented limits. A successful import must be followed by a fresh exact-task export and full value/preservation reconciliation.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CE.RMR.DESIGN | step | 50 | design_enforcement | pass->CE.RMR.RESULT;fail->CE.RMR.RETURN_ISSUES | CE.RMR.LOOKUPS | stop | Selected matching-rule task validation |
