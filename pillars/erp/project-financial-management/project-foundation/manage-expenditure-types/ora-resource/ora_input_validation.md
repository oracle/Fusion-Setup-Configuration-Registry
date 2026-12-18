# Expenditure Type Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Operation and target | operation=create, exact target/project/task and requested preparation or execution intent | Return missing fields without a preview | Supply the intended sandbox and new-name creates | Every create preparation | |
| Parent identity and dates | ExpenditureTypeName and explicit StartDateActive | Block preparation | Supply a nonblank name and real calendar date | Every create | |
| Parent references | ExpenditureCategoryName, RevenueCategoryCode, UnitOfMeasureCode or UnitOfMeasure meaning | Block affected reference resolution | Select existing target references; no prerequisite creation | Every create | resolve_expenditure_type_references |
| Class and set | One or more distinct class codes/names and one or more distinct SetCode/SetName selections per parent; optional class dates | Block preparation | Supply class and existing set selections for each parent | Every create | resolve_expenditure_type_references |
| Tax rows | When supplied, business unit name and output tax classification code for each row | Block incomplete input | Supply both exact values and the parent identity; Fusion business layer validates eligibility | Supplied tax rows | |
| Current native evidence | Completed same-target/task template and authoritative current-state export receipts with package hashes and the proposed name in their exact covered scope | Block package preview | Use the owning export workflow; a template alone proves no name absence | Every create | inspect_expenditure_type_native_evidence |
| Existing row and changes | operation=update, exact target/project/task, exact existing ExpenditureTypeName and one or more explicit allowed field edits. Identify class by code, set by current code, and tax row by business unit and current tax code | Block preparation | Resolve the type and children from complete current native evidence | Every update | inspect_expenditure_type_update_evidence |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Supported surface | Accept absent-key creates with base attributes and one or more class and set children and optional business-unit/tax-code pairs per parent. Accept explicit field updates on one existing type under the update rules below. Reject rename, physical deletion, implicit upsert, adding/removing class or tax rows during update, supplied translation/DFF fields, unknown attributes and caller-provided internal IDs | Every request | |
| Name and description | Require a nonblank name of at most 240 characters and Description of at most 2000; preserve exact text/case and never truncate | Every create | |
| Flags | Accept Y/N or explicit Yes/No normalization. Allow omitted flags for the documented defaults; reject supplied blank/null or other values | CostRateFlag or ProceedsFlag supplied | |
| Required presence | Reject omitted, blank or explicit null name, target, category, revenue, UOM and parent start. Do not demand optional flags before their default node | Every create | |
| Calendar dates | Accept real ISO YYYY-MM-DD values. A supplied parent end cannot precede its start. Reject explicit null/blank starts; optional class start omission is resolved by the default node | Dates supplied | |
| Optional new values | Omitted/blank Description and parent end remain unset for a new row; a nonblank end must be a valid date. Reject explicit null for required fields and flags. No update clearing semantics are inferred | Every create | |
| Child keys | Reject duplicate/empty class, set or business-unit/tax pairs before packaging; child parent-name keys must equal the new parent's exact name. Preserve separate parent hierarchies | Every create | |
| Update field allowlist | Update parent Description, StartDateActive, EndDateActive or ProceedsFlag, class StartDateActive or EndDateActive, or the existing business unit's OutputTaxClassificationCode. Preserve omitted values. Require nonblank supplied text, dates and flags until native clearing semantics are verified | Every update | |
| Set code replacement | Hold any different old/new set code pair. FSM resolves the set code as part of assignment identity and omitting the old row does not remove it. An unchanged code has no effect | Assigned-set update | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ETYPE.INPUT | step | 10 | validate_input | valid->ETYPE.NATIVE;update_valid->ETYPE.UPDATE_NATIVE;invalid->ETYPE.ISSUES | none | stop | Select explicit create or update; reject held operations and validate shape before lookups |
