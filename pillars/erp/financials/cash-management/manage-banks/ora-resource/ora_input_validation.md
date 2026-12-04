# Manage Banks Input Validation

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: CE_BANK_INFO::BankName, CE_BANK_INFO::BankNameAlt, CE_BANK_INFO::BankNumber, CE_BANK_INFO::Description, CE_BANK_INFO::HomeCountry, CE_BANK_INFO::TaxRegistrationNumber, CE_BANK_INFO::TaxpayerId -->
<!-- fscr-update-fields: CE_BANK_INFO::BankName, CE_BANK_INFO::BankNameAlt, CE_BANK_INFO::BankNumber, CE_BANK_INFO::Description, CE_BANK_INFO::TaxRegistrationNumber, CE_BANK_INFO::TaxpayerId -->

## Supported Field Contract

| CSV Field | Create | Update | Validation |
|---|---|---|---|
| BankName | Required | Editable | Nonblank string; maximum 360 characters |
| HomeCountry | Required | Immutable | Resolve exactly one active Country and serialize its two-character territory code |
| BankNumber | Optional | Editable | String; maximum 30 characters; no global numeric, format, requiredness, or uniqueness rule |
| BankNameAlt | Optional | Editable | String; maximum 360 characters |
| Description | Optional | Editable | String; maximum 2000 characters |
| TaxpayerId | Optional | Editable | String; maximum 20 characters |
| TaxRegistrationNumber | Optional | Editable | String; maximum 50 characters |
| StartDate, EndDate | Template or server managed | Immutable | Reject user changes |
| BankAdminEmail | Excluded | Excluded | Reject as outside scope |
| CreatedBy, CreationDate, LastUpdateDate, LastUpdateLogin, LastUpdatedBy | Server managed | Server managed | Reject as user inputs |
| SupressRowValidation, ValidateCountrySpecific | Package managed | Package managed | Do not expose as business inputs |

## Request and Identity Rules

| Condition | Result | Applies When | Resolver |
|---|---|---|---|
| Operation is not create or update | Reject | Every request | |
| Address, contact, branch, bank account, or BankAdminEmail work is requested | Reject and route separately | Every request | |
| Create is missing BankName or Country | Reject | Create | resolve_bank_country_lov |
| Create duplicate lookup returns zero exact HomeCountry + BankName matches | Continue | Create | find_bank_exact_filtered_export |
| Create duplicate lookup returns one or more exact matches | Reject as already existing | Create | find_bank_exact_filtered_export |
| Update source lookup returns zero exact original-selector matches | Reject as target not found | Update | find_bank_exact_filtered_export |
| Update source lookup returns multiple exact original-selector matches | Reject as target ambiguous | Update | find_bank_exact_filtered_export |
| Update source lookup returns exactly one match | Copy that complete row and apply only requested changes | Update | find_bank_exact_filtered_export |
| BankName changes | Continue only after the required portable-key warning; retain original selector separately from desired BankName | Update | find_bank_exact_filtered_export |
| HomeCountry, StartDate, EndDate, excluded, audit, or package-control fields are requested for update | Reject | Update | |

`BankPartyId` is the internal database primary key and is not a CSV field. `HomeCountry + BankName` is the portable request selector. Unrelated duplicate identities in the environment are outside request-scoped matching and do not block a candidate.

## Package Preflight

1. Require exact `CE_MANAGE_BANKS` task identity and a supported template or filtered current-data export from the target release.
2. Require exactly one `CE_BANK_INFO.csv` and one `ASM_SETUP_CSV_METADATA.xml`; reject duplicate, encrypted, traversal, or unexpected members.
3. Preserve the exact 17-column header order, row width, encoding, newline convention, quoting, metadata policy, and supported ZIP attributes.
4. Create from an empty template and emit exactly one requested row. Update from exactly one matched source row and emit exactly that updated row.
5. Reparse the serialized CSV, rerun field validation, and require only allowed requested changes.
6. Build deterministically and reopen the ZIP to verify member inventory, CRCs, header parity, row count, and task identity.
7. Hand the immutable ZIP to Core Data Loader. This task skill performs no direct write.

Country validation in this skill is limited to the active Country lookup and two-character serialization contract. No other Country-dependent Bank Number, alternate-name, or taxpayer rule is evaluated offline.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BANK.VALIDATE_INPUT | decision | 10 | validate_input | valid->BANK.RESOLVE_EXISTING;missing->RETURN_ISSUES;invalid->RETURN_ISSUES | none | stop | A Manage Banks create or update request is received |
