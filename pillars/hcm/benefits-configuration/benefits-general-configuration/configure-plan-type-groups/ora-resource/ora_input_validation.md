# Configure Plan Type Groups Input Validation

Source: developer-selected HDL object, child scope and update-only translations contract. Generic schema checks
belong exclusively to core.data-loader and its current target metadata.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Request scope | Target environment, requested operation, project/task context and source data | Stop before preparation | Obtain missing request context through the routed workflow | Every implementation run | |
| Exact loader mapping | HDL; benefitsPlanTypeGroupings; BEN_MANAGE_PLAN_GROUPING | Block mismatched or ambiguous routing | Use the declared core.data-loader registration; do not infer a discriminator from the object spelling | Every request | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Metadata authority | Delegate required attributes, headers, types, lengths, enumerations, keys, supported operations, date formats, effectiveOf controls and parent/child relationships to core.data-loader's current per-section metadata; maintain no task-local schema or generic schema-check nodes | Root and every child/descendant section | |
| Translation operation restriction | benefitsPlanTypeGroupings.translations supports Update only. Reject explicit Create, Insert, POST, Delete, DELETE or any other intent permitting creation or deletion, including upsert, before applying defaults. Check requested child intent and supplied row controls independently; a supplied PATCH must not conceal a Create or Delete request | Every supplied translations row, including rows in a mixed-operation load | |
| Translation action contract | Accept a supplied RestAction only when it is exactly PATCH; omitted, null or blank values are filled by ora_defaulting_rules.md after the operation restriction passes. Reject any conflicting nonblank action rather than replacing it with PATCH. Require exact RestAction=PATCH in the prepared source and final DAT | Every supplied translations row | |
| Translation scope isolation | Evaluate translations independently from the parent operation; do not inherit root Create/Delete intent into translations or treat a root operation as proof that a translation exists. Keep existing-record keys and parent relationships subject to Data Loader metadata; do not invent keys, synthesize translations or fall back to creation if an update target is absent | Every supplied translations row | |
| Complete child scope | Ask core.data-loader to discover the entire registered hierarchy recursively, including translations and every other child it exposes; do not restrict discovery to named translations or invent a static child list. Preserve supplied child rows, parent association and metadata-defined order; missing or ambiguous child metadata blocks the affected load | Source preparation and validation | |
| LanguageName evidence | Require the named resolver for each supplied translation value; do not replace names with codes | translations.LanguageName supplied | validate_translation_language_name |
| SourceLanguageName evidence | Require the named resolver independently of LanguageName | translations.SourceLanguageName supplied | validate_translation_source_language_name |
| Bulk errors | Return safe section, row and field identifiers with errors; do not silently drop failed rows or child sections | Bulk input | |

The translation operation restriction is task-specific and is not delegated
away by generic metadata validation. Reject a prohibited child operation before
defaulting so the original intent is not erased. A load containing a rejected
translation is blocked; do not silently drop the child and load the remaining
rows. With no translations rows, record this child check as not applicable and
continue; this restriction does not change supported root or other child operations.

Boolean conversion is owned by design enforcement; RestAction and UsageCode defaulting are
owned by defaulting rules. Apply both during preparation before Data Loader's
normal source validation. During the Task Hook, inspect captured records only.
If a correction changes already captured values, cancel and prepare a new
session for metadata validation and preview; never approve a stale capture.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BEN_PTG.SCOPE | step | 5 | validate_input | valid->BEN_PTG.TRANSLATION_OPERATION;invalid->BEN_PTG.HANDLE_ERROR | none | stop | Confirm request context and exact task/object/HDL mapping; defer generic field and hierarchy schema checks to core.data-loader metadata |
| BEN_PTG.TRANSLATION_OPERATION | step | 7 | validate_input | valid->BEN_PTG.BOOLEANS;invalid->BEN_PTG.HANDLE_ERROR | BEN_PTG.SCOPE | stop | Validate every translations row against the update-only operation and action contract before defaults; reject Create/Delete intent even with PATCH, creation-capable upsert and conflicting nonblank RestAction; absent translations are not applicable; never silently drop invalid child rows |
