# Delegation design boundaries

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Lifecycle evidence | Apply the scoped create and Comments update rules |
| 2 | Reference and access scope | Verify requested people and permission scope |
| 3 | Route | Return validated results to the invoking Run Book; Data Loader owns processing, preview, approval and writes |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| create or update | Blocker |  | Wrong task package, non-individual scope, missing portable key, invalid flags or date order, or supplied audit values | Stop before candidate generation. A local candidate requires a separate governed live handoff. | No |
| physical deletion requested | Blocker |  | No source-backed physical-delete contract | Do not equate EndDate retirement or generic service CRUD flags with CSV deletion support | No |
| EnableAccountsFlag or EnableProjectsFlag requested | Blocker | | Required underlying person privileges or approved access scope are missing | Delegation flags do not grant the underlying account or project privileges | No |
| name-only person selection | Blocker | resolve_delegation_people | Identity evidence is missing or ambiguous, or a supplied address is shared | Resolve identity and ambiguity before any mutation | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_delegation_people | name-only person selection | Reviewed delegate and assignment list names, email evidence where supplied, and no known match conflict | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DEL.DESIGN | step | 50 | design_enforcement | pass->DEL.LOCAL_READY;fail->RETURN_ISSUES | DEL.DEFAULTS | stop | create or update requested |

Local completion means the contract is ready for offline candidate validation. For any future live run, require a fresh exact-task baseline, confirmed identity inputs, immutable loader preview, separate approval and post-import reconciliation.

## Evidence

| Source ID | Source | Boundary |
|---|---|---|
| SRC-DEL-AM | fusionapps/fin/components/payables/exm/setup/shared/model/src/oracle/apps/financials/expenses/setup/shared/expenseSetupDelegationsService/applicationModule/ExpenseSetupDelegationsServiceAMImpl.java (source branch FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64) | CSV export excludes surrogate keys. Import matches effective work email then list name, resolves assignment according to delegation type, removes unresolved rows with warnings, updates primary keys using AltKey and invokes readXML then commit. |
| SRC-DEL-EO | fusionapps/fin/components/payables/exm/setup/shared/model/src/oracle/apps/financials/expenses/setup/shared/model/entity/DelegationEO.xml (source branch FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64) | AltKey: DelegatePersonId, DelegationTypeCode, DelegationAssignmentId, DelegationAssignmentValue, StartDate. Comments length960; code30; flags1; assignment value25; date types. Audit HistoryColumn metadata. DelegatePersonId mandatory validator FND_CMN_REQ_ATTRIB_API_SERV3. |
| SRC-DEL-HELP | https://docs.oracle.com/en/cloud/saas/financials/26d/faiex/set-up-delegations.html | Create/edit delegation workflow and accounting/project access prerequisites; not CSV requiredness. |
| SRC-DEL-BO | fusionapps/fin/fun/db/data/FinFunShared/SetupBusinessObjectSD.xml#33433 (source branch FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64) | Complete registration confirms custom ExpenseSetupDelegationsService, ORA_FSCM_SERVICESAPP, GenericFlag=N, ObsoleteFlag=N, ManualMigrationFlag=N, MigrationModeFlag=Y, ImportPauseFlag=S, XmlFileName=EXM_DELEGATIONS.xml and XmlNodePath=/SetupDelegationsVO/SetupDelegationsVORow. No BusinessObjectAttribute1 children. Does not establish field defaults, create/update/readXML semantics or physical deletion. |
