# Manage Bank Branches Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Executor access | Verify the approved signed-in identity and current environment-bound setup, FSM export/import, and Manage Bank Branch access |
| 2 | Branch design | Collect create or update intent, original selectors, and requested values |
| 3 | Parent bank | Resolve exactly one active parent bank from fresh same-target evidence |
| 4 | Existing branch | For update, match exactly one current branch using the original portable selector |
| 5 | Task package | Use the genuine template for create or fresh current export for update and preserve the complete package contract |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| branch_execution_access | Approved executor and effective task access | Yes | Before export or import candidate handoff | Verify | Current authorized effective role/privilege report or security-administrator attestation | role-access-check | Prevents preparing an external operation unless the approved executor effectively holds `ORA_ASM_FUNCTIONAL_SETUPS_USER_ABSTRACT` and `CE_MANAGE_BANK_BRANCH_PRIV`, directly or through inheritance | Supply evidence bound to the exact executor, environment, and observation time; a direct assignment list without inherited expansion is insufficient unless it proves the effective entitlements, and service success proves only the action attempted | Executor, environment, evidence time, effective Functional Setups entitlement, effective task privilege, direct or inherited path |
| branch_parent | Active parent bank | Yes | Create or update | Verify | Fresh same-target `CE_MANAGE_BANKS` current-data export | find_active_parent_bank | A branch must belong to one existing active bank | Provide Country and Bank Name; Bank Number is an optional disambiguator | BankHomeCountry, BankName, optional BankNumber, activity evidence |
| branch_current | One exact current branch | Yes | Update | Verify | Fresh same-target `CE_MANAGE_BANK_BRANCHES` current-data export | find_branch_exact_current_export | Updates must preserve unspecified values and select one source row | Keep original selector values separate from desired values | Original BankHomeCountry, BankName, BankBranchName, and nullable BranchNumber |
| branch_template | Exact task package | Yes | Create or update candidate | Verify | Qualified 27A template or current-data package | qualify_branch_package | Member names, headers, column order, metadata, and CSV width are package controls | Use `CE_BRANCH_INFORMATION.csv` as the implementor target and preserve `BANK_BRANCH.csv` unchanged | Exact package receipt and hashes |
| branch_type | Branch Type code | No | BankBranchType is supplied | Verify | Source-backed package enumeration | resolve_branch_type | The package stores a code, not free text | Choose ABA, CHIPS, OTHER, or SWIFT | Canonical Branch Type code |
| branch_bank_code | Bank Code lookup contract | No | BankCode is nonblank | Confirmed | `CeLookupPVO` / `CE_LOOKUPS`, type `BANK_CODE_<BankHomeCountry>` | resolve_branch_bank_code | The country-specific FSM validator requires an exact `LookupCode`; environment contents remain target-bound | Correct or omit an invalid value | Canonical BankCode |
| branch_rfc | RFC lookup contract | No | Rfc is nonblank | Confirmed | `CeLookupPVO` / `CE_LOOKUPS`, type `RFC_IDENTIFIER` | resolve_branch_rfc | The FSM validator requires an exact `LookupCode`; environment contents remain target-bound | Correct or omit an invalid value | Canonical Rfc |

## Dependency Classification

| Result Category | When Used | Can Continue? |
|---|---|---|
| Satisfied | Every applicable dependency has exactly one qualified result | Yes, to design enforcement |
| Missing | Executor privilege evidence, required parent, source row, package, or conditional reference is absent or denied | No |
| Ambiguous | Executor privilege evidence, parent, or requested update target has zero or multiple matches | No |
| Not applicable | Optional BankCode or Rfc is blank | Yes |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BRANCH.CHECK_DEPENDENCIES | decision | 30 | resolve_dependency | ready->BRANCH.ENFORCE_SCOPE;missing->RETURN_ISSUES;ambiguous->RETURN_ISSUES | BRANCH.RESOLVE_REFERENCES | stop | After input and reference resolution |
