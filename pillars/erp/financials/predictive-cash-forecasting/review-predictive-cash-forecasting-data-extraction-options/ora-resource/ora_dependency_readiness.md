# Ora Dependency Readiness

Source-reviewed task contract. Unresolved contracts block execution; package presence does not prove business-operation support.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Exact current singleton | Establish fresh exact-task identity and full replacement baseline |
| 2 | Calendar and choice references | Validate seeded domains offline; resolve calendar prerequisites only for changes that depend on them; do not create prerequisites here |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| PCF.CALENDAR_NAME | Exact selected calendar identity | Conditional | UserPeriodSetName explicitly changes to nonblank | Lookup | Exact selected portable calendar name | find_pcf_calendar_by_exact_name | Do not infer environment identity from a label | Resolve a missing or ambiguous calendar through its owning setup workflow | UserPeriodSetName |
| PCF.CALENDAR_COVERAGE | Weekly calendar start-date coverage | Conditional | ExtractionDuration or UserPeriodSetName explicitly changes and resulting calendar is nonblank | Verify | Verified same-environment Oracle UI evidence supplied by the active workflow | verify_pcf_calendar_coverage | The PCF UI frequency criterion and start-date check are source-backed; the migration name finder alone does not apply them | Collect an exact unambiguous evidence receipt before this dependent change; preserve baseline for a balance-only update | Verified prerequisite evidence only |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Required evidence is exact and current | Declared read-only lookup only |
| Blocked | Missing authority, no match, ambiguity or incomplete prerequisite evidence | No candidate or prerequisite creation |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PCF.DEPENDENCIES | step | 30 | resolve_dependency | pass->PCF.DEFAULTS;fail->PCF.RETURN_ISSUES | PCF.LOOKUPS | stop | All task requests |

## Evidence

| Source ID | Title | Exact source | Revision context | Authority |
|---|---|---|---|---|
| SRC-CS-CALENDAR | CalendarVO.xml | Implementation source: fusionapps/fin/components/payables/ce/cashPosition/setup/options/model/src/oracle/apps/financials/cashManagement/cashPosition/setup/options/model/uiModel/view/CalendarVO.xml; exact reviewed location retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64; index observed 2026-12-02 13:50:44 UTC; not a deployed-release equivalence claim | Import finder binds the exact case-sensitive UserPeriodSetName and returns CalendarId. Weekly frequency filtering is a separate UI criterion, not present in the import finder. Customer-configured calendar existence, frequency and applicable dates require environment verification. |
| SRC-CS-AMIMPL | PcfExtractionOptionsServiceAMImpl.java | Implementation source: fusionapps/fin/components/payables/ce/cashPosition/setup/options/service/src/oracle/apps/financials/cashManagement/cashPosition/setup/options/OptionsService/applicationModule/PcfExtractionOptionsServiceAMImpl.java; exact reviewed location retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64; index observed 2026-12-02 13:50:44 UTC; not a deployed-release equivalence claim | Exports only PcfSetupFlag=Y. Import removes the existing PCF row before reading replacement XML, resolves UserPeriodSetName through CalendarVO, calls updatePrimaryKeysInXML(AltKey,false), reads XML with partialFailureAllowed=true, and commits at root AM. Zero/multiple calendar matches log severe without an explicit throw in this hook. Physical-key serialization follows the separately reviewed entity/helper contract. This source inspection alone does not establish deployed behavior or preservation of nonexported storage. |
| SRC-CS-UIMODEL | OptionsAMImpl.java | Implementation source: fusionapps/fin/components/payables/ce/cashPosition/setup/options/model/src/oracle/apps/financials/cashManagement/cashPosition/setup/options/model/uiModel/applicationModule/OptionsAMImpl.java; exact reviewed location retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64; index observed 2026-12-02 13:50:44 UTC; not a deployed-release equivalence claim | PCF onLoad creates an in-memory row only when needed, setting CpOptionId=2, duration ORA_LAST_3_MONTH, BalanceCode=CLBD, WeeklyExtractFlag=N, PcfSetupFlag=Y and null calendar. These are UI-path initializations, not migration-service defaults. Calendar validation requires the calendar start not to be after today minus duration. Default balance CLBD conflicts with current Help default CLAV; do not silently choose either for new intent. |
| SRC-CS-LOOKUP | FndLookupsPVO.xml | Implementation source: fusionapps/fin/components/payables/ce/cashPosition/setup/options/model/src/oracle/apps/financials/cashManagement/cashPosition/setup/options/model/uiModel/view/FndLookupsPVO.xml; exact reviewed location retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64; index observed 2026-12-02 13:50:44 UTC; not a deployed-release equivalence claim | Duration lookup reads ce_lookups joined to FND_LOOKUP_VALUES_B by type/code. EnabledFlag=Y criterion and type binding are explicit. No corresponding duration validation is explicitly called by the migration hook. |
| SRC-CS-BALANCE | BalanceCodePVO.xml | Implementation source: fusionapps/fin/components/payables/ce/cashPosition/setup/options/model/src/oracle/apps/financials/cashManagement/cashPosition/setup/options/model/uiModel/view/BalanceCodePVO.xml; exact reviewed location retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64; index observed 2026-12-02 13:50:44 UTC; not a deployed-release equivalence claim | Underlying lookup type CE_INTERNAL_BALANCE_CODES. PCFBalanceCodeVC restricts code to CLBD or CLAV. UI and Help corroborate closing booked / closing available labels. This selection evidence does not prove a migration-path lookup validator. |

Read-only assisted calendar evidence mechanics: SRC-CAL-PREREQ-UI, reviewed 2026-12-03. Exact environment observations remain developer/project evidence; no observed business values are defaults or portable fixtures.

## Known-Backup Restoration Dependencies

For the separately qualified restoration branch, verify a fresh exact-task template and current export against the authenticated immutable backup. A joined empty export alone is insufficient. The absent-row restoration branch requires trusted same-environment evidence of no PCF discriminator row and no owner of the backup-derived physical key. A separately reviewed existing-same-key restoration test instead requires exactly one physical PCF row and exactly one owner of the backup-derived key, proven to be that same Y row, with its complete relevant current state explicitly bound in the confirmed design. Do not switch branches silently or infer either condition from the joined export. Require the original calendar to exist uniquely, retain its exact case-sensitive name, have weekly frequency and cover the original duration. Use an authorized evidence source selected by the invoking recovery workflow; direct SQL is not a normal implementor prerequisite or a runtime resolver. Missing authority, collision, ambiguity or changed evidence blocks this branch. Do not create prerequisites or inspect unrelated setup as part of this task.

## Task selection and upstream planning

The exact task identity and installed skill supply the task-level export and
Run Book/Data Loader task-context metadata; those resolution paths do not require
the hierarchy browser's Financials-to-PCF association. Keep current-data and
template export scoped to this task code. This is an execution-routing boundary,
not permission to invoke a service outside the active project workflow.

A new project's scope/sequence and catalog-validated regeneration remain separate
gates. If a catalog-driven planner cannot resolve this area/task, stop and report
that external dependency. Do not infer ordering from a display position or create
a replacement catalog. Existing project context must still satisfy its resolver,
Run Book, environment, fresh-baseline and candidate-approval requirements. Local
identity resolution and offline tests do not establish a new live qualification.
