# Intercompany System Options Dependency Readiness

Source: supplied Manage_Intercompany_System_Options.md, Mandatory Validations, Existence Validation Before Creation and Execution and Safety Rules. This task verifies prerequisite readiness; it does not create referenced setup. Project orchestration owns any cross-task execution order.

Schema source: Developer-supplied XDF table definition, series FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64, header revision /st_fusionapps_pt-v2mibfphdev/7 dated 2026-09-17 12:12:44. This is schema evidence for that source revision, not proof of the target environment release, live row values or FSM import shape.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Native task source and Data Loader context | Use the selected native task artifact and Data Loader source/preflight context; no separately retrieved current-options baseline is required |
| 2 | Referenced option values | Verify all applicable currencies, rate types, calendar and transaction-type references before handoff |
| 3 | Calendar replacement execution | Delegate eligibility enforcement to core.data-loader and its native FSM import result; no separate FSCR period-status precheck |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| conversion_rate_type | Intercompany-eligible conversion rate type | Yes | Initial configuration or conversion rate is selected, retained or changed | Verify | Oracle 26D currencyConversionTypesLOV plus CodeSearch UI eligibility evidence | resolve_conversion_rate_type | A display label alone is not the stored conversion code; the UI excludes User | Supply an exact display name or typed string identifier; resolve ambiguity | Exact stored conversion code, display name and source evidence; FSM serialization remains separate |
| currency | Intercompany and threshold currency | Conditional | Currency is present or minimum amount is set | Verify | Oracle 26D preferredCurrenciesLOV with CodeSearch monetary/enabled criteria | resolve_intercompany_currency | Referenced currencies must exist | Resolve exact supported currency identity | Currency validity, accepted code and documented regular Precision when amount precision applies |
| calendar | Accounting calendar and returned period type | Conditional | Calendar is present or changed | Verify | Oracle 26D accountingCalendarsLOV read-only response from the verified target environment | resolve_intercompany_calendar | A calendar name alone does not prove an accounting calendar; the LOV also includes commitment calendars | Supply an exact display/internal name or CalendarId; resolve ambiguity before import mapping | resolved_calendar identity fields, Accounting classification and exact returned PeriodType |
| transaction_type | Enabled default transaction type | Conditional | Default transaction type is present | Verify | Oracle 26D intercompanyTransactionTypesLOV with CodeSearch enabled/nonmaster criteria | resolve_default_transaction_type | Disabled or ineligible defaults are unsafe | Select an enabled type appropriate to the intended flow | Accepted transaction-type identity and eligibility |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Applicable resolver evidence is complete and current | No create required |
| Lookup | Supported resolver contract and workflow are available | Read-only lookup only through declared workflow |
| Blocked | Missing, ambiguous, incomplete or unsupported evidence | No mutation or invented fallback |
| Not Applicable | Conditional reference is absent and actual task metadata permits omission | No lookup or creation |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ICSO.CHECK_DEPENDENCIES | step | 30 | resolve_dependency | ready->ICSO.ENFORCE_DESIGN;blocked->ICSO.ERROR | ICSO.DERIVE_DEFAULTS | stop | Require evidence for all applicable dependencies; user input presence is not proof |

## Supplied ADF Evidence

Developer-supplied ADF implementation analysis (2026-10-20), inspected series FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64; runtime behavior was not exercised. SystemOptionEOImpl.java (identity/create/delete: 350; amount/currency/precision: 72; warnings: 213; synchronization: 257; reset: 319), SystemOptionEO.xml (validators: 947), SystemOptionVO.xml (LOV mappings: 59), PeriodStatusVVO.xml (open-period criterion: 143), and FunSystemOptionBean.java (save handlers: 108).

This source establishes inspected application behavior only. It does not establish an FSM field/header, target runtime identity, accepted import code, live read contract or local data authority. Keep unresolved execution contracts blocking.

## Contract Completion Requirements

Use the normal compiled task plan with the existing Data Loader preview/approval workflow. Native field/reference resolution, code acceptance, calendar eligibility and update/existence/conflict handling are delegated to Data Loader/Fusion. This task performs no independent baseline read, before/after comparison or no-change shortcut, and makes no guarantee that Data Loader compares current settings or preserves omitted values through a separate read. Keep supplied native data intact and report actual native results. Structural readiness is separate from behavioral evidence and merge authorization.
