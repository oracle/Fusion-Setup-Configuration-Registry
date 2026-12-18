# Ora Design Enforcement

Source-reviewed task contract. Unresolved contracts block execution; package presence does not prove business-operation support.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Operation boundary | Establish exact existing target; unresolved create does not become supported from individual field roles |
| 2 | Preservation | Overlay only explicit requested business changes on fresh complete baseline |
| 3 | Candidate gate | No candidate while material ambiguity or prerequisite contracts remain unresolved |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Initial configuration | Blocker |  | Reliable absence detection and migration-key generation remain unqualified | Require authoritative absence evidence and a separately qualified initial-create contract; never synthesize a UI ID | No automatic fix |
| Existing singleton update | Blocker |  | Target is absent, ambiguous, stale, or not exact PcfSetupFlag=Y | Use complete fresh-baseline replacement; preserve all unrequested business values and unrelated data; verify persistence after import | Explicit design revision only |
| Calendar clearing | Blocker |  | Export inner join may hide a row without a calendar; clearing persistence/reconciliation is unqualified | Require supported clearing and independent persisted-state verification before a clearing candidate | No automatic fix |
| Bulk or mixed request | Blocker |  | Independent identity, volume or operation semantics are not established; conflicting singleton requests cannot be split silently | Clarify one coherent singleton design; do not label bulk create/update or maximum volume supported without evidence | Clarification only |
| Lifecycle/status/end-date/deletion | Blocker |  | No end-date or status field exists in this task package/UI; physical deletion is unqualified | Reject invented lifecycle fields; deletion is separate from restoration | No automatic fix |
| Business design confirmation | Blocker |  | Unresolved business intent or prerequisites | Present complete normalized design and request explicit business confirmation through the invoking workflow | User supplies missing intent |
| Post-import outcome | Blocker |  | Only upload/process success is known; requested or preserved values unverified | Require terminal zero-failure result, fresh exact-task export, requested-value and preservation reconciliation, and human task disposition | No automatic retry |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PCF.DESIGN | step | 50 | design_enforcement | pass->PCF.RESULT;fail->PCF.RETURN_ISSUES | PCF.DEFAULTS | stop | All task requests |

## Evidence

| Source ID | Title | Exact source | Revision context | Authority |
|---|---|---|---|---|
| SRC-CS-AMIMPL | PcfExtractionOptionsServiceAMImpl.java | Implementation source: fusionapps/fin/components/payables/ce/cashPosition/setup/options/service/src/oracle/apps/financials/cashManagement/cashPosition/setup/options/OptionsService/applicationModule/PcfExtractionOptionsServiceAMImpl.java; exact reviewed location retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64; index observed 2026-12-02 13:50:44 UTC; not a deployed-release equivalence claim | Exports only PcfSetupFlag=Y. Import removes the existing PCF row before reading replacement XML, resolves UserPeriodSetName through CalendarVO, calls updatePrimaryKeysInXML(AltKey,false), reads XML with partialFailureAllowed=true, and commits at root AM. Zero/multiple calendar matches log severe without an explicit throw in this hook. Physical-key serialization follows the separately reviewed entity/helper contract. This source inspection alone does not establish deployed behavior or preservation of nonexported storage. |
| SRC-CS-VO | PcfExtractionOptionsVO.xml | Implementation source: fusionapps/fin/components/payables/ce/cashPosition/setup/options/service/src/oracle/apps/financials/cashManagement/cashPosition/setup/options/OptionsService/view/PcfExtractionOptionsVO.xml; exact reviewed location retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64; index observed 2026-12-02 13:50:44 UTC; not a deployed-release equivalence claim | CE_CP_OPTIONS joins GL_CALENDARS through WeeklyCalendarId using an inner join. Calendar entity usage is read-only and not a delete participant. Export filter PcfSetupFlag=Y; AltKey delegates to the EO. A PCF row without a calendar can be invisible in this export, so export absence alone does not prove absence. |
| SRC-CS-EO | PcfExtractionOptionsEO.xml | Implementation source: fusionapps/fin/components/payables/ce/cashPosition/setup/options/service/src/oracle/apps/financials/cashManagement/cashPosition/setup/options/OptionsService/entity/PcfExtractionOptionsEO.xml; exact reviewed location retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64; index observed 2026-12-02 13:50:44 UTC; not a deployed-release equivalence claim | Persisted table CE_CP_OPTIONS. Alternate key is PcfSetupFlag alone. String precision: ExtractionDuration 30, BalanceCode 30, WeeklyExtractFlag 1, PcfSetupFlag 1. Who/date fields are history columns. CpOptionId is a required physical key, with no generation default shown in this entity definition. |
| SRC-CS-UI | CpDataExtractPredictionSetup.jsff | Implementation source: fusionapps/fin/components/payables/ce/cashPosition/setup/options/ui/public_html/oracle/apps/financials/cashManagement/cashPosition/setup/options/ui/page/CpDataExtractPredictionSetup.jsff; exact reviewed location retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64; index observed 2026-12-02 13:50:44 UTC; not a deployed-release equivalence claim | Exact task UI exposes duration, closing balance and weekly calendar; controls and Save are disabled when pcfReady is false. Read-only walkthrough in CPTEEHGQY showed the task and all three controls. No Save action was performed. |
| SRC-CS-BEAN | ManageCashOptions.java | Implementation source: fusionapps/fin/components/payables/ce/cashPosition/setup/options/ui/src/oracle/apps/financials/cashManagement/cashPosition/setup/options/ui/bean/ManageCashOptions.java; exact reviewed location retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64; index observed 2026-12-02 13:50:44 UTC; not a deployed-release equivalence claim | UI sets WeeklyExtractFlag=N for a cleared calendar, Y for a nonempty selected calendar. Save invokes model validation and surfaces CE_PCF_INVALID_WEEKLY_CAL_DATE when invalid. The UI-only listener is not called by migration import. |

## Conditional Adapter Boundaries

| Gap ID | Applicable Fields | Runtime Result |
|---|---|---|
| RESOLVER-PCF-CALENDAR-COVERAGE | ExtractionDuration, UserPeriodSetName | Conditional block: the generic adapter must not accept either changed field without the verified calendar prerequisite evidence defined in ora_reference_lookups.md. This is a task-runtime integration gate, not a product prohibition or a requirement on unrelated BalanceCode updates. |

Framework key contract: SRC-FSCORE-PK-CONDITIONAL-20261203, MigratorHelper.java lines 812-941 and 1056-1069, FSCORE_MAIN_GENERIC, index 2026-12-02. Allocation requires recognized migration-entity metadata; otherwise a missing alternate-key row leaves the incoming key unchanged. Earlier unconditional-allocation interpretation of SRC-FSM-PK-FAQ is withdrawn. Source branch and deployed release equivalence are unproven.

## Service-Owned and Derived Boundaries

| Situation | Required behavior | Evidence |
|---|---|---|
| Physical-key export column present | Preserve the exact nonblank physical key from the matched current-export target in the replacement candidate. Never blank it, generate an ID, accept a user-authored ID or substitute a UI constant. Require exact source-key equality during candidate validation and persisted-state reconciliation. | SRC-FSCORE-PK-CONDITIONAL-20261203; SRC-CS-AMIMPL; SRC-CS-EO |
| Nonblank UserPeriodSetName update with current WeeklyExtractFlag not Y | Stop this helper path before candidate. A qualified derived N-to-Y serialization path is not implemented; this is an explicit helper limitation and does not prohibit the business operation in the product. | SRC-CS-BEAN; SRC-CS-AMIMPL |

<!-- fscr-supported-operations: update -->
<!-- fscr-evidence-unresolved-operations: create -->
<!-- fscr-update-fields: ORA_CE_PCF_DATA_EXTRACTION_CONFIGURATION::BalanceCode, ORA_CE_PCF_DATA_EXTRACTION_CONFIGURATION::ExtractionDuration, ORA_CE_PCF_DATA_EXTRACTION_CONFIGURATION::UserPeriodSetName -->

## Known-Backup Restoration Boundary

A specifically reviewed existing-same-key restoration test may use authenticated physical current-state evidence when the joined task export hides the row. It must bind the exact current Y identity and backup-key ownership, disclose which original exported values will replace current values, and pass the separate incident validator. This does not turn the hidden row into an ordinary exported update baseline. The import source accepts the explicit WeeklyExtractFlag entity attribute and maps a nonblank calendar name to WeeklyCalendarId before XML read; it does not run a UI default/listener. Hidden-row removal/merge and deployed source equivalence remain unproved until the controlled native attempt and fresh persisted-state verification. Do not broaden the ordinary adapter operation/field guards.

Select this branch only for the separately qualified incident restoration described in ora_input_validation.md. The existing-target requirement above continues to govern ordinary updates and reverse updates. Initial-create support remains unresolved. Review restoration as its own operation; never rename it to satisfy an ordinary update/create test controller.

The replacement must contain exactly one Y row with all six non-Who exported values equal to the authenticated backup, including its exact physical key. Do not combine recovery with a new business change. Preserve LastUpdateDate, LastUpdatedBy, CreationDate and CreatedBy exactly from the authenticated backup: each is required by IsNotNull=true. Keep only optional LastUpdateLogin blank. Never invent audit users or timestamps, normalize their format, add a timezone or remove fractional precision. Use the compatible fresh current-export metadata without alteration, retain exact ordered headers and row widths, and require independently executed exact-package validation under the reviewed recovery contract. Preparation is not approval or successful persistence.

The claim is limited to exported PCF configuration. Historical nonexported storage values are not presumed null, and unobserved unrelated settings are not reported as verified. Disclose relevant uncertainty in the recovery design. The reviewed import/helper source supports a supplied key when no alternate-key row exists; source-branch similarity does not prove deployed equivalence or successful recovery. Missing source support or a material unresolved effect blocks execution; unused unexposed storage alone is not a blanket prohibition.

Require explicit confirmation of the complete recovery design before preparing its actual candidate. The native Task Hook must evaluate every applicable conditional and base rule on the final immutable artifact; no readiness override or fabricated validation result may replace this evaluation. The invoking workflow owns any separately qualified developer preparation tools; this branch adds no customer dependency on noship, SQL or incident scripts.
