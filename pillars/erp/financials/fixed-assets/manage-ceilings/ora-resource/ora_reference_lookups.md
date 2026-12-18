# Reference Lookups

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
| --- | --- | --- | --- | --- | --- | --- | --- |
| resolve_ceiling_fsm_contract | Before package planning | Exact task, selected target and current export artifacts | shared.setup-export.task-level-export for FA_MANAGE_CEILING; template and data export modes | Completion, FileContent, ZIP members, exact ordered headers, XML task/target/release/types and node paths | Apply Import Contract below; process creation uses its routed approval checks | Verified current package contract | Stop on a failed/incomplete export, unsafe archive or identity/header mismatch |
| resolve_ceiling_identity | Create/update comparison and post-import verification | Exact ceiling name and verified SetCode | Same-task same-target complete data export through shared.setup-export.task-level-export | Complete parent and child scope, process, target, completion, filters and hash; no generated IDs | Apply Existing Ceiling Retrieval below | Exact current definition and owned amounts, scoped confirmed absence, or field-level differences | Stop on incomplete scope, ambiguity, duplicate keys or orphan rows |
| resolve_ceiling_set | Before identity matching | Exact supplied business set name or the create default from Defaulting Rules; preserve selected update set | Through core.fusion-api.rest-api-client BOSS route: GET /api/boss/data/objects/ora/commonAppsInfra/objects/v1/setIdSets with $filter=setName='{{escapedReferenceDataSetName}}', $limit=25 and paged $offset | items, setName, setCode, hasMore when present and raw page counts | Apply Reference Data Set below after complete retrieval | Verified business name and exact returned SetCode for parent and child references; generated SetId remains internal | Zero exact matches means invalid only after complete retrieval. Conflicting or blank codes are mapping gaps. Failed/incomplete retrieval is unverified; never substitute another set |
| resolve_ceiling_currency | Before create readiness | Supplied monetary CurrencyCode | Through core.fusion-api.rest-api-client: GET /fscmRestApi/resources/11.13.18.05/currenciesLOV with finder=CurrencyCodeAllRowsFinder;CurrencyCode={{currencyCode}}, onlyData=true, limit=25 and paged offset | CurrencyCode, CurrencyFlag, EnabledFlag, items, hasMore and page counts | Complete retrieval; exactly one exact CurrencyCode with CurrencyFlag=Y and EnabledFlag=Y, matching the source monetary-currency validator | Verified eligible currency code, preserved exactly | Zero or ineligible match blocks creation; duplicates, missing flags, schema drift or failed retrieval remain unverified; no fallback currency |
| resolve_ceiling_type | Before create readiness or default acceptance | Business Cost or Expense selection | core.fusion-api.apps-common.lookups for exact lookup type FA_CEIL_TYPE; use its declared read-only view discovery and returned lookup-code collection | Exact lookup type and returned code, Meaning, EnabledFlag, StartDateActive, EndDateActive, paging completeness | Apply Ceiling Type below; no inferred code from display text | Verified serialized Cost or Expense value | Stop if the exact supported code is absent, disabled, inactive or ambiguous; auth failures are not absence |
| resolve_ceiling_dff | Before input completion and comparison for applicable fields | Amount scope, context, supplied business labels and exact parent/date/year identity | core.fusion-api.apps-common.descriptive-flexfields -> shared.setup-export.task-level-export for FA_MANAGE_FIXED_ASSETS_DESCRIPTIVE_FLEXFILEDS data | ApplicationId, DescriptiveFlexfieldCode, scoped contexts, enabled global/context segments, RequiredFlag, ColumnName, Prompt, ValueSetCode and current template headers | Apply Additional Information below; detail application 140 / FA_CEILINGS | Scoped validated field map and values, NO_CONFIGURED_DFF, missing business input, or a precise mapping blocker | Never infer header ownership or clear behavior. Supplied header information or unqualified mutations remain blocked; missing required detail values return input pending |

## Reference Data Set

Use the same exact-name validation contract as Manage Prorate Conventions.
Escape embedded apostrophes by doubling them; pass raw query parameters to the
core BOSS client for one URL encoding. Start at offset zero. If hasMore is
true, advance by the raw item count; if it is absent, continue after each full
25-item page until a short page. Stop on malformed indicators, a repeated page
or a non-increasing offset. An incomplete response never proves absence.

After complete paging, retain exact case-sensitive setName matches. One or
more matches establish name validity only when every matching row has a
nonblank string setCode and all codes are identical. Use that returned code
unchanged for the parent SetCode and each child's qualified set reference.
Never derive a code from the name or use a numeric set identifier. Show the
business name in the preview; reuse the same response for name and code
validation. A create default does not waive this lookup or task privileges.

Use the configured target and core client/authentication safeguards. Bind
sanitized evidence to the target, selector, read time, match count and paging
completion. A 401/403, transport error or incomplete response is a technical
failure, not an invalid set. This route does not create or reassign sets.

## Existing Ceiling Retrieval

Use a completed unfiltered FA_MANAGE_CEILING data export through the shared
exporter, with the selected project, Financials / Fixed Assets and exact target.
Require FileContent, metadata and both expected CSVs, current ordered headers,
successful process status and complete accessible task scope. Record the
process, target, filters, read time, hash and row counts. A template, failed
export or partial/filtered export cannot establish absence.

Index ORA_FA_CEILING_TYPE.csv by exact CeilingName and SetCode. Join FA_CEILING.csv
by both qualified parent references. Index each parent's amounts by parsed
StartDate and YearOfLife; preserve null year distinctly from integer zero.
Reject duplicate parent/detail keys, orphan children and ambiguous ownership.
Parse exported dates using their actual explicit format, never a locale guess.
Compare amounts as exact decimals, years as integers or null, and business
strings exactly. Preserve original text for unchanged fields when packaging.

Zero exact parent matches in a complete export establish absence only within
the accessible task scope. A unique parent yields its exact fields and complete
owned schedule. For create, conflicting existing values block overwrite. An
exact match for the entire requested effect is no change. For update, absence
blocks preparation; compare changes with retained rows and preserve unrelated
fields. Export identity does not itself prove whether an amount is in use;
amount/end-date changes remain blocked under Design Enforcement until a usage
verification contract is authored. Never treat this identity resolver as that check.

The parent workflow obtains a fresh completed export after terminal import
success, repeats exact matching, and verifies every approved field, row count,
amount, date, year and scoped additional-information value. A pre-import export
or accepted import job is not verification.

## Ceiling Type

The reviewed ceiling validation source uses DEPRN EXPENSE CEILING for Expense
and RECOVERABLE COST CEILING for Cost. Require these exact codes in the current
FA_CEIL_TYPE lookup through the core lookup workflow. Complete code paging,
require EnabledFlag=Y and applicable active dates, and reject conflicting
matches. Retain returned codes unchanged and show business labels in previews.
Do not enable or modify lookup definitions, permit ITC, or derive an executable
code solely from a display label. A failed or unauthorized lookup stays blocked.

## Import Contract

| Situation | What Happens |
|---|---|
| Template/data intake | Require completed exact-task exports from the selected target, valid FileContent ZIP and ASM_SETUP_CSV_METADATA.xml. Expected entities are ORA_FA_CEILING_TYPE.csv and FA_CEILING.csv. Preserve actual ordered headers, parent references and XML metadata unchanged. |
| Metadata mapping | Parent node is /CeilingTypeVO/CeilingTypeVORow and child is /CeilingTypeVO/CeilingTypeVORow/Ceiling/CeilingVORow. Read exact ObjectShortName from metadata. Keep manifest businessObject empty for FSM; never infer a REST business object. |
| Current-state scope | Apply Existing Ceiling Retrieval; retain target, time, filters, completeness and artifact provenance. Template-only or incomplete exports cannot prove absence. |
| Freshness | Reuse within unchanged target/request preparation where the owning workflow permits it. Changed target/context invalidates affected evidence. Post-import verification needs a fresh completed export, not a pre-import snapshot. |
| Schema fidelity | Parent has 21 observed headers; child 22 including qualified parent references, with 41 metadata-defined attributes overall. These counts are drift checks, not a manually maintained replacement header list. |

## CSV Field Mapping

Use the actual template's ordered headers. The parent has 21 columns and the
amount file has 22, including two parent-reference columns. XML attribute order
is not CSV header order. The full 43-column authoring inventory is retained in
project evidence; it is not a separate user-input form.

| File | CSV Field | Business Value or Mapping |
|---|---|---|
| ORA_FA_CEILING_TYPE.csv | CeilingName | Ceiling name |
| ORA_FA_CEILING_TYPE.csv | SetCode | Verified reference data set code |
| ORA_FA_CEILING_TYPE.csv | CeilingType | Verified Cost or Expense package value |
| ORA_FA_CEILING_TYPE.csv | CurrencyCode | Verified currency code |
| ORA_FA_CEILING_TYPE.csv | Description | Supplied description or validated create proposal from Defaulting Rules; preserve verified existing text when omitted on update |
| FA_CEILING.csv | ORA_FA_CEILING_TYPE.CeilingName | Exact owning parent CeilingName |
| FA_CEILING.csv | ORA_FA_CEILING_TYPE.SetCode | Exact owning parent SetCode |
| FA_CEILING.csv | StartDate | From date placed in service |
| FA_CEILING.csv | YearOfLife | Required integer for Expense; a true empty CSV field for omitted Cost year, following the nullable service attribute and conditional Expense validator; never insert a sentinel |
| FA_CEILING.csv | EndDate | To date placed in service, when supplied |
| FA_CEILING.csv | Limit | Ceiling amount in currency units |
| Both files | Attribute1 through Attribute15 | Individually mapped applicable additional-information segments; preserve each exact column |
| Both files | AttributeCategoryCode | Resolved applicable additional-information context |

Reject a conflicting supplied child reference; do not reparent an amount row.
Do not add generated IDs or columns from a database table to the template.
Field validity belongs to Input Validation and blank/default handling to
Defaulting Rules.

## Additional Information

Use scoped current flexfield definitions before asking for required values or
mapping them into CSV columns. The detail flexfield is FA_CEILINGS. Header
Attribute columns alone do not establish an exposed header flexfield. Resolve
business labels, applicability, requiredness, contexts and value sets, then use
Input Conversation to collect missing values. Keep each amount row's scope.

For an unchanged preparation batch, obtain one complete current target DFF data
export through the core DFF workflow and reuse it across its ceilings. Validate
the task, target, completion, members and headers before consuming definitions.
Scope FND_APP_DESCRIPTIVE_FLEXFIELD.csv and its qualified child references to
ApplicationId 140 and DescriptiveFlexfieldCode FA_CEILINGS. Apply the parent's
Shared Fixed Assets DFF Rules, including NO_CONFIGURED_DFF for a complete
unconfigured scope and unresolved for inconsistent/ambiguous definitions.

For a verified scope with no configuration rows, return NO_CONFIGURED_DFF
and continue even when the request supplies additional information such as
Ceiling info. Omit the unconfigured field and its supplied value from
user-facing previews and results; retain it as unapplied input only in internal
evidence. Leave new amount-row DFF fields blank; do not infer an Attribute
column, create a segment, or report that the value was saved. Preserve existing
DFF values on updates. A DFF-only request with this outcome has no supported
change to submit; report no supported change without displaying the unconfigured
fields or their supplied values. A missing requested
field in a configured scope, incomplete exports and inconsistent definitions
remain blockers.

Read enabled globals from ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_GLOBAL_SEGMENT.csv.
Resolve a supplied context by exact enabled ContextCode or a unique enabled
Name from ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.csv; read only its enabled
rows from ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_SEGMENT.csv. Blank context does not
waive required globals. Require each applicable RequiredFlag=Y value, including
hidden required segments. Validate supplied optional values too. Delegate
ValueSetCode definition/member checks to Manage Fixed Assets Flexfield Value Sets
through its declared shared/core route. Use its supported Format Only,
Independent and Dependent validation contracts; unsupported membership types
remain unverified. With no ValueSetCode, validate the supported column contract.
Do not create definitions or values. Missing required business values return input
pending, while unknown metadata remains a technical blocker.

Map a unique current segment by its business Prompt/Name to ColumnName, and
map ATTRIBUTE1 through ATTRIBUTE15 only to their corresponding current detail
Attribute1 through Attribute15 headers. Resolve context to AttributeCategoryCode.
Reject unsupported storage types, absent headers, duplicate mappings and values
assigned to the wrong parent/date/year. Preserve provided scope; never copy
values among amount rows without explicit common-value scope.

New parent Attribute columns remain blank when no supported header information
is requested. Their presence does not create required header prompts. Supplied
header information needs an independently verified header ownership/mapping
contract and stops preparation until that evidence exists. On update, preserve
unchanged parent and detail additional information exactly. Explicit DFF clears
or changes with unqualified mutation semantics remain blocked by Design
Enforcement; the ordinary create/detail mapping does not waive that boundary.

## Execution Boundaries

Defined lookup mechanics permit their routed checks, not a predeclared success.
Resolve live target values and prerequisites before package preparation. Do not
treat a failed lookup as proof that a reference is missing. Public currency
REST guidance was available in 26C; the exact 26D page was inaccessible during
review. Validate the returned schema and stop on drift. The 26D common lookup
API and reviewed task source establish the remaining lookup contracts; live
import success still requires terminal status and fresh reconciliation.

The extract-only ceiling business view does not establish a writable API.
External requests use the selected parent/core route and its prerequisites.
Persist exports under the project exports folder. Never use SQL, browser edits
or an undeclared endpoint as a fallback.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CEIL.RESOLVE_REFERENCES | decision | 20 | reference_lookup | verified->CEIL.APPLY_DEFAULTS;blocked->CEIL.HANDLE_REFERENCES;missing_input->CEIL.HANDLE_REFERENCES | CEIL.VALIDATE_INPUT | stop | Evaluate the applicable named lookup definitions. Verified NO_CONFIGURED_DFF resolves the DFF check even with supplied values; retain them as unapplied only in internal evidence and omit them from user-facing previews and results. Any incomplete contract prevents verified; do not execute TBD mechanics. |
