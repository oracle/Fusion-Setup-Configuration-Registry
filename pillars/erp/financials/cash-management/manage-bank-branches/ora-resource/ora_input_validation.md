# Manage Bank Branches Input Validation

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: CE_BRANCH_INFORMATION::BankHomeCountry, CE_BRANCH_INFORMATION::BankName, CE_BRANCH_INFORMATION::BankNumber, CE_BRANCH_INFORMATION::BankBranchName, CE_BRANCH_INFORMATION::BankBranchNameAlt, CE_BRANCH_INFORMATION::BranchNumber, CE_BRANCH_INFORMATION::StartDate, CE_BRANCH_INFORMATION::EndDate, CE_BRANCH_INFORMATION::BankBranchType, CE_BRANCH_INFORMATION::Description, CE_BRANCH_INFORMATION::EftSwiftCode, CE_BRANCH_INFORMATION::EftUserNumber, CE_BRANCH_INFORMATION::BankCode, CE_BRANCH_INFORMATION::EdiIdNumber, CE_BRANCH_INFORMATION::EdiLocation, CE_BRANCH_INFORMATION::Rfc -->
<!-- fscr-update-fields: CE_BRANCH_INFORMATION::BankBranchName, CE_BRANCH_INFORMATION::BankBranchNameAlt, CE_BRANCH_INFORMATION::BranchNumber, CE_BRANCH_INFORMATION::EndDate, CE_BRANCH_INFORMATION::BankBranchType, CE_BRANCH_INFORMATION::Description, CE_BRANCH_INFORMATION::EftSwiftCode, CE_BRANCH_INFORMATION::EftUserNumber, CE_BRANCH_INFORMATION::BankCode, CE_BRANCH_INFORMATION::EdiIdNumber, CE_BRANCH_INFORMATION::EdiLocation, CE_BRANCH_INFORMATION::Rfc -->

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Operation | Create or update | Block | Ask which branch operation is intended | Every request | |
| Parent bank | BankHomeCountry and BankName; optional BankNumber | Block | Resolve one active parent bank | Create or update | find_active_parent_bank |
| Branch identity | BankBranchName and explicit nullable BranchNumber | Block | Request Bank Branch Name and represent blank Branch Number explicitly | Create | find_active_parent_bank |
| Original selector | Original BankHomeCountry, BankName, BankBranchName, and BranchNumber | Block | Match one current source row | Update | find_branch_exact_current_export |
| Change intent | At least one supported requested change | Block | Ask what should change and preserve omitted values | Update | |

## Field Validation

| Field or Group | Create | Update | Validation or Result |
|---|---|---|---|
| BankHomeCountry | Required, exactly 2 characters | Immutable original selector | Resolve one active country code; reject blank, overlength, or changed value |
| BankName | Required, maximum 360 characters | Immutable original selector | Reject blank, overlength, unresolved, or changed parent bank |
| BankNumber | Optional, maximum 30 characters | Immutable parent disambiguator | Do not invent; reject overlength or requested change |
| BankBranchName | Required, maximum 360 characters | Editable after one original match | Reject blank or overlength; a rename requires the configured portable-key warning |
| BranchNumber | Optional, maximum 30 characters | Editable after one original match | Blank is a valid explicit key component; a change requires the configured portable-key warning |
| BankBranchNameAlt | Optional, maximum 360 characters | Editable | Reject overlength |
| BankBranchType | Optional, maximum 30 characters | Editable | Accept only ABA, CHIPS, OTHER, or SWIFT |
| Description | Optional, maximum 2000 characters | Editable | Reject overlength |
| EftSwiftCode | Optional, maximum 30 characters | Editable | When supplied as BIC, require 8 or 11 alphanumeric characters |
| EftUserNumber, BankCode, EdiIdNumber, Rfc | Optional, maximum 30 characters | Editable | Reject overlength; validate nonblank BankCode with `BANK_CODE_<BankHomeCountry>` and nonblank Rfc with `RFC_IDENTIFIER` through the FSM lookup validator |
| EdiLocation | Optional, maximum 40 characters | Editable | Reject overlength |
| StartDate | Optional | Unsupported | Reject malformed date-time; omit for current database time; reject all updates |
| EndDate | Optional | Editable | Reject malformed date-time; null defaults to 31-Dec-4712 |
| BankNameAlt | Never requested | Never requested | Parent display field; preserve package or source serialization |
| Audit fields | Never requested | Never requested | Reject explicit values for CreatedBy, CreationDate, LastUpdateDate, LastUpdateLogin, or LastUpdatedBy |
| Internal service controls | Never requested | Never requested | Reject explicit values and do not expose implementation switches |
| Address, contact, bank account, or parent-bank creation | Excluded | Excluded | Reject from this task scope and route to the owning setup task |

## Package Validation

| Check | Required Behavior |
|---|---|
| Target member | Write exactly one requested row to `CE_BRANCH_INFORMATION.csv` |
| Companion member | Write the same create row to `BANK_BRANCH.csv` in its own column order. Keep it header-only for update. |
| Structure | Preserve all members, metadata, exact headers, column order, encoding, and one field per header including trailing blanks |
| Selector | Match only the requested original selector; unrelated duplicates do not block |
| Candidate | Produce a deterministic requested-only package; do not submit it from this skill |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BRANCH.VALIDATE_INPUT | decision | 10 | validate_input | valid->BRANCH.RESOLVE_REFERENCES;missing->RETURN_ISSUES;invalid->RETURN_ISSUES | none | stop | A Manage Bank Branches create or update request is received |
