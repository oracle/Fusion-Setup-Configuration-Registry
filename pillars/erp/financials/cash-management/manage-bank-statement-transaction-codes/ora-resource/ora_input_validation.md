# Bank Statement Transaction Code Input Validation

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: CE_BANK_TRANSACTION_CODE::TrxCode, CE_BANK_TRANSACTION_CODE::TrxType, CE_BANK_TRANSACTION_CODE::Domain, CE_BANK_TRANSACTION_CODE::Family, CE_BANK_TRANSACTION_CODE::SubFamily, CE_BANK_TRANSACTION_CODE::SeededFlag, CE_BANK_TRANSACTION_CODE::Description -->
<!-- fscr-update-fields: CE_BANK_TRANSACTION_CODE::TrxType, CE_BANK_TRANSACTION_CODE::Domain, CE_BANK_TRANSACTION_CODE::Family, CE_BANK_TRANSACTION_CODE::SubFamily, CE_BANK_TRANSACTION_CODE::SeededFlag, CE_BANK_TRANSACTION_CODE::Description -->

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Operation and task | Exact task CE_MANAGE_BANK_STATEMENT_TRANSACTION_CODES; create or update | Clarify operation or route the other task separately | Normalize only this task's selected rows from the business request or document | Every request | |
| New transaction code | TrxCode, TrxType, Description | Ask only for the missing business values; no candidate | Require nonblank strings; preserve the exact intended TrxCode | Create | |
| Existing target and requested change | Exact original TrxCode and one or more supported changed fields | Ask for exact target or intended change; no candidate | Match exactly one row in a fresh same-task target export | Update | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| TrxCode | Required portable identity, maximum 30 characters; reject empty, duplicate create, nonexistent or ambiguous update target; do not rename through the matching key | Create and update selection | |
| TrxType | Required on create; source-exposed mutable field on update; distinguish package code from UI meaning | Supplied for create or update | resolve_transaction_type |
| Description | Required nonblank business description; maximum 240 characters; do not truncate or invent text | Create or changed description | |
| Domain | Optional source-exposed field; verify supplied nonblank values against its own pinned seed list; preserve omitted values and existing blank-input behavior | Supplied or changed | resolve_iso_domain |
| Family | Optional source-exposed field; verify supplied nonblank values against its own pinned seed list; preserve omitted values and existing blank-input behavior | Supplied or changed | resolve_iso_family |
| SubFamily | Optional source-exposed field; verify supplied nonblank values against its own pinned seed list; preserve omitted values and existing blank-input behavior | Supplied or changed | resolve_iso_subfamily |
| SeededFlag | Source-exposed designation; accept only reviewed Y/N or unambiguous Yes/No labels; do not infer broader Boolean conversions | Explicitly supplied | resolve_seeded_flag |
| LastUpdatedBy, LastUpdateDate, LastUpdateLogin, CreatedBy, CreationDate | Reject implementor-supplied audit fields; keep exact required template headers | Every request | |
| Unsupported or conflicting operation | Reject delete, rename, status/end-date, unknown fields, duplicate identity operations and an update with no effective change | Every request | |
| Bulk or mixed create/update | Preflight the entire request before any candidate; one invalid row prevents candidate generation; no invented product maximum | Multiple requested records | |

Requiredness and lengths: SRC-SERVICE-VO, SRC-PRIMARY-EO, SRC-UI-PAGE. Identity: SRC-PRIMARY-EO and SRC-SERVICE-AM-IMPL. The import VO and EO require Description even where an EDM summary does not mark it not-null.

## Package Preflight

Use the exact task template header and metadata, with CE_BANK_TRANSACTION_CODE.csv and ASM_SETUP_CSV_METADATA.xml only. Reject wrong task, source release/environment mismatch, duplicate/unexpected/unsafe ZIP members, malformed CSV, short/extra rows, reordered headers or stale baseline bindings. Preserve metadata and exact schema; retain explicit trailing empty fields. Use deterministic ZIP generation and independent semantic validation. Emit requested rows only; never reimport unrelated rows as a convenience.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BTCC.VALIDATE_INPUT | decision | 10 | validate_input | valid->BTCC.CHECK_REFERENCES;missing->RETURN_ISSUES;invalid->RETURN_ISSUES | none | stop | This task receives a create or update request |
