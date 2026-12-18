# Manage Bank Branches Reference Lookups

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| find_active_parent_bank | Before create and before update qualification | Fresh same-target Manage Banks current-data export | Match two-character HomeCountry and BankName; use BankNumber only when supplied for disambiguation; require one active bank | Original BankHomeCountry, BankName, optional BankNumber, and activity evidence | Stop; request corrected or distinguishing parent-bank values |
| find_branch_exact_current_export | Before update and create duplicate lookup | Fresh same-target Manage Bank Branches current-data export | Match original BankHomeCountry, BankName, BankBranchName, and nullable BranchNumber; inspect only the requested identity | Complete selected source row and original selector | Update: zero is target not found and multiple is target ambiguity. Create: one or more exact matches blocks as duplicate. Unrelated duplicates are ignored |
| qualify_branch_package | Before candidate construction | Qualified 27A template or current-data package | Require exact task identity, release, members, metadata, ordered headers, encoding, and row width | Package receipt and source hashes | Stop; do not repair or approximate the package |
| resolve_branch_type | BankBranchType is supplied | Source-backed package codes | Exact code match against ABA, CHIPS, OTHER, or SWIFT | Canonical code | Stop and request one allowed value |
| resolve_branch_bank_code | BankCode is nonblank | `CeLookupPVO` / `CE_LOOKUPS` using `ByLookupTypeCriteria` with `BANK_CODE_<BankHomeCountry>` | Exact `LookupCode` match in country context; source-proven FSM import validation is authoritative | Canonical BankCode | Reject zero match with the surfaced invalid-attribute failure; blank is allowed |
| resolve_branch_rfc | Rfc is nonblank | `CeLookupPVO` / `CE_LOOKUPS` using `ByLookupTypeCriteria` with `RFC_IDENTIFIER` | Exact `LookupCode` match; source-proven FSM import validation is authoritative | Canonical Rfc | Reject zero match with the surfaced invalid-attribute failure; blank is allowed |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Create parent bank is absent or inactive | Stop before candidate generation |
| Update selector has zero or multiple matches | Stop with target-not-found or target-ambiguity |
| Bank Branch Name or Branch Number changes | Keep the original selector separate from the desired value and emit the configured warning |
| BankCode or Rfc is blank | The conditional resolver is not applicable |
| Both branch CSV members exist | Write matching create rows in both members. For update, write the requested row to `CE_BRANCH_INFORMATION.csv` and preserve the companion header. |
| Unrelated duplicate branch identities exist | Preserve or ignore them according to package mode; do not reject the requested candidate |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BRANCH.RESOLVE_REFERENCES | decision | 20 | reference_lookup | resolved->BRANCH.CHECK_DEPENDENCIES;missing->RETURN_ISSUES;ambiguous->RETURN_ISSUES | BRANCH.VALIDATE_INPUT | stop | Resolve the active parent bank, exact requested branch, package, and applicable conditional values |
