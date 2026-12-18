# Delegation error handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing or unresolved person reference | Report the import warning and affected row; a completed process does not prove every row was persisted |
| Import processing exception | Surface sanitized process diagnostics; stop before retry |
| Missing identity or audit evidence | Return the specific failed control before handing off any candidate |
| Export permission denied | Verify EXM_MANAGE_DELEGATIONS_PRIV for the actual authenticated identity; do not silently change roles |
| UI navigation proposed for verification | Review the AM initialization side effects first: opening the setup UI can perform maintenance and commit |
| Import or export timeout | Retain accepted process identity when the active core permits; check status through the routed workflow; do not resubmit automatically |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DEL.LOCAL_READY | terminal | 80 | terminal | none | DEL.DESIGN | stop | offline input and design checks passed |
| RETURN_ISSUES | terminal | 90 | terminal | none | none | stop | any preceding task rule fails or remains blocked |

## Evidence

| Source ID | Source | Boundary |
|---|---|---|
| SRC-DEL-AM | fusionapps/fin/components/payables/exm/setup/shared/model/src/oracle/apps/financials/expenses/setup/shared/expenseSetupDelegationsService/applicationModule/ExpenseSetupDelegationsServiceAMImpl.java (source branch FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64) | CSV export excludes surrogate keys. Import matches effective work email then list name, resolves assignment according to delegation type, removes unresolved rows with warnings, updates primary keys using AltKey and invokes readXML then commit. |
| SRC-DEL-UIAM | fusionapps/fin/components/payables/exm/setup/delegations/model/src/oracle/apps/financials/expenses/setup/delegations/uiModel/applicationModule/FinExmSetupDelegationsAMImpl.java (source branch FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64) | UI initialization runs terminated/legacy/duplicate maintenance and may commit. Do not open this UI as a guaranteed nonmutating walkthrough without assessing init side effects. UI lookup is ORA_EXM_DELEGATION_TYPE. |
| SRC-DELEGATIONS-SECURITY | fusionapps/fin/components/payables/src/META-INF/jazn-data.xml#73275 (source branch FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64) | Export authorization prerequisites; not CSV schema or deployed membership proof. |
| SRC-DEL-EOJAVA | fusionapps/fin/components/payables/exm/setup/shared/model/src/oracle/apps/financials/expenses/setup/shared/model/entity/DelegationEOImpl.java (source branch FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64) | Reviewed setters directly assign attributes. Conditional afterCommit permission email depends on controlled config35719527, login-person match, new-row state and IsDelegate=N; do not promise imports are notification-free. |
