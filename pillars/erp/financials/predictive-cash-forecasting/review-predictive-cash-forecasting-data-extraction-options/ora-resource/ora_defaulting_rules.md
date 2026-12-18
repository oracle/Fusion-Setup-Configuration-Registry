# Ora Defaulting Rules

Source-reviewed task contract. Unresolved contracts block execution; package presence does not prove business-operation support.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| ExtractionDuration | No implicit migration default; preserve the fresh current value when unrequested | Existing singleton update with no duration change | No |  |
| BalanceCode | No implicit default; preserve the fresh current value when unrequested | Existing singleton update with no balance change | No |  |
| UserPeriodSetName | Preserve the exact fresh current calendar when unrequested | Existing singleton update with no calendar change | No |  |
| WeeklyExtractFlag | Preserve when calendar is unchanged; derive Y for an explicitly selected nonblank calendar. Source UI derives N on clearing, but clearing is evidence-blocked here. | Explicit calendar change, only after its prerequisites pass | No; reject raw user toggle |  |
| PcfSetupFlag | Y | Task identity; immutable portable alternate key, not a user choice | No |  |
| CpOptionId and audit/history fields | No authored default. Preserve the matched current-export CpOptionId and the four mandatory audit fields LastUpdateDate, LastUpdatedBy, CreationDate and CreatedBy exactly. Only optional LastUpdateLogin remains blank under this package policy. Conditional framework allocation is not a PCF import default. | Existing singleton replacement | No; physical ID is never a business input |  |

## Default Conflicts

| Situation | Boundary | Evidence |
|---|---|---|
| Initial duration | Help and UI mention last 3 months; no import initializer proved. Require initial business intent if creation is later qualified. | SRC-CS-UIMODEL; SRC-CS-AMIMPL |
| Initial closing balance | Help default closing available conflicts with UI source CLBD. Require explicit initial business intent; never silently select one. | SRC-CS-UIMODEL; current exact-task Help |
| Weekly extraction flag | UI change listener is not called by the migration import. A changed calendar requires explicit source-backed derived serialization rather than assuming the listener runs. | SRC-CS-BEAN; SRC-CS-AMIMPL |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PCF.DEFAULTS | step | 40 | apply_default | pass->PCF.DESIGN;fail->PCF.RETURN_ISSUES | PCF.DEPENDENCIES | stop | All task requests |

## Evidence

| Source ID | Title | Exact source | Revision context | Authority |
|---|---|---|---|---|
| SRC-CS-UIMODEL | OptionsAMImpl.java | Implementation source: fusionapps/fin/components/payables/ce/cashPosition/setup/options/model/src/oracle/apps/financials/cashManagement/cashPosition/setup/options/model/uiModel/applicationModule/OptionsAMImpl.java; exact reviewed location retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64; index observed 2026-12-02 13:50:44 UTC; not a deployed-release equivalence claim | PCF onLoad creates an in-memory row only when needed, setting CpOptionId=2, duration ORA_LAST_3_MONTH, BalanceCode=CLBD, WeeklyExtractFlag=N, PcfSetupFlag=Y and null calendar. These are UI-path initializations, not migration-service defaults. Calendar validation requires the calendar start not to be after today minus duration. Default balance CLBD conflicts with current Help default CLAV; do not silently choose either for new intent. |
| SRC-CS-BEAN | ManageCashOptions.java | Implementation source: fusionapps/fin/components/payables/ce/cashPosition/setup/options/ui/src/oracle/apps/financials/cashManagement/cashPosition/setup/options/ui/bean/ManageCashOptions.java; exact reviewed location retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64; index observed 2026-12-02 13:50:44 UTC; not a deployed-release equivalence claim | UI sets WeeklyExtractFlag=N for a cleared calendar, Y for a nonempty selected calendar. Save invokes model validation and surfaces CE_PCF_INVALID_WEEKLY_CAL_DATE when invalid. The UI-only listener is not called by migration import. |
| SRC-CS-AMIMPL | PcfExtractionOptionsServiceAMImpl.java | Implementation source: fusionapps/fin/components/payables/ce/cashPosition/setup/options/service/src/oracle/apps/financials/cashManagement/cashPosition/setup/options/OptionsService/applicationModule/PcfExtractionOptionsServiceAMImpl.java; exact reviewed location retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64; index observed 2026-12-02 13:50:44 UTC; not a deployed-release equivalence claim | Exports only PcfSetupFlag=Y. Import removes the existing PCF row before reading replacement XML, resolves UserPeriodSetName through CalendarVO, calls updatePrimaryKeysInXML(AltKey,false), reads XML with partialFailureAllowed=true, and commits at root AM. Zero/multiple calendar matches log severe without an explicit throw in this hook. Physical-key serialization follows the separately reviewed entity/helper contract. This source inspection alone does not establish deployed behavior or preservation of nonexported storage. |
| SRC-CS-EO | PcfExtractionOptionsEO.xml | Implementation source: fusionapps/fin/components/payables/ce/cashPosition/setup/options/service/src/oracle/apps/financials/cashManagement/cashPosition/setup/options/OptionsService/entity/PcfExtractionOptionsEO.xml; exact reviewed location retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64; index observed 2026-12-02 13:50:44 UTC; not a deployed-release equivalence claim | Persisted table CE_CP_OPTIONS. Alternate key is PcfSetupFlag alone. String precision: ExtractionDuration 30, BalanceCode 30, WeeklyExtractFlag 1, PcfSetupFlag 1. Who/date fields are history columns. CpOptionId is a required physical key, with no generation default shown in this entity definition. |

Framework key contract: SRC-FSCORE-PK-CONDITIONAL-20261203, MigratorHelper.java lines 812-941 and 1056-1069, FSCORE_MAIN_GENERIC, index 2026-12-02. Allocation requires recognized migration-entity metadata; otherwise a missing alternate-key row leaves the incoming key unchanged. Earlier unconditional-allocation interpretation of SRC-FSM-PK-FAQ is withdrawn. Source branch and deployed release equivalence are unproven.
