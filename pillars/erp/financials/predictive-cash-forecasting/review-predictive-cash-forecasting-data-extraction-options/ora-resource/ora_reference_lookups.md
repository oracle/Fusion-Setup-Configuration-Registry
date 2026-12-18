# Ora Reference Lookups

Source-reviewed task contract. Unresolved contracts block execution; package presence does not prove business-operation support.

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| find_pcf_calendar_by_exact_name | An explicitly selected nonblank calendar needs identity resolution | UserPeriodSetName | GET /fscmRestApi/resources/11.13.18.05/accountingCalendarsLOV; exact safely escaped q filter on UserPeriodSetName | UserPeriodSetName, CalendarId, PeriodType | Require exactly one case-sensitive name; retrieve all matching pages | Portable UserPeriodSetName; import service owns WeeklyCalendarId mapping | Zero is missing prerequisite; multiple is ambiguity. Stop; never select first or assume import rejects. |

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| verify_pcf_calendar_coverage | ExtractionDuration or UserPeriodSetName is explicitly changed and the resulting calendar is nonblank | Authoritative same-environment Oracle UI evidence collected by the active workflow: exact calendar name, Period Frequency, unambiguous full Start Date, environment, observed-at and source/collector identity | Bind evidence to the resulting exact calendar and environment. Require Weekly / WEEK and a full ISO date no later than the source-defined extraction-period boundary. Reject missing, ambiguous or mismatched evidence; never infer a century from a two-digit display year. | Verified prerequisite result only; no extra package columns and no client-provided physical IDs | Stop only the dependent design; collect exact read-only UI evidence or bounded clarification. An unchanged calendar/duration on a balance-only update does not require new calendar proof. |

## Assisted Evidence Collection

The active workflow collects this receipt from Oracle, not from an arbitrary local default: Setup and Maintenance > Financials > Financial Reporting Structures > Manage Accounting Calendars; search the exact calendar name; open its details without changing values; record Name, Period Frequency and Start Date with an unambiguous full year; cancel. If the UI date is ambiguous, request exact authoritative date clarification and retain the gap; do not guess. Bind the receipt to the current environment, exact requested resulting calendar and observation. This read-only assisted source does not claim an automatic REST frequency/date resolver. Do not obtain a general-lookup Data Only Export from the Accounting Calendars task.

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Authorization and ownership | Read-only lookup only through the active workflow and its qualified client; no browser/direct REST mutation and no prerequisite creation in this task. |
| Public preflight availability | A qualified public preflight is early feedback. No-match and ambiguity remain data issues. Availability failure is never an automatic success; use an FSM fallback only where its exact validation/resolution is source-confirmed. |
| Calendar import boundary | The migration hook resolves calendar name using CalendarVO; its name criterion does not establish weekly frequency or coverage, and severe logging does not prove a transaction rejection. |
| REST documentation release | Exact calendar REST contract reviewed in 26C after the 26D exact topic was inaccessible. Do not relabel the fallback as 26D. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PCF.LOOKUPS | step | 20 | reference_lookup | pass->PCF.DEPENDENCIES;fail->PCF.RETURN_ISSUES | PCF.INPUT | stop | All task requests |

## Evidence

| Source ID | Title | Exact source | Revision context | Authority |
|---|---|---|---|---|
| SRC-CS-LOOKUP | FndLookupsPVO.xml | Implementation source: fusionapps/fin/components/payables/ce/cashPosition/setup/options/model/src/oracle/apps/financials/cashManagement/cashPosition/setup/options/model/uiModel/view/FndLookupsPVO.xml; exact reviewed location retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64; index observed 2026-12-02 13:50:44 UTC; not a deployed-release equivalence claim | Duration lookup reads ce_lookups joined to FND_LOOKUP_VALUES_B by type/code. EnabledFlag=Y criterion and type binding are explicit. No corresponding duration validation is explicitly called by the migration hook. |
| SRC-CS-DURATION-SEED | CeLookupTypeSD.xml | Implementation source: fusionapps/fin/ce/db/data/FinCeSharedSetup/CeLookupTypeSD.xml; exact reviewed location retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64; index observed 2026-12-02 13:50:44 UTC; not a deployed-release equivalence claim | Seeded system lookup, ViewApplicationId 260, CustomizationLevel S. Codes and labels: ORA_LAST_3_MONTH=Last 3 months; ORA_LAST_6_MONTH=Last 6 months; ORA_LAST_1_YEAR=Last 1 year; ORA_LAST_2_YEAR=Last 2 years; ORA_LAST_3_YEAR=Last 3 years. Seed rows enabled; current environment values still separately verified only by read-only UI for these labels. |
| SRC-CS-BALANCE | BalanceCodePVO.xml | Implementation source: fusionapps/fin/components/payables/ce/cashPosition/setup/options/model/src/oracle/apps/financials/cashManagement/cashPosition/setup/options/model/uiModel/view/BalanceCodePVO.xml; exact reviewed location retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64; index observed 2026-12-02 13:50:44 UTC; not a deployed-release equivalence claim | Underlying lookup type CE_INTERNAL_BALANCE_CODES. PCFBalanceCodeVC restricts code to CLBD or CLAV. UI and Help corroborate closing booked / closing available labels. This selection evidence does not prove a migration-path lookup validator. |
| SRC-CS-CALENDAR | CalendarVO.xml | Implementation source: fusionapps/fin/components/payables/ce/cashPosition/setup/options/model/src/oracle/apps/financials/cashManagement/cashPosition/setup/options/model/uiModel/view/CalendarVO.xml; exact reviewed location retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64; index observed 2026-12-02 13:50:44 UTC; not a deployed-release equivalence claim | Import finder binds the exact case-sensitive UserPeriodSetName and returns CalendarId. Weekly frequency filtering is a separate UI criterion, not present in the import finder. Customer-configured calendar existence, frequency and applicable dates require environment verification. |
| SRC-CS-AMIMPL | PcfExtractionOptionsServiceAMImpl.java | Implementation source: fusionapps/fin/components/payables/ce/cashPosition/setup/options/service/src/oracle/apps/financials/cashManagement/cashPosition/setup/options/OptionsService/applicationModule/PcfExtractionOptionsServiceAMImpl.java; exact reviewed location retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64; index observed 2026-12-02 13:50:44 UTC; not a deployed-release equivalence claim | Exports only PcfSetupFlag=Y. Import removes the existing PCF row before reading replacement XML, resolves UserPeriodSetName through CalendarVO, calls updatePrimaryKeysInXML(AltKey,false), reads XML with partialFailureAllowed=true, and commits at root AM. Zero/multiple calendar matches log severe without an explicit throw in this hook. Physical-key serialization follows the separately reviewed entity/helper contract. This source inspection alone does not establish deployed behavior or preservation of nonexported storage. |
| SRC-CS-UIMODEL | OptionsAMImpl.java | Implementation source: fusionapps/fin/components/payables/ce/cashPosition/setup/options/model/src/oracle/apps/financials/cashManagement/cashPosition/setup/options/model/uiModel/applicationModule/OptionsAMImpl.java; exact reviewed location retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64; index observed 2026-12-02 13:50:44 UTC; not a deployed-release equivalence claim | PCF onLoad creates an in-memory row only when needed, setting CpOptionId=2, duration ORA_LAST_3_MONTH, BalanceCode=CLBD, WeeklyExtractFlag=N, PcfSetupFlag=Y and null calendar. These are UI-path initializations, not migration-service defaults. Calendar validation requires the calendar start not to be after today minus duration. Default balance CLBD conflicts with current Help default CLAV; do not silently choose either for new intent. |
| SRC-CS-CALENDAR-EO | CalendarPEO.xml | Implementation source: fusionapps/fin/components/ledger/gl/calendars/accounting/publicEntity/src/oracle/apps/financials/generalLedger/calendars/accounting/publicEntity/CalendarPEO.xml; exact reviewed location retained in developer Source Register | FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64; index observed 2026-12-02 13:50:44 UTC; not a deployed-release equivalence claim | Reached from CalendarVO through its exact CodeSearch link; resolved path verified in browser. UserPeriodSetName is required with precision 15, corroborated by the public accountingCalendarsLOV JSON-schema maxLength=15. |

Read-only assisted calendar evidence mechanics: SRC-CAL-PREREQ-UI, reviewed 2026-12-03. Exact environment observations remain developer/project evidence; no observed business values are defaults or portable fixtures.

## Verified Receipt Contract

| Field | Requirement |
|---|---|
| sourceTaskCode, sourceKind | GL_MANAGE_ACCOUNTING_CALENDARS and oracle-ui-readonly; the invoking workflow verifies the observation source. |
| sourceEvidenceSha256, collector, observedAt | Immutable evidence digest, identified collector and timezone-qualified observation timestamp. The evidence collection date is the explicit validationDate. |
| baselineSha256, environment, calendarName | Bind to the exact fresh baseline bytes, its ProcessEnv and the resulting exact calendar name. |
| frequencyCode | WEEK; reject any other frequency. |
| startDate, validationDate | Strict unambiguous YYYY-MM-DD dates. Calendar start must be no later than validationDate minus the source duration months, with month-end clipping. Never infer a century from a short UI year. |
| prerequisite entity, field, resolver, status | Match the requested entity and dependent field; resolver RESOLVER-PCF-CALENDAR-COVERAGE; status satisfied. Developer/implementor override status is not proof of a known prerequisite. |

Receipt validation is offline context validation. It does not prove Oracle authenticity or freshness by itself; the active workflow must collect the current observation and bind it to the current candidate baseline.
