# Reference resolution


## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| find_reporting_currency | A new or changed ReportingCurrency | CurrencyCode; authenticated selected environment | GET /fscmRestApi/resources/11.13.18.05/preferredCurrenciesLOV?q=CurrencyCode=<escaped exact code>&fields=CurrencyCode&onlyData=true; paginate with limit/offset | CurrencyCode; hasMore | Require one exact code match after complete pagination; narrower LOV zero-match is no proof of invalidity | Verified CurrencyCode to ReportingCurrency | Zero: request authoritative environment evidence; many: clarify; auth/transport: evidence unavailable. SRC-CURRENCY-REST-26D; SRC-CURRENCY-PVO |
| find_accounting_calendar | A new UserPeriodSetName association | Exact UserPeriodSetName; authenticated selected environment | GET /fscmRestApi/resources/11.13.18.05/accountingCalendarsLOV?q=UserPeriodSetName=<escaped exact name>&fields=UserPeriodSetName,CalendarId,PeriodSetId,PeriodTypeId&onlyData=true; paginate with limit/offset | UserPeriodSetName; CalendarId; PeriodSetId; PeriodTypeId; hasMore | Exactly one complete case-sensitive name match after pagination; never choose first ambiguous result | Send exact UserPeriodSetName; FSM hook resolves IDs. No caller-supplied hidden IDs | Zero/many: clarify with no candidate. FSM uses first row and String.valueOf(null) on no match; exact application error unqualified. SRC-CALENDAR-REST-26D; SRC-TIME-AM; SRC-CALENDAR-PVO |
| resolve_balance_code | New or changed BalanceCode | CE_INTERNAL_BALANCE_CODES, ViewApplicationId 0; selected environment | GET /fscmRestApi/resources/11.13.18.05/standardLookups/CE_INTERNAL_BALANCE_CODES/child/lookupCodes?fields=LookupCode,Meaning,EnabledFlag,StartDateActive,EndDateActive&onlyData=true; paginate limit/offset until hasMore=false through core.fusion-api.apps-common.lookups and core.fusion-api.rest-api-client | LookupCode; Meaning; EnabledFlag; StartDateActive; EndDateActive; hasMore | Apply enabled/date eligibility for the intended as-of context, then exclude ORA_OIBD, ORA_CIBD, ORA_RCLAV, ORA_RCLBD, ORA_ROPAV, ORA_ROPBD; require exactly one case-sensitive code match or unambiguous label mapping; do not close the extensible domain | Exact eligible LookupCode to BalanceCode; bind reference receipt to current baseline/environment/value | Zero: clarify missing/ineligible value with no candidate, without calling it a product-wide prohibition; many: clarify ambiguity; 401/403: stop auth/privilege discovery; transport unavailable: disclose and retain only the exact eligible ordinary-update application-validation route, never implicit verification. SRC-BALANCE-STANDARD-REST-26D; SRC-BALANCE-PREFLIGHT-01; SRC-BALANCE-LOOKUP; SRC-BALANCE-SEED |
| find_transaction_calendar | New or changed DefaultTransactionCalendar | Exact calendar name or explicit ID; selected environment; GL_TRANSACTION_CALENDAR source linkage | GET /api/boss/data/objects/ora/erpCore/generalLedgerSetup/v1/transactionCalendarsView through core.fusion-api.rest-api-client BOSS client with boss_scope and REST-Framework-Version 9; use $limit=25, $offset=0, $sortBy=transactionCalendarId:asc and read to hasMore=false | items; transactionCalendarId; name; hasMore | Exactly one canonical name/ID after complete stable paging and local case-insensitive ambiguity checks; exact-name server filtering is case-sensitive and cannot alone prove case-insensitive absence; reject repeated pages, duplicate/missing IDs and malformed coverage | Verified numeric-string transactionCalendarId to DefaultTransactionCalendar; no HTML ordinal conversion | Zero after complete success: clarify; many: clarify; missing BOSS sign-in/401/403: authorization pending, not absence. Retain only explicitly accepted eligible ordinary-update application validation; never invent an ID or create prerequisites. A historical complete nonproduction read qualified this source recipe; each requested change still requires fresh bound proof. SRC-TRANSACTION-BOSS-OWNER; SRC-TRANSACTION-BOSS-PREFLIGHT-01; SRC-TRANSACTION-CALENDAR-VO; SRC-BO-DEFINITIONS |

ExtractionDuration is validated locally against the five system-defined source codes in the descriptor. It is not a dynamic reference-resolution request. Normalize a reviewed label to the exact code, reject off-domain choices, require explicit create intent and retain cube-state proof for sensitive changes. Source: SRC-EXTRACTION-SEED (CustomizationLevel S) and SRC-UI-OBSERVED (five actual task choices). An empty Generic Lookups child result does not invalidate these source mappings.

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Read-only preflight | Use only the selected workflow and authenticated exact environment. GET discovery does not authorize writes or prove import success. |
| UI truncation | Current task UI can truncate accounting calendars at 500 and warn; never treat it as the complete population. SRC-UI-OBSERVED |
| No public endpoint | Retain the specific partial contract; do not replace it with a database query, undocumented URL, or invented FSM validation. |


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CPO.REFERENCES | decision | 30 | reference_lookup | valid->CPO.DEPENDENCIES;invalid->CPO.ISSUES;missing->CPO.ISSUES | none | stop | create or update |
