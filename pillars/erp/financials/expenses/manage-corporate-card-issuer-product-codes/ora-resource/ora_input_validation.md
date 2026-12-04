# Product-code workbook validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Workbook | Generated Product Codes sheet only; row 4 headers and row 5 records | Provide an environment-populated workbook | Refresh references, generate the form and give it to the implementor | Initial intake | resolve_product_code_references |
| Code identity | Lookup Type, literal Lookup Code, Reference Data Set Code | Return sheet/cell issues | Preserve text identifiers and select current reference values | Each code row | |
| Business labels | Meaning for a new code | Return a cell-level issue | Obtain the missing business label | Create | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Literal workbook | Reject formulas, macros, external relationships, errors, duplicate/unknown headers, unknown populated sheets, unsafe paths and oversized ZIPs | Parse | |
| Model limits | Type/code 30; meaning 80; description 240; tag 150 characters; real ISO dates and signed whole-number sequence within 18 digits | Populated cells | |
| No silent changes | Blank update fields preserve values. Reject Clear, identity changes, independent translation/DFF authoring and security/module settings | Every row | |
| Lookup preflight | Resolve exact type/view/module/set/code identities, configuration restrictions, resulting meaning uniqueness and retained date order | Before building a candidate | resolve_product_code_references |
| Existing row preservation | Require the exact baseline row for every update; do not synthesize an export-omitted existing record | Update | resolve_product_code_references |
| Code-only scope | Reject lookup-type creation, parent-label edits, legacy Lookup Types sheets, and nonempty or malformed normalized type rows; parent CSVs remain header-only | Every input/candidate | resolve_product_code_references |

Sources: SRC-CODE-04, SRC-CODE-06, SRC-CODE-07, SRC-CODE-08, SRC-CODE-11, SRC-CODE-12, SRC-UI.

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: FUN_APP_GENERIC_LOOKUP::ChangeSinceLastRefresh, FUN_APP_GENERIC_LOOKUP::Description, FUN_APP_GENERIC_LOOKUP::DisplaySequence, FUN_APP_GENERIC_LOOKUP::EnabledFlag, FUN_APP_GENERIC_LOOKUP::EndDateActive, FUN_APP_GENERIC_LOOKUP::LookupCode, FUN_APP_GENERIC_LOOKUP::LookupType, FUN_APP_GENERIC_LOOKUP::Meaning, FUN_APP_GENERIC_LOOKUP::ModuleKey, FUN_APP_GENERIC_LOOKUP::ModuleType, FUN_APP_GENERIC_LOOKUP::SetCode, FUN_APP_GENERIC_LOOKUP::StartDateActive, FUN_APP_GENERIC_LOOKUP::Tag, FUN_APP_GENERIC_LOOKUP::ViewApplicationId -->
<!-- fscr-update-fields: FUN_APP_GENERIC_LOOKUP::Description, FUN_APP_GENERIC_LOOKUP::DisplaySequence, FUN_APP_GENERIC_LOOKUP::EnabledFlag, FUN_APP_GENERIC_LOOKUP::EndDateActive, FUN_APP_GENERIC_LOOKUP::Meaning, FUN_APP_GENERIC_LOOKUP::StartDateActive, FUN_APP_GENERIC_LOOKUP::Tag -->

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CPC_INPUT | step | 1 | validate_input | success->CPC_DEP | none | stop | Validate captured normalized workbook records without reopening input during Task Hook |
