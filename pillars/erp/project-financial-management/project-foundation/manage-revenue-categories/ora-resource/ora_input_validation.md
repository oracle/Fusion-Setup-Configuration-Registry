# Revenue Category Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Context | project_context, target_environment, operation, intended use date | MISSING | Select active project, exact target/profile and create/update/validate intent | Every request | |
| Records | Exact LookupCode and per-field presence; new Meaning; at least one non-key update value or explicit clear_fields entry | MISSING | Obtain exact business inputs; validate requires intended_operation | Each requested row | |
| Spaced-code acknowledgment | Optional approved_spaced_codes list of unique exact strings, limited to requested codes containing spaces; no unrelated or space-free entries | Omitted means no retained-code acknowledgment supplied | Validate list shape and exact membership; design enforcement owns whether a user decision is required | When supplied | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Contract | Accept only operation create, update or validate; intended_operation create or update for validate; accepted record keys are LookupCode, Meaning, Description, EnabledFlag, StartDateActive, EndDateActive, DisplaySequence, Tag and clear_fields; reject unknown keys and duplicate code requests | Intake | |
| Code | Nonblank exact string, at most 30 characters; reject control characters; preserve case and supplied characters without silent trimming or uppercase conversion; design enforcement owns the spaces decision | Every row | |
| Meaning | Nonblank string at most 80 characters; mandatory for create; retain omitted-versus-supplied presence on update | Supplied or new | |
| Description | String at most 240 characters when nonnull; reject null/blank unless null is paired with explicit clear_fields intent | Supplied | |
| EnabledFlag | Exact Y or N when nonnull and nonblank; no boolean/coercion; reject null or blank; EnabledFlag cannot be cleared | Supplied | |
| Dates | ISO YYYY-MM-DD when nonnull and nonblank; preserve omission; accept null only with explicit clear_fields intent; reject blank text | Supplied | |
| DisplaySequence | Integer value fitting 18 decimal digits when nonnull and nonblank; reject bool, numeric strings, fractions, overflow and lossy conversion; for a fraction ask for a positive whole number such as 10 or 20 and wait, never round; preserve omission; accept null only with explicit clear_fields intent; reject blank text; supplied negative-integer policy belongs to design enforcement | Supplied | |
| Tag | String at most 150 characters when nonnull; preserve exact nonblank content without trimming, splitting, case conversion or coercion; accept null only with explicit clear_fields intent | Supplied | |
| Whole batch | Apply the input contract to every row before any preparation; retain every validation issue | Every request | |

Business decisions use ora_design_enforcement.md. Facts needed by those rules
are resolved only by ora_reference_lookups.md; input validation does not decide
code conflicts, label uniqueness, provenance, merged date order or clear policy.

Per-record clear_fields is a list of unique exact optional field names:
Description, Tag, StartDateActive, EndDateActive, DisplaySequence. Nonempty lists
require update intent. Listed fields may be absent or null, never a simultaneous
value. Reject unmarked null/empty/whitespace values before lookup or packaging;
never infer clear intent from sparse intake. Meaning and EnabledFlag cannot clear.

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Input representation cannot distinguish omission from a supplied value or explicit clear | MISSING | Obtain unambiguous per-field presence before evaluating the request | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| REVCAT.INPUT | step | 10 | validate_input | valid->REVCAT.DEFAULTS;issues->REVCAT.ISSUES | none | stop | Validate exact intent, supported fields and per-field presence for whole batch |
