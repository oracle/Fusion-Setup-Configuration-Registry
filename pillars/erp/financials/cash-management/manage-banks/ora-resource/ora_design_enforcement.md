# Manage Banks Design Enforcement

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: CE_BANK_INFO::BankName, CE_BANK_INFO::BankNameAlt, CE_BANK_INFO::BankNumber, CE_BANK_INFO::Description, CE_BANK_INFO::HomeCountry, CE_BANK_INFO::TaxRegistrationNumber, CE_BANK_INFO::TaxpayerId -->
<!-- fscr-update-fields: CE_BANK_INFO::BankName, CE_BANK_INFO::BankNameAlt, CE_BANK_INFO::BankNumber, CE_BANK_INFO::Description, CE_BANK_INFO::TaxRegistrationNumber, CE_BANK_INFO::TaxpayerId -->

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Scope | Reject address, contact, branch, account, and email management |
| 2 | Source | Use an empty template for create or a fresh filtered exact-target export for update |
| 3 | Identity | Resolve Country and apply request-scoped `HomeCountry + BankName` matching |
| 4 | Candidate | Emit exactly one requested row with exact package structure |
| 5 | Handoff | Send the immutable candidate to Core Data Loader preview and approval |
| 6 | Verification | Reconcile only the requested target through a targeted export |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every request | Block |  | Addresses, contacts, branches, bank accounts, or BankAdminEmail are included | Remove them from this task and route separately | Yes |
| Create Country and template | Block | resolve_bank_country_lov | Template is populated or Country is unresolved | Use an empty task template and resolve one active Country | Yes |
| Create duplicate check | Block | find_bank_exact_filtered_export | The requested identity already exists | Require zero exact duplicate matches | Yes |
| Update | Block | find_bank_exact_filtered_export | Filtered export does not contain exactly one original-selector match | Obtain a fresh filtered export and resolve exactly one row | Yes |
| Any candidate | Block |  | Candidate has zero or more than one row, wrong members/header, or unrequested field changes | Rebuild from the qualified source package | Yes |
| Bank Name rename | Warn | find_bank_exact_filtered_export | Portable selector changes | Retain the original selector separately, display the warning, and verify old and new identities | Yes |
| HomeCountry, StartDate, or EndDate update | Block |  | An immutable field changes | Restore the source value | Yes |
| Any live export using criteria | Block | find_bank_exact_filtered_export | The request deviates from the qualified `CE_BANK_INFO` / `Set1` / `BankName` criteria, or its receipt mismatches the target task, release, environment, or requested value | Rerun the exact fresh filtered export and validate its receipt | Yes |
| Any mutation | Block |  | Approval is not bound to the immutable one-row candidate | Complete Core Data Loader preview and approval | Yes |
| Targeted verification | Block | find_bank_exact_filtered_export | Requested target is missing, duplicated, or has a wrong requested value | Stop and preserve evidence for diagnosis | Yes |

Unrelated environment rows are outside the candidate and verification scope. Never weaken exact task identity, header validation, member preservation, deterministic generation, immutable preview, or Data Loader governance.

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_bank_country_lov | Create preparation | One active Country display name and two-character code | ora_reference_lookups.md |
| find_bank_exact_filtered_export | Create duplicate lookup, update source selection, and targeted verification | Filter receipt, exact HomeCountry + BankName matches, and complete requested rows | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BANK.ENFORCE_SCOPE | decision | 40 | design_enforcement | ready->BANK.READY_FOR_HANDOFF;blocked->RETURN_ISSUES | BANK.CHECK_DEPENDENCIES | stop | Before a one-row candidate is handed to Core Data Loader |
