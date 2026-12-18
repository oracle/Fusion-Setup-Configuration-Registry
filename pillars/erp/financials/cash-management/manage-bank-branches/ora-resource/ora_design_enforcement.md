# Manage Bank Branches Design Enforcement

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: CE_BRANCH_INFORMATION::BankHomeCountry, CE_BRANCH_INFORMATION::BankName, CE_BRANCH_INFORMATION::BankNumber, CE_BRANCH_INFORMATION::BankBranchName, CE_BRANCH_INFORMATION::BankBranchNameAlt, CE_BRANCH_INFORMATION::BranchNumber, CE_BRANCH_INFORMATION::StartDate, CE_BRANCH_INFORMATION::EndDate, CE_BRANCH_INFORMATION::BankBranchType, CE_BRANCH_INFORMATION::Description, CE_BRANCH_INFORMATION::EftSwiftCode, CE_BRANCH_INFORMATION::EftUserNumber, CE_BRANCH_INFORMATION::BankCode, CE_BRANCH_INFORMATION::EdiIdNumber, CE_BRANCH_INFORMATION::EdiLocation, CE_BRANCH_INFORMATION::Rfc -->
<!-- fscr-update-fields: CE_BRANCH_INFORMATION::BankBranchName, CE_BRANCH_INFORMATION::BankBranchNameAlt, CE_BRANCH_INFORMATION::BranchNumber, CE_BRANCH_INFORMATION::EndDate, CE_BRANCH_INFORMATION::BankBranchType, CE_BRANCH_INFORMATION::Description, CE_BRANCH_INFORMATION::EftSwiftCode, CE_BRANCH_INFORMATION::EftUserNumber, CE_BRANCH_INFORMATION::BankCode, CE_BRANCH_INFORMATION::EdiIdNumber, CE_BRANCH_INFORMATION::EdiLocation, CE_BRANCH_INFORMATION::Rfc -->

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Scope | Keep the request to bank-branch create or update |
| 2 | Identity | Resolve one parent bank and, for update, exactly one original branch row |
| 3 | Validation | Apply requiredness, immutable fields, maximum lengths, enumerations, date syntax, BIC syntax, and conditional resolvers |
| 4 | Package | Build the requested row in `CE_BRANCH_INFORMATION.csv`, mirror creates in `BANK_BRANCH.csv`, and preserve every package control |
| 5 | Handoff | Send the immutable candidate only to Core Data Loader preview and approval |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every request | Block |  | Addresses, contacts, bank accounts, parent-bank creation, or physical delete is requested | Route the excluded work to its owning setup task | Yes |
| Create or update | Block | find_active_parent_bank | Exactly one active parent bank is not resolved | Correct or disambiguate the parent selector | Yes |
| Create | Block | find_branch_exact_current_export | The requested portable identity already exists | Choose a different identity or request update | Yes |
| Update | Block | find_branch_exact_current_export | The original selector has zero or multiple matches | Refresh evidence or supply a distinguishing selector | Yes |
| BankBranchName change | Warn | find_branch_exact_current_export | The original selector is not retained separately | Use the original selector and display: Changing Bank Branch Name changes the portable matching key. The original selector is used to locate exactly one source row before the desired value is written. | Yes |
| BranchNumber change | Warn | find_branch_exact_current_export | The original nullable selector is not retained separately | Use the original selector and display: Changing Branch Number changes the portable matching key. The original selector is used to locate exactly one source row before the desired value is written. | Yes |
| Parent selector or StartDate update | Block |  | BankHomeCountry, BankName, BankNumber, or StartDate is changed | Preserve the original value | Yes |
| Candidate construction | Block | qualify_branch_package | Exact package shape is unavailable or the companion contents differ from the expected create rows | Rebuild from the qualified package using each member's own header | Yes |
| BankCode supplied | Block | resolve_branch_bank_code | The value is absent from the country-specific Bank Code lookup used by the FSM import validator | Correct or omit the optional value | Yes |
| Rfc supplied | Block | resolve_branch_rfc | The value is absent from the RFC Identifier lookup used by the FSM import validator | Correct or omit the optional value | Yes |
| Any mutation | Block |  | Approval is missing, stale, or not bound to the immutable preview ID | Complete Core Data Loader preview and contextual approval | Yes |

## Candidate Invariants

| Invariant | Required Result |
|---|---|
| Row mode | Exactly one requested implementor row |
| Target entity | `CE_BRANCH_INFORMATION` only |
| Companion entity | `BANK_BRANCH` contains matching create rows and stays header-only for an update-only request |
| Update preservation | Only requested fields change; every unspecified source value remains unchanged |
| Determinism | Repeated builds from the same inputs produce the same contracted bytes and hashes |
| Reconciliation | Verify requested identities and fields only; unrelated environment rows are not required |
| Submission | This task skill never submits the candidate directly |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_active_parent_bank | Create or update | Selected active parent-bank values | ora_reference_lookups.md |
| find_branch_exact_current_export | Create duplicate lookup or update | Original portable selector and selected source row | ora_reference_lookups.md |
| qualify_branch_package | Candidate construction | Exact package receipt and hashes | ora_reference_lookups.md |
| resolve_branch_bank_code | BankCode is nonblank | Qualified BankCode | ora_reference_lookups.md |
| resolve_branch_rfc | Rfc is nonblank | Qualified Rfc | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BRANCH.ENFORCE_SCOPE | decision | 40 | design_enforcement | ready->BRANCH.READY_FOR_HANDOFF;blocked->RETURN_ISSUES | BRANCH.CHECK_DEPENDENCIES | stop | Before a Manage Bank Branches design is handed to shared export or Core Data Loader |
