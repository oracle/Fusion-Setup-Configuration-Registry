# Manage Banks Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Executor access | Verify the approved signed-in identity and current environment-bound setup, FSM export/import, and Manage Bank access |
| 2 | Bank request | Collect operation, Country, original selector when updating, and requested values |
| 3 | Package source | Create requires an empty task template; update requires a fresh filtered current-data export |
| 4 | Reference and identity | Resolve Country and perform request-scoped exact identity matching |
| 5 | Candidate | Produce one validated row and an immutable Data Loader preview |
| 6 | Verification | Use a targeted export for the requested identity only |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| bank_template | Empty task template | Yes | Create | Verify | Fresh same-target `CE_MANAGE_BANKS` template export |  | Provides exact package structure without current rows | Obtain a template-only export | Task identity, members, header, metadata, release |
| bank_country | Active Country | Yes | Create | Verify | Target `territoriesLOV` through `core.fusion-api.rest-api-client` | resolve_bank_country_lov | Supplies one enabled, non-obsolete two-character `HomeCountry` from an exact code or display-name match | Choose one active Country; resolver failure stops preparation | Display name, territory code, active-state result, pagination completion, environment identity, and observation time |
| bank_duplicate | Exact duplicate result | Yes | Create | Verify | Filtered current-data export using requested Bank Name | find_bank_exact_filtered_export | Prevents an existing portable identity from being submitted as create | Continue only with zero exact matches | HomeCountry and BankName |
| bank_current | Exact current bank | Yes | Update | Verify | Fresh filtered current-data export using original Bank Name | find_bank_exact_filtered_export | Establishes one source row and original selector | Require exactly one exact match | Original HomeCountry, BankName, and complete row |
| filtered_export_contract | Qualified criteria payload | Yes | Create, update, verification | Satisfied structurally; verify fresh at runtime | Controlled 27A live-readonly export evidence | find_bank_exact_filtered_export | Prevents fallback to a full export | Use the qualified `CE_BANK_INFO` / `Set1` / `BankName` criteria and validate the receipt | Serialized criteria, task and process identity, terminal result, package hash, release, and exact matching rows |
| sparse_metadata_policy | Sparse package metadata source | Yes | Before live Data Loader handoff | Verify before live Data Loader handoff | Template and filtered export packages |  | Ensures one-row packages retain accepted metadata | Qualify create and update package metadata through governed live E2E | Member hashes and import result |

## Dependency Classification

| Result Category | When Used | Can Continue? |
|---|---|---|
| Satisfied | All operation-specific evidence is exact and current | Continue to design gate |
| Verify | A fresh template, filtered export, Country lookup, or targeted export is required | Read-only resolution only |
| Business decision | The requested values or intended bank are unclear | No |
| Technical gap | A fresh filtered package is unavailable or mismatched; sparse metadata is unqualified; or requested mutation behavior lacks evidence | Stop that live path |
| Controlled warning | Bank Name rename is requested | Continue only after warning and with original selector retained separately |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BANK.CHECK_DEPENDENCIES | decision | 30 | resolve_dependency | ready->BANK.ENFORCE_SCOPE;missing->RETURN_ISSUES;ambiguous->RETURN_ISSUES | BANK.RESOLVE_EXISTING | stop | After Country and request-scoped identity resolution |
