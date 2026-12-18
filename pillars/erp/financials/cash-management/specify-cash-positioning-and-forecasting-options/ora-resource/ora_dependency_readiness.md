# Prerequisites and readiness


## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Identity and baseline | Verify native exact-task export/template, selected environment/release and baseline fingerprint |
| 2 | Existing references | Resolve only requested/new reference values using named lookup contract |
| 3 | Cube and preservation | Verify applicable cube state; build complete preserved options singleton before dimension changes |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| CPO.CURRENCY | ReportingCurrency reference | Conditional | New or changed ReportingCurrency | Verify | Selected environment; see reference lookup | find_reporting_currency | No fabricated values or mappings | Clarify no/ambiguous evidence; retain specific application-validation boundary | ReportingCurrency |
| CPO.CALENDAR | UserPeriodSetName reference | Conditional | New or changed UserPeriodSetName | Verify | Selected environment; see reference lookup | find_accounting_calendar | No fabricated values or mappings | Clarify no/ambiguous evidence; retain specific application-validation boundary | UserPeriodSetName |
| CPO.BALANCE | BalanceCode reference | Conditional | New or changed BalanceCode | Verify | Selected environment; see reference lookup | resolve_balance_code | No fabricated values or mappings | Clarify no/ambiguous evidence; retain specific application-validation boundary | BalanceCode |
| CPO.TRANSACTION | DefaultTransactionCalendar reference | Conditional | New or changed DefaultTransactionCalendar | Verify | Selected environment; see reference lookup | find_transaction_calendar | No fabricated values or mappings | Clarify no/ambiguous evidence; retain specific application-validation boundary | DefaultTransactionCalendar |

ExtractionDuration is a fixed source-defined code choice validated locally; no runtime reference receipt is required. Sensitive changes still need current cube-state proof.

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Source-backed exact reference verified for current environment | Read-only lookup only |
| Evidence unresolved | Specific source/response/mapping incomplete or unavailable | No automatic candidate; governed exact-field application validation only if active route explicitly permits |
| Invalid or ambiguous | Known contradiction, duplicate target or ambiguity | No candidate; clarify |
| Missing prerequisite | Required GL calendar/currency configuration absent | Route separate prerequisite task; no implicit creation |


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CPO.DEPENDENCIES | decision | 40 | resolve_dependency | valid->CPO.DESIGN;invalid->CPO.ISSUES;missing->CPO.ISSUES | none | stop | create or update |
