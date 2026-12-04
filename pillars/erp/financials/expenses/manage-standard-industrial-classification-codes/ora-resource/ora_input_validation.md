# SIC Input Validation

Evidence: ../references/source-notes.md and ../references/field-contracts.json. Scope: code maintenance within the existing EXM_SIC_CODE type. Reference reads use core.fusion-api.rest-api-client; writes use the active Run Book and core.data-loader.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Operation | Explicit create or update | Ask for operation; do not infer create from an empty export | Retain user-confirmed workbook action | Every request |  |
| Portable code identity | LookupType=EXM_SIC_CODE, LookupCode, ViewApplicationId, SetCode | Resolve destination context or stop before packaging | Use exact type and reference-set evidence; preserve code as text | Every row | resolve_sic_reference_context |
| Create meaning | Meaning | Request nonblank meaning | Preserve supplied business text | Create |  |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Task and input scope | Accept only this TaskCode and existing EXM_SIC_CODE type. Create/update target code rows; parent and translation rows are preservation context. Reject unknown input fields and operations outside reviewed contracts. | Every request |  |
| Field contracts | Apply source-backed per-field create/update dispositions in references/field-contracts.json. Never update identity/audit fields. Reject formulas in input cells; retain leading zeros in code. | Every row |  |
| Text and flags | LookupType and LookupCode precision 30; Meaning precision 80; Description precision 240; Tag precision 150; EnabledFlag Y or N. Preserve supplied values; never truncate. Reject blank Meaning on create. | Supplied fields |  |
| Dates and sequence | Parse strict ISO dates; when both dates exist require StartDateActive <= EndDateActive. DisplaySequence must be an integer; preserve omitted optional values on update. | Supplied values |  |
| Duplicate identity and meaning | Reject duplicate full type/code/view/set identities and duplicate resulting meanings within type/view/set. A customer-modified export is not complete destination population. | Create/update | resolve_sic_reference_context |
| Package integrity | Require exact task, matching template/current schema and environment, explicit CSV trailing blanks, safe member paths, deterministic serialization and unchanged current metadata. Export role is proven by job provenance and hashes, not row count. | Package preparation |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SIC.INPUT | step | 10 | validate_input | valid->SIC.REFERENCES;invalid->SIC.ERROR | none | stop | Every task request |

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: FUN_APP_GENERIC_LOOKUP::ChangeSinceLastRefresh, FUN_APP_GENERIC_LOOKUP::Description, FUN_APP_GENERIC_LOOKUP::DisplaySequence, FUN_APP_GENERIC_LOOKUP::EnabledFlag, FUN_APP_GENERIC_LOOKUP::EndDateActive, FUN_APP_GENERIC_LOOKUP::LookupCode, FUN_APP_GENERIC_LOOKUP::LookupType, FUN_APP_GENERIC_LOOKUP::Meaning, FUN_APP_GENERIC_LOOKUP::SetCode, FUN_APP_GENERIC_LOOKUP::StartDateActive, FUN_APP_GENERIC_LOOKUP::Tag, FUN_APP_GENERIC_LOOKUP::ViewApplicationId -->
<!-- fscr-update-fields: FUN_APP_GENERIC_LOOKUP::Description, FUN_APP_GENERIC_LOOKUP::DisplaySequence, FUN_APP_GENERIC_LOOKUP::EnabledFlag, FUN_APP_GENERIC_LOOKUP::EndDateActive, FUN_APP_GENERIC_LOOKUP::Meaning, FUN_APP_GENERIC_LOOKUP::StartDateActive, FUN_APP_GENERIC_LOOKUP::Tag -->
