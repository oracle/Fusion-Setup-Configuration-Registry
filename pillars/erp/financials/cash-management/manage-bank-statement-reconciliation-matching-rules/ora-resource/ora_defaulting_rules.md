# Matching-rule sourced defaults

Authority: Oracle Fusion FSM metadata and the reviewed service AM/VO/shared EO at FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261201.1800.S; latest reviewed Financials Help is 26D. These are source contracts, not persisted-state qualification for another release. Run Book owns intake/orchestration; core.data-loader owns immutable preview, approval, processing and writes. This resource performs no direct Fusion write.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver | Source IDs |
|---|---|---|---|---|---|
| CE_RECONCILIATION_RULE.ActiveFlag | Y | Create only, input omitted; preserve every explicit valid user value and never re-default an update | No |  | SRC-ADE-01-05 |
| CE_RECONCILIATION_RULE.AmountMatchFlag | Y | Create only, input omitted; preserve every explicit valid user value and never re-default an update | No |  | SRC-ADE-01-05 |
| CE_RECONCILIATION_RULE.ApSourceFlag | N | Create only, input omitted; preserve every explicit valid user value and never re-default an update | No |  | SRC-ADE-01-05 |
| CE_RECONCILIATION_RULE.ArSourceFlag | N | Create only, input omitted; preserve every explicit valid user value and never re-default an update | No |  | SRC-ADE-01-05 |
| CE_RECONCILIATION_RULE.CeSourceFlag | N | Create only, input omitted; preserve every explicit valid user value and never re-default an update | No |  | SRC-ADE-01-05 |
| CE_RECONCILIATION_RULE.DateMatchFlag | N | Create only, input omitted; preserve every explicit valid user value and never re-default an update | No |  | SRC-ADE-01-05 |
| CE_RECONCILIATION_RULE.ExtSourceFlag | N | Create only, input omitted; preserve every explicit valid user value and never re-default an update | No |  | SRC-ADE-01-05 |
| CE_RECONCILIATION_RULE.MatchType | 1:1 | Create only, input omitted; preserve every explicit valid user value and never re-default an update | No |  | SRC-ADE-01-05 |
| CE_RECONCILIATION_RULE.PaySourceFlag | N | Create only, input omitted; preserve every explicit valid user value and never re-default an update | No |  | SRC-ADE-01-05 |
| CE_RECONCILIATION_RULE.ReferenceIdMatchFlag | N | Create only, input omitted; preserve every explicit valid user value and never re-default an update | No |  | SRC-ADE-01-05 |
| CE_RECONCILIATION_RULE.TypeMatchFlag | N | Create only, input omitted; preserve every explicit valid user value and never re-default an update | No |  | SRC-ADE-01-05 |
| CE_RECONCILIATION_RULE.GlSourceFlag | N | Create only, input omitted; preserve every explicit valid user value and never re-default an update | No |  | SRC-ADE-01-05 |

The default source flags are N, so a non-M:0 create still needs a business-selected transaction source. CeSourceFlag=N is technical serialization, not the label External. Do not synthesize audit, transient Boolean, grouping, SQL, name, BU, set, bank or account values. Omitted values and explicit clearing requests are different.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CE.RMR.DEFAULTS | step | 20 | apply_default | pass->CE.RMR.DEPENDENCIES;fail->CE.RMR.RETURN_ISSUES | CE.RMR.INPUT | stop | Selected matching-rule task validation |
