# Ora Error Handling

Source-reviewed task contract. Unresolved contracts block execution; package presence does not prove business-operation support.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing/invalid input | Ask a bounded clarification; do not create a candidate while material input is unresolved. |
| No visible current target | Stop. The export inner join can hide a calendar-less setup row; do not infer permission to create. |
| Calendar finder severe log | Inspect terminal outcome and fresh state; absence of explicit throw is not proof of success or rejection. |
| Failed, partial, timed-out or unknown import outcome | Preserve failed attempt and process identity, follow the active status workflow, obtain fresh state where authorized, and stop before any resubmission. Never reuse a failed candidate. |
| Candidate/hash or stale-baseline mismatch | Invalidate preview/approval; refresh evidence and create a new immutable candidate after resolving the cause. |
| Cleanup/restoration | Reverse only forward-changed business values from fresh state after separate review and approval. Require the original and current physical keys to be valid and identical before writing any rollback artifact. A changed key or missing target requires separately qualified recovery; do not silently rebind a historical configuration to another row. |
| Credentials or diagnostics | Use the active core retention contract. Never place secrets, tokens, environment setup values or machine-specific paths in portable files. |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Before Data Loader handoff | Exact task, environment, immutable package identity, row counts, business changes, validation, unresolved blockers and preservation/recovery plan; active Data Loader owns preview and import approval. |
| After execution | Terminal process/row results, warnings/errors, fresh exact-task export, requested and unrequested value comparisons, separate Run Book synchronization status and human completion decision. |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Any write | No browser/direct REST import, bypass of Run Book/Data Loader, unapproved retry, reconstructed dialogue, or invented terminal/persistence evidence. |
| Validation completion | Do not equate validation-plan completion with load approval, import success, persisted correctness or task completion. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PCF.RESULT | step | 60 | execution_gate | pass->PCF.RETURN_VALIDATION;fail->PCF.RETURN_ISSUES | PCF.DESIGN | stop | All task requests |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PCF.RETURN_VALIDATION | terminal | 70 | terminal | none | PCF.RESULT | stop | Applicable task validations passed; no write authority |
| PCF.RETURN_ISSUES | terminal | 80 | terminal | none | none | stop | Any task-rule issue |

## Evidence

| Source ID | Title | Exact source | Revision context | Authority |
|---|---|---|---|---|
| SRC-CS-AMIMPL | PcfExtractionOptionsServiceAMImpl.java | Implementation source: fusionapps/fin/components/payables/ce/cashPosition/setup/options/service/src/oracle/apps/financials/cashManagement/cashPosition/setup/options/OptionsService/applicationModule/PcfExtractionOptionsServiceAMImpl.java; exact reviewed location retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64; index observed 2026-12-02 13:50:44 UTC; not a deployed-release equivalence claim | Exports only PcfSetupFlag=Y. Import removes the existing PCF row before reading replacement XML, resolves UserPeriodSetName through CalendarVO, calls updatePrimaryKeysInXML(AltKey,false), reads XML with partialFailureAllowed=true, and commits at root AM. Zero/multiple calendar matches log severe without an explicit throw in this hook. Physical-key serialization follows the separately reviewed entity/helper contract. This source inspection alone does not establish deployed behavior or preservation of nonexported storage. |
| SRC-CS-VO | PcfExtractionOptionsVO.xml | Implementation source: fusionapps/fin/components/payables/ce/cashPosition/setup/options/service/src/oracle/apps/financials/cashManagement/cashPosition/setup/options/OptionsService/view/PcfExtractionOptionsVO.xml; exact reviewed location retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64; index observed 2026-12-02 13:50:44 UTC; not a deployed-release equivalence claim | CE_CP_OPTIONS joins GL_CALENDARS through WeeklyCalendarId using an inner join. Calendar entity usage is read-only and not a delete participant. Export filter PcfSetupFlag=Y; AltKey delegates to the EO. A PCF row without a calendar can be invisible in this export, so export absence alone does not prove absence. |
| SRC-CS-BEAN | ManageCashOptions.java | Implementation source: fusionapps/fin/components/payables/ce/cashPosition/setup/options/ui/src/oracle/apps/financials/cashManagement/cashPosition/setup/options/ui/bean/ManageCashOptions.java; exact reviewed location retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64; index observed 2026-12-02 13:50:44 UTC; not a deployed-release equivalence claim | UI sets WeeklyExtractFlag=N for a cleared calendar, Y for a nonempty selected calendar. Save invokes model validation and surfaces CE_PCF_INVALID_WEEKLY_CAL_DATE when invalid. The UI-only listener is not called by migration import. |

## Existing Same-Key Controlled Restoration

An existing PCF row hidden by the calendar join is not an ordinary current-export baseline. Even when its exact key equals the immutable backup, the migration VO removal logic does not prove removal of that hidden row. Source-reviewed explicit weekly-flag serialization and calendar-name mapping do not prove deployed XML merge or successful persistence. Disclose this uncertainty in a separately reviewed nonproduction restoration design; do not claim generic create/N-to-Y support or bypass ordinary helper safeguards. Require independent exact-state and package checks before the single separately approved native attempt. On failure, preserve the new attempt and inspect terminal logs/current state; never retry automatically.

## Known-Backup Restoration Outcome

The separately qualified known-backup restoration is not the ordinary reverse-update helper. Stop before submission on missing/changed backup identity, a current state outside the specifically confirmed absent-row or existing-same-key branch, physical-key collision, stale or untrusted evidence, incompatible metadata, calendar ambiguity, candidate value drift or incomplete independent validation. Do not reuse a failed candidate or request, silently retry, synthesize a key, or use historical data as an ordinary current baseline.

After exact design confirmation and candidate preparation, obtain the invoking workflow's separate immutable-candidate approval. Use only the active Run Book → Task Hook → core Data Loader route. Preserve partial/failed outcomes. Require terminal zero-failure success, a fresh exact-task export with one Y row, all six restored exported values equal to the backup and verified physical identity/calendar link. A process success without this reconciliation is incomplete. Keep restoration evidence separate from the failed attempt and any later ordinary test campaign; never convert a historical failed attempt to PASS. Report the exported-configuration-only claim and unobserved-storage/unrelated-setup limits in the completion decision.
