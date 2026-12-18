# Audit-list dependency readiness

## Assignment-only delegation

For an explicit `AUDIT_LIST` Business Unit assignment-only request routed from
[the assignment skill](../../manage-expense-report-audit-and-receipt-rule-assignments/SKILL.md), apply its
[ora_design_enforcement.md](../../manage-expense-report-audit-and-receipt-rule-assignments/ora-resource/ora_design_enforcement.md)
controls at this resource. Require its exact owning-task template, fresh
baseline, complete current-request history and reference evidence, and a
preservation manifest proving all rule definitions and other members unchanged.
The definition-specific rules below apply to rule-definition mutations; their
lookups and defaults do not apply to unchanged retained definitions. Never
select this delegation from a populated child CSV alone or permit mixed
definition/assignment mutations. Unresolved assignment qualifications remain
blocking; this section grants no validation waiver or execution approval.
Core Data Loader owns the final immutable preview and later approval.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 0 | Customer workbook choices | Collect complete Currency choices from the selected environment before workbook delivery |
| 1 | Rule identity | Establish exact root identity and applicable operation before candidate handoff |
| 3 | Criterion reference context | Qualify supplied currencies and canonical flag values |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| audit_list_currency | Currency | Yes for workbook delivery; conditional in rule | Customer workbook delivery; currency supplied or MonthlyTotalFlag=Y | Verify | Complete preferredCurrenciesLOV collection filtered monetary/enabled; import validator not asserted | resolve_audit_list_currency | Populate the dropdown and verify the selected currency | Choose Currency from the environment dropdown | MonthlyTotalCurrencyCode |
| audit_list_flags | Criterion flag domain | Conditional | Criterion selection supplied | Verify | Canonical two-state Y/N input domain with local off-domain guard | resolve_audit_list_flag_domain | Keep Y/N package codes distinct from UI labels | Explicitly state selected criteria; no invented default | Canonical Y/N for supplied criterion |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Blocked | Authoritative lookup contract or operation qualification remains incomplete | No automatic lookup or prerequisite creation |
| Verify | Exact reference is supplied but its authoritative context needs qualification | Only after the declared contract is complete and separately authorized |

Sources: SRC-CODE-AUDLIST-AMIMPL; SRC-CODE-AUDLIST-BO-REF; SRC-CODE-AUDLIST-ASSIGN-EO; SRC-CODE-AUDLIST-UI-VO. Exact links and authority boundaries: ../references/source-register.json.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| AUDLIST_DEPENDENCIES | step | 6 | resolve_dependency | success->AUDLIST_DEFAULTS;failure->AUDLIST_ERRORS | AUDLIST_LOOKUP_FLAGS | stop | Always |
