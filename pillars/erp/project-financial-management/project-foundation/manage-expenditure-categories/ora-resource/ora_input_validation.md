# Input Validation

Sources and confidence are recorded in ora_reference_lookups.md, Source Provenance.
The inherited design and September import narrative are historical reports,
not independently verified execution evidence in this package.

## Execution Scope

This is an assisted rule contract, not an automatic business-data validator.
Evaluate the Field Validation table before reference resolution. A complete
registry means its rules can be evaluated; it does not establish target readiness
or fresh UI/import parity. Unsupported requests take the invalid transition to
EXPCAT.RETURN_ISSUES with the operation and reason; never discard the unsupported
part and submit a reduced request. Mixed requests remain blocked as a whole.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Category identity | Expenditure Category Name | Reject missing or blank name | Obtain the nonblank name; on update it must identify the existing category and remain unchanged | Create or update | |
| Effective start | From Date or current business date on create | Allow omitted create input through initial validation; require a valid effective date after EXPCAT.APPLY_DEFAULTS | Apply the From Date resolution contract; explicitly serialize the resolved date rather than relying on FSM defaulting | Create or explicit start-date update | |
| Extension | Optional business DFF field names/prompts and literal values; exact context where applicable | No DFF request: no new metadata gate. Unresolved requested extension blocks the whole affected create/update, never just its DFF cells | Resolve existing fields from the declared Foundation metadata and value-set service handoff; no customer column knowledge required | DFF requested only | resolve_expenditure_category_dff |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Name shape | Require nonblank value, maximum 240 characters; no invented technical identifier | Supplied name | |
| Description length | Maximum 2000 characters; never silently truncate | Supplied description | |
| Date shape | Require real calendar dates; normalize supplied unambiguous dates to YYYY/MM/DD; this representation is reported in the historical create and description-only update narrative, not fresh acceptance evidence | Supplied dates | |
| Presence distinction | Distinguish omit, set and explicit clear; set requires a supplied value, and clear is accepted only for optional fields. Empty input alone is ambiguous. From Date is required and cannot be cleared. See ora_defaulting_rules.md for omitted values | Input normalization | |
| Description serialization | Keep the Description column in the full native header. Serialize validated text literally; serialize explicit clear intent as an empty CSV cell, not a guessed null sentinel. Omitted user input uses the resolved preservation value from ora_defaulting_rules.md; never drop the column to represent omission | Description on create/update | |
| Native input shape | Retain the complete target-native header; reject omitted columns and guessed null sentinels. Apply omission rules from ora_defaulting_rules.md | Native package preparation | |
| First create flow | Require explicit name; accept a valid supplied From Date or default an omitted From Date through EXPCAT.APPLY_DEFAULTS. Require a valid populated StartDateActive before ZIP preparation. Optional description and runtime-configured DFF values retain their mapping/readiness checks | User-requested normal and DFF create test scope; no automatic execution approval | |
| Repeated input identity | Reject duplicate ExpenditureCategoryName values within the requested input; do not silently merge duplicate rows or select last value | More than one requested row | |
| Native package structure | Preserve acquired metadata and exact member/header order; structure listed below | Every prepared package | |
| Translation member shape | Retain the acquired native translation member and its header. Apply translation policy from ora_design_enforcement.md | Current category-only flow | |
| Runtime DFF input | Accept business field names, labels or exact codes with set intent and a nonempty value, or clear intent without a value for an optional field. Existing value-only input remains valid as set. Resolve labels at runtime | DFF requested | resolve_expenditure_category_dff |
| DFF applicability | DFF input is optional. When no DFF value or explicit DFF change is requested, mark DFF-specific validation not applicable; blank unused template cells are not a request. This does not establish omission-preservation behavior for existing records | Every request | |
| Runtime DFF mapping shape | Resolve exact target/application/DFF/branch/context identity, enabled writable segment and storage column. Match the storage column to the acquired category header. Preserve the business label separately; customer-supplied conflicting columns block rather than override metadata | DFF requested | resolve_expenditure_category_dff |
| Runtime DFF constraints | Check length and exact independent membership; require complete acquired rule metadata and bound per-constraint applicability/comparison evidence through the reference contract. Return checks separately: verified applicable violation is invalid_value; missing applicability is constraints_unknown for the affected request. A blanket all-rules-checked boolean cannot replace evidence. Clear is optional-field-only; required values need supplied/preserved or independently resolved data | DFF requested | resolve_expenditure_category_dff |
| Runtime DFF conflicts | Reject ambiguous segment/context selection, conflicting values mapped to the same category attribute, and columns absent from the target-native template; never silently truncate, strip characters or discard requested values | DFF requested | |
| DFF context preservation | Global input does not select a context. Context-sensitive input requires one exact enabled context; update omission preserves the complete baseline context and all untouched DFF cells. Explicit clearing or changing an existing context remains unsupported until its preservation/serialization contract is established | DFF values or explicit context change | resolve_expenditure_category_dff |
| DFF missing-field disposition | Field not exported is not proof of nonexistence. Preserve the whole category request; clarify ambiguity or confirm scope/exclusions before offering additional-field configuration. Return a coordinator/router handoff, never create metadata or allocate columns in this task | No matching requested field | resolve_expenditure_category_dff |

## Durable Output Contract

The task output handoff contains sanitized local planning facts, not captured
Data Loader session material. The owning workflow persists these outputs through
the existing project services using the handoff in ora_error_handling.md.

| Output | Artifact Type | Filename | Required Content |
|---|---|---|---|
| setup_task_plan | configuration_blueprint | setup-task-plan.json | Task code, selected project, requested operation/scope, approved business decisions, prerequisites and outstanding blockers; a local proposal, not authority to change workflow sequence |
| setup_data_routing | configuration_blueprint | setup-data-routing.json | Same task/project, FSM route and catalog flag source, owning export/validator/loader skill IDs and safe artifact references; no reconstructed preview, approval or payload |
| validation_checkpoints | validation_result | validation-checkpoints.json | Same task/project, required checks, actual observed outcomes with time/provenance and evidence references, unchecked coverage and next action; never infer success from a receipt or ready registry |
| skill_run_record | skill_run | Unique run ID under state/runs | Fields conforming to schemas/skill-run.schema.json; safe input/output and artifact references, actual status/timestamps, token_usage and failure/recovery notes when applicable |
| token_usage_record | token_usage_record | Shared token-usage-log.md | Manifest-required fields and explicit estimate scope/method; same estimate and log reference in the skill-run record |

## Historical Native Contract

The inherited source reports these members for a release 11.13.27.01.0
template. Use this list as a historical comparison, and validate every runtime
package against the freshly acquired same-target native template:

```text
ASM_SETUP_CSV_METADATA.xml
PJF_EXPEND_CATEGORY.csv
PJF_EXPEND_CATEGORY_TRANSLATION.csv
```

Native headers, including order:

```text
PJF_EXPEND_CATEGORY.csv
ExpenditureCategoryName,Attribute1,Attribute10,Attribute11,Attribute12,Attribute13,Attribute14,Attribute15,Attribute2,Attribute3,Attribute4,Attribute5,Attribute6,Attribute7,Attribute8,Attribute9,AttributeCategory,Description,EndDateActive,StartDateActive

PJF_EXPEND_CATEGORY_TRANSLATION.csv
PJF_EXPEND_CATEGORY.ExpenditureCategoryName,Description,ExpenditureCategoryName,Language,SourceLang
```

Business fields map to ExpenditureCategoryName, Description, StartDateActive and EndDateActive. Translation rows link through the qualified parent-name column. Preserve original XML; do not fabricate a replacement. No operation/delete column or CSV null marker is established by these headers. The metadata's own null XML elements do not establish a CSV clearing sentinel.

## Observed Export and Scope Decision

The inspected full export contained 95 categories, all with unique nonblank
ExpenditureCategoryName values and populated StartDateActive. Dates used
YYYY/MM/DD; two end dates were populated. It contained 190 translation rows,
all linked to categories, with no duplicate category/language keys. All DFF
values were empty. These counts describe observed evidence, not runtime limits.

User decision: leave translation maintenance out of scope. The exported
translation member is retained as an unchanged template component only. A
header-only translation member was reportedly accepted in the historical create and
description-only update. This does not establish translation maintenance or
automatic translation behavior. If Fusion rejects a later package, stop and
report the requirement instead of adding language rows.

## Historical Reported Import Behavior

The inherited source reports that tests on release 11.13.27.01.0, 2026-09-27, used one synthetic
category, the complete native header, and a header-only translation member.
Create with a populated description and YYYY/MM/DD start date succeeded and
matched an independent export. A second import with only Description changed
to a quoted empty CSV cell succeeded; independent read-back showed the stored
description cleared. The other fields of that category and all 95 unrelated
category rows were unchanged. The total remained 96 after the update.

The historical narrative is not independently revalidated acceptance evidence.
Existing tests inform assisted preparation of supported set and replace requests;
UI behavior does not prove native import clearing semantics. Native existing To
Date update/clear and DFF clear are not established by those tests. No test
narrative establishes bulk atomicity or current target acceptance.

The native package has 20 category columns and one ExpenditureCategoryName;
it has no ID or old/new name pair. UI rename does not establish FSM rename.
To Date clear and optional DFF clear native representations are TBD. Resolve
clear intent, but block only the affected execution until the encoding is proved;
do not infer a blank cell or sentinel from Description behavior.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| EXPCAT.VALIDATE_INPUT | step | 1 | validate_input | valid->EXPCAT.RESOLVE_REFERENCES;invalid->EXPCAT.RETURN_ISSUES | none | stop | Check field intent, required identity and native input shape; reject From Date clear and invalid dates; defer omitted create From Date to defaulting |
