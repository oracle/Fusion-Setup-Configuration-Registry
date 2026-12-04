# Manage Bonus Rules: Reference Lookups

## Lookup Operations

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_bonus_fsm_contract | Create/package validation | Selected task and target | Current template/spec through shared.setup-export.task-level-export | Headers, types, metadata, task, target, release and completion | Apply Import Contract below | Verified creation package mappings | Stop on a missing or conflicting contract |
| resolve_bonus_rule_identity | Create/compare and post-import verification | Exact rule name and verified set code | Same-target FA_MANAGE_BONUS_RULE data export through shared.setup-export.task-level-export | Complete rule and rate rows with provenance | Apply Existing Rule Retrieval below | Exact current definition or confirmed absence | Stop on incomplete retrieval or ambiguous keys |
| resolve_bonus_dff_segments | Create/package validation; comparison with supplied values | Rule/rate scope and supplied additional information | Same-target DFF definition export through core.fusion-api.apps-common.descriptive-flexfields | Current context, segment, requiredness and value-set definitions | Apply Additional Information below | Scoped field map, validated values and missing-input list | Missing business values return input pending; invalid values or unresolved metadata prevent readiness |

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| validate_reference_data_set_name | Before identity lookup | Supplied or defaulted business set name | Through core.fusion-api.rest-api-client: GET /api/boss/data/objects/ora/commonAppsInfra/objects/v1/setIdSets | items, setName, setCode, hasMore and page counts | Apply Reference Data Set below | Verified name and exact returned code | No exact match means invalid only after complete retrieval; blank or conflicting codes block mapping |
| resolve_bonus_period_references | Period rules | Exact calendar and period names, selected target | Read-only delegation to Manage Asset Calendars; feature read through core.fusion-api.rest-api-client | Feature status, calendar, periods per year, fiscal-year name and complete period/date rows | Apply Period References below | Period reference result: verified or blocked for the selected Period request; not applicable for Year | Stop on missing, ambiguous, disabled or incomplete evidence |

## Reference Data Set

Filter by exact setName with $limit=25 and paged $offset. Escape apostrophes
and let the core client encode the query. Complete paging before deciding the
result. Retain exact case-sensitive name matches only. Each must have a
nonblank string code and all must yield one distinct code. Reuse this response
for name validation and code mapping. Use the code for both parent and rate
references; show the business name to the customer. Never substitute a numeric
identifier or choose another set after a lookup failure.

## Existing Rule Retrieval

Use the shared exporter for FA_MANAGE_BONUS_RULE, Financials / Fixed Assets,
the selected project and target, with --data. Its process-creation approval
belongs to the parent workflow. A reference lookup does not itself approve an
export. Store downloaded exports under the project's exports folder.

Require successful completion, FileContent, a valid ZIP, both expected CSVs,
correct headers, and complete unfiltered scope. Record target, request mode,
filters, process, status, hash and row counts. Match BonusRule and SetCode
exactly in FA_BONUS_RULE.csv; join ORA_FA_BONUS_RATE.csv using both qualified
parent references. Index Year rates by StartYear; include StartPeriod only when
present in the target schema. Duplicate keys or orphan rates block comparison.

A complete unfiltered data export with zero parent and zero rate rows proves
absence within the task scope accessible to the exporter. It supports first
creation using the current template and maintained mappings; no donor record
is required. A template-only, filtered, incomplete or failed export cannot
prove absence. Do not claim environment-wide absence.

Reuse evidence within an unchanged preparation batch. After import, the parent
obtains a fresh completed export and compares the exact approved definition
and schedule; a pre-import snapshot cannot prove the result.

| Current result | Classification |
|---|---|
| Exact parent absent after complete retrieval | New-rule candidate for a create request |
| Definition and all requested rate details match | No change; no import package |
| Parent matches and requested new rate rows are absent | Existing rule differs; no rate addition in the current scope |
| Existing values differ | Field-level differences for Design Enforcement |
| Evidence is incomplete or ambiguous | Unverified; no change classification |

## Import Contract

Use the current same-task, same-target template as the column contract.
Preserve every returned header, its order, encoding, CSV quoting and trailing
blanks; do not hardcode column counts or add columns from another environment. Retain
ASM_SETUP_CSV_METADATA.xml unchanged. Identify parent and child by their XML
paths and qualified references; do not assume a fixed NodeSequence. Bind each
artifact to its own process and hash. Add no audit, version or identifier
columns. Include only approved rows and required parent context.

For an ordinary year-rate request, require the name, set, description,
one-time flag, qualified parent references, starting year, ending-year field
and bonus-rate field. Use only supplied values and applicable documented
defaults; leave optional template fields empty.

Calculation basis, rate type, calendar, recapture years and period fields
are conditional on the target exposing them and the selected operation needing
them. An omitted option whose column is absent is not a missing input or a
package blocker. Do not synthesize its column or claim that its default was
written. If the user explicitly requests Change in cost, Period or another
value that the target cannot represent, report that specific unsupported
selection instead of silently dropping it. This does not block an independent
ordinary year-rate request.

Apply the following mappings only when their corresponding column exists:

| Business choice | Package value |
|---|---|
| One-Time No / Yes | NO / YES |
| Basis used by depreciation method | DEPRECIABLE BASIS |
| Change in cost | CHANGE IN COST |
| Year / Period | YEAR / PERIOD |
| Starting period for Year | -1 |

These mappings are reusable on compatible targets, including empty targets.
The template supplies structure; Input Validation owns field types and limits,
and Defaulting Rules owns proposed values. Use the rate representation defined in Input Validation for both packaging
and comparison with exported values.

## Period References

Run this resolver only for an explicitly selected Period rule. Return not
applicable for Year; do not request a calendar, periods or feature proof for it.
For Period, these are required references, not optional fields to default.


Reuse the read-only exact-calendar and fiscal-year verification contracts in
Manage Asset Calendars. Obtain the exact calendar, linked fiscal year,
number of periods per fiscal year, and complete period rows. Follow that
skill's governed complete-export fallback when required; no alternate SQL or
browser lookup.

Each requested period must match exactly once in that calendar. Its start
date must fall in one matching fiscal-year date row. The service calculates
period counters from the fiscal year, periods per year and period number;
do not request or add counters to the CSV. Keep separate parent context for
each calendar.

The documented feature collection is GET
/fscmRestApi/resources/11.13.18.05/features through the core REST client. Use
finder PrimaryKey;FeatureCode=selectedCode, request FeatureCode, EnabledFlag
and ObsoleteFlag, and complete limit/offset paging. Require one exact match
and EnabledFlag Y; absence, unknown flags or conflicting rows do not prove
availability. The service's period-processing codes are
ORA_ENHANCEMENT_TO_ASSET_BONUS_DEPRECIATION and
ORA_FA_BONUS_DEPRECIATION_CALCULATION_BASIS_FOR_JAPAN. At least one must be enabled for the service's period processing.
This alone does not prove that every calculation-basis choice is available.
If the selected Period/calculation combination cannot be established from the
maintained task contract and target result, return a blocked Period result
with the missing applicability evidence. Do not change the supplied selection
or block an independent Year request because of that Period limitation.

## Additional Information

Apply [Shared Fixed Assets DFF Rules](../../SKILL.md#shared-fixed-assets-dff-rules)
before the definition checks below; `NO_CONFIGURED_DFF` is a resolved outcome.

Obtain one completed same-target
FA_MANAGE_FIXED_ASSETS_DESCRIPTIVE_FLEXFILEDS data export per unchanged batch
through the DFF skill and shared exporter. Apply their catalog and approval
checks. Scope ApplicationId 140 separately to FA_BONUS_RULES and
FA_BONUS_RATES; business-data absence does not prove empty DFF configuration.
Keep the definition export separate from the Bonus Rules template. Reuse it
for clarification replies in the same unchanged batch; refresh when the target
or definition scope changes. A failed or incomplete export proves nothing
about required fields.

1. Read enabled globals from ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_GLOBAL_SEGMENT.csv.
2. Resolve a supplied context by one exact enabled ContextCode, otherwise one
   exact enabled Name in ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.csv.
3. Read enabled context segments from ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_SEGMENT.csv.
4. Apply RequiredFlag, including hidden required segments, and resolve supplied
   labels by unique Prompt, SegmentCode or ColumnName within the owning scope.
   Return absent required values in the missing-input list; reject disabled,
   unknown, conflicting or out-of-context assignments. Do not use ShortPrompt
   to infer a storage column. Blank context does not waive required globals.
   Context precision is 30 and
   each additional string precision is 150; configured limits may be tighter.
5. Delegate value-set checks to Manage Fixed Assets Flexfield Value Sets:
   With no ValueSetCode, validate the supported column contract. Format Only
   validates type, length, precision, scale and range rather than enumerated
   membership; Independent validates eligible
   membership; Dependent also validates the parent/value pair. Unsupported
   types, including Table membership in that workflow, block validation.
6. Map the resolved ColumnName to one matching current-template header,
   comparing case-insensitively and retaining the template's exact spelling
   (for example, ATTRIBUTE3 maps to Attribute3). Map the resolved context code
   to that member's AttributeCategoryCode. A required or supplied field without
   one supported header is a mapping gap; never add a column.
7. Write rule values only to FA_BONUS_RULE.csv and rate values only to their
   matching ORA_FA_BONUS_RATE.csv rows. Keep the parent identity, context and
   year/period range with every value. Preserve original input and documented
   conversions separately. Compare and fresh-verify values within this same
   ownership and context; never copy by column position across contexts.

For an immutable supplied ZIP, validate each parent and rate row against these
definitions without changing archive bytes. Missing or invalid values require
a corrected artifact through the parent's review flow.

Retain complete coverage, process, outcome, target, ZIP and batch identity as
project evidence. Do not create or modify a value set during this lookup.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BONUS.RESOLVE_REFERENCES | decision | 20 | reference_lookup | resolved->BONUS.CHECK_DEPENDENCIES;missing_business_values->BONUS.REQUEST_INPUT;unresolved->BONUS.HANDLE_ISSUES | BONUS.VALIDATE_INPUT | stop | Resolve the supplied or defaulted reference set first, then the task contract and exact parent/rate identity through their declared routes. Run DFF resolution for each new rule and its rate rows, package validation, and comparisons with supplied additional information. Run Period resolution only when applicable. Missing required DFF values on a new proposal use Input Conversation; immutable-package corrections and metadata failures use Error Handling. No undocumented external call. |
| BONUS.CLASSIFY_CHANGE | decision | 35 | evaluate_result | new_rule->BONUS.APPLY_DEFAULTS;matched->BONUS.DONE_MATCH;decision_required->BONUS.HANDLE_ISSUES | BONUS.CHECK_DEPENDENCIES | stop | Classify complete current definition and requested rate evidence using Existing Rule Retrieval. |
