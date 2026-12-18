# Manage Currencies dependencies

Source: supplied prompt and existing task-export/Data Loader workflows. Resolver
contracts are owned only by ora_reference_lookups.md. No ledger, exchange rate,
reporting currency or regional setup is a prerequisite for ordinary creation.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CUR.DEPENDENCIES | step | 40 | resolve_dependency | ready->CUR.DESIGN;blocked->CUR.RETURN_ISSUES | CUR.LOOKUPS | stop | After applicable lookup receipts are available |

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Task format | Confirm effective task context and target same-task package header/XML before preparing data |
| 2 | Reference and target evidence | Resolve territory and check code and name independently using currenciesLOV with the all-rows finder and complete paging |
| 3 | Package preparation | Apply declared create defaults and optional/audit blanks; validate the native FSM package locally; special derivation and updates require separate evidence |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| CUR.TERRITORY | Mandatory issuing territory | Yes | Every new currency | Lookup | Current target response | resolve_currency_territory | Resolve mandatory business label/code without guessing | Require a name or code; correct invalid/ambiguous/conflicting selector | Canonical code and status receipt |
| CUR.IDENTITY | Target identity and conflicts | Yes | Before preparing a create ZIP or classifying a no-op | Lookup | Selected-target currenciesLOV with CurrencyCodeAllRowsFinder and complete code/name paging | check_currency_identity_conflicts | Avoid duplicate code/name without relying on exported seeded coverage or active-only results | Complete independent code and name queries; disclose language and comparison-field limits | Existing/no-op/conflict/not_found, differences and target/finder/page evidence |
| CUR.CONTRACT | Native FSM create package | Yes | Before Data Loader handoff | Verify | Same-task original template metadata, prepared package and declared Currency create/default/blank policy | verify_currency_fsm_contract | Preserve native package and prevent accidental resubmission of baseline records | Leave system-managed audit fields and omitted optionals blank; validate locally; no extra metadata service or trial import | Format, requested-row, default/blank and artifact checks; live acceptance remains unverified until import |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| READY | Applicable evidence is complete for selected target and operation | Declared read-only resolver only; import remains under Data Loader gates |
| MISSING | Business choice, source coverage or contract evidence absent | No import; resolve the named gap |
| INVALID | Identity mismatch, ambiguous match or contradictory metadata | Stop; no substitute workflow |

The enclosing workflow owns project/Run Book/environment/privilege checks before
Data Loader. Those later execution obligations are not validation graph success
conditions and are not reimplemented as another task-local lookup.
