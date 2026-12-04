# Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Task and operation | Exact enclosing task; view, validate, preview, set, create, update, clear or export | Classify intent; no change intent defaults to view | Keep an explicit incomplete change as incomplete | Every run | |
| Environment | One configured fusion_environment_context | Stop before external read | Resolve exactly one configured target through FSCR | Every external operation | |
| Desired method | ERROR, SPREAD_EVENLY, Report as exception, Spread evenly or an exact unique live localized meaning for those codes | Ask for the choice; never silently downgrade to view | Consultant supplies the decision | Set/update or their preview | resolve_zero_basis_method_codes |
| Explicit blank intent | Operation clear, preview-clear, or an explicit create with omitted/blank choice | Do not infer clear from an incomplete set/update | Show null stored value and ERROR runtime fallback in preview | Blank-value change | |
| Project context | One initialized project workspace | Resolve or initialize through the normal project workflow | Require active Run Book before Fusion mutation | Runtime persistence and mutation | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Choice shape | One string for a nonblank method; reject boolean, number, object, list and conflicting code/label inputs | Set/update or nonblank create | |
| Choice matching | Trim outer whitespace. Canonical codes require exact uppercase. English labels match case-insensitively; localized labels require one exact live Meaning for an allowed code. No partial/fuzzy matches, SQL or other lookup codes | Nonblank method supplied | resolve_zero_basis_method_codes |
| Presence semantics | Omitted choice on view is harmless. Omitted or blank/null choice on explicit set/update is incomplete, not a view or clear. Explicit create can default to null; clear deliberately uses JSON null and preserves the row | Every request | |
| Intent conflicts | Clear with a nonblank desired method is contradictory and requires clarification. Preview must identify set, create, update or clear; ask when the intended effect cannot be inferred. Explicit view/validate remains read-only even if a choice is included | Every request | |
| Fixed keys | ProfileOptionName=PJC_ALLOC_METH_BASIS_ZERO, ApplicationId=10036 and LevelName/LevelValue=SITE are derived constants; reject conflicting or blank/null supplied keys | Every request | |
| Body shape | Existing-row PATCH contains ProfileOptionValue only. Confirmed-absence POST contains LevelValue=SITE and ProfileOptionValue only. Reject definition, level, audit, DFF and unrelated child fields | Preview and mutation | |
| Unknown options | Reject caller URLs/raw bodies, undeclared fields and operation overrides; preview_operation may only be set, create, update or clear | Every request | |
| Forbidden actions | Refuse row removal, delete requests, upsert, other profile/level changes, uncertified import and multi-record mutations before submission | Every request | |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| One Site row exists | Satisfied | Preserve exact raw before-value, including null or unrecognized text; choose PATCH for requested update/clear | resolve_zero_basis_site_value |
| Site collection is empty and exact item returns 404 | Satisfied | Report absence; only set/create may prepare POST; update/clear stop | resolve_zero_basis_site_value |
| Collection and item disagree or cardinality exceeds one | Blocked | Stop and reconcile; no write | resolve_zero_basis_site_value |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJCZB.VALIDATE | step | 1 | validate_input | valid->PJCZB.DEFAULT_SCOPE;invalid->PJCZB.ERROR | none | stop | Validate input shape and intent before external calls; defer live-label resolution until READ_CODES |
