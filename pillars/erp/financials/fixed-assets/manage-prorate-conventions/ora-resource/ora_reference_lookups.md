# Manage Prorate Conventions: Reference Lookups

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| resolve_prorate_export_metadata | After Reference Data Set/Fiscal Year verification, before create/update preview | For every create request, use a fresh completed same-target FA_MANAGE_PRORATE_CONVENTION template/spec export from shared.setup-export.task-level-export without --data. Update preparation uses the declared same-task export route. | Exact task code and target | Exact CSV member names, headers/column order, encoding/BOM, audit-column presence, DFF columns, and metadata. Business values and serialization come from validated inputs and task rules, not existing export rows. | A header-only template is valid structural evidence for creation, even when the target already contains conventions. Wrong task/target, missing required structure, or an unresolved technical mapping remains a gap. Audit values use Audit-Field Defaults. |
| resolve_convention_info_mapping | Applicable DFF values require serialization or artifact comparison | Validated Convention Info field map from resolve_prorate_dff_segments and the current parent CSV contract | Map only metadata-confirmed enabled segments and the resolved context to actual supported import headers; technical keys do not bypass validation | Proven header mappings and reviewed values | Stop on unsupported, missing, conflicting, or ambiguous mappings; never guess Attribute1 |
| resolve_existing_prorate_parent | Before create or update defaulting, after SetCode and export metadata resolve | Requested operation, normalized Name, and BOSS `assetProrateConventionsView` through `core.fusion-api.rest-api-client` | Page `GET /api/boss/data/objects/ora/erpCore/fixedAssetsSetup/v1/assetProrateConventionsView` completely. Match BOSS prorateConventionName exactly to the requested Name; map it to FSM CSV ProrateConventionCode. Do not expect ProrateConventionCode in the BOSS response. Fetch setId as returned by BOSS, but do not map it or use it for parent matching or CSV values. Fetch depreciateWhenPlacedInServiceFlag as returned by BOSS, but do not map it, compare it, or use it for CSV values or defaults. Use the supplied business flag or Standard Defaults. Match by the exact convention name; for update, multiple matching parents remain ambiguous. For create, decide only whether the exact name exists; do not fetch or compare existing flags, dates, or other definition values. For update only, obtain and index parent-owned dates through resolve_existing_prorate_dates; do not assume the parent response embeds dates. | Parent name-match count and create candidate/name-conflict status; for update, exact parent row, Convention Info DFF values and indexed parent-owned detail inventory | For create, a complete BOSS no-data result is a create candidate. For update, no parent match is a target-not-found blocker. For create, any exact-name match returns name_exists and stops creation with Convention name already exists; ask only for a different Name. Never claim equivalence or silently convert create into update. One exact update match supplies that parent's current values except the business flag, which uses supplied input or Standard Defaults. Zero date-row matches for a proposed range identifies a new detail; one match supplies that detail state. Multiple parents, duplicate indexed ranges, or incomplete paging/ownership block preparation. |
| resolve_existing_prorate_convention | After defaults and selected-basis generation, before package readiness | Requested operation, resolved name check, completed proposed values, and generated rows; update also supplies existing parent-owned date rows | For create, reuse only the completed exact-name check: zero matches permits create readiness; any match is a name conflict. Do not compare an existing definition or claim equivalence for create. For update only, compare the completed business fields except Depreciate when placed in service, and every generated selected-basis date tuple. Exclude the returned BOSS Boolean from comparisons. Audit-field text is preservation evidence only. | Create readiness or name conflict; for update, matching rows, missing rows and differing values | For create, an existing name stops preparation and asks only for a different Name regardless of existing flags or dates. For update, zero matches is a target-not-found blocker; multiple parents or unclear date-row ownership block preparation. |
| resolve_existing_prorate_dates | Update only, before existing-date comparison and audit preservation | Exact requested Name, verified SetCode, confirmed target and current project | Acquire a fresh completed same-target populated FA_MANAGE_PRORATE_CONVENTION export through shared.setup-export.task-level-export with --data. Use the export directly; do not call BOSS for date rows because the parent endpoint does not return them. | Complete same-parent StartDate, EndDate, ProrateDate tuples, exact existing detail audit text, export freshness evidence and indexed ranges | Export matching and failure boundaries follow Existing-Date Retrieval below. No create request invokes this resolver. |

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_prorate_dff_segments | Create candidates, explicit updates, and existing-ZIP validation | Immutable batch identity, target, supplied/archive values, and exact existing-parent evidence for updates | One completed FA_MANAGE_FIXED_ASSETS_DESCRIPTIVE_FLEXFILEDS data export through core.fusion-api.apps-common.descriptive-flexfields; execute Convention DFF Resolution | Definition/process identity, application/DFF/context, enabled segments, requiredness, columns, and type/value-set contracts | Validate each convention independently against the shared batch definition | Per-convention required-field map, validated values, conversions, and evidence | Missing required input, invalid values, ambiguous mappings, or incomplete evidence blocks the applicable operation |
| resolve_prorate_fiscal_year_range | Accepted create/update selector, inquiry selector, or existing-ZIP expected-date validation | Confirmed target, operation, exact Fiscal Year Name and/or normalized cycle; an archive supplies its exact FiscalYearName | GET /api/boss/data/objects/ora/erpCore/fixedAssetsSetup/v1/assetFiscalYearDatesView with $sortBy=startDate:asc, $limit=25 and paged $offset. Include $filter=fiscalYearName='{{escapedFiscalYearName}}' for exact-name requests; omit it for cycle discovery. | fiscalYearName, startDate, endDate, assetFiscalYear, midyearStartDate, timeUpdated, items, hasMore when present, raw item counts | Fiscal-Year Selection Rules and Fiscal-Year Lookup Freshness | Requested finding, resolved name/date context when applicable, and Evidence retention | Use the selection outcome. Request/paging failure or unavailable required date/timestamp evidence is a lookup gap, not a no-match result. |
| validate_reference_data_set_name | Create/update Reference Data Set validation | Confirmed target and exact supplied dropdown name | GET /api/boss/data/objects/ora/commonAppsInfra/objects/v1/setIdSets with $filter=setName='{{escapedReferenceDataSetName}}', $limit=25 and paged $offset | items, setName, setCode, hasMore when present, raw item counts | After complete paging, retain exact case-sensitive setName matches. One or more proves validity; every matching row must have a nonblank string setCode, with one distinct code across them. This same result supplies validity and code; no separate code request. | Name validity, exact SetName/setName and SetCode/setCode, matched count. Never derive, uppercase, or rewrite the code. | Zero exact matches means invalid name; matching rows failing the code requirement mean a mapping gap while name validity remains true. Failed/incomplete retrieval is a lookup gap. |

## Convention DFF Resolution

Apply [Shared Fixed Assets DFF Rules](../../SKILL.md#shared-fixed-assets-dff-rules)
before the definition checks below; `NO_CONFIGURED_DFF` is a resolved outcome.

Obtain one completed same-environment Manage Fixed Assets Descriptive
Flexfields data export per immutable batch through
core.fusion-api.apps-common.descriptive-flexfields.
Use FA_MANAGE_FIXED_ASSETS_DESCRIPTIVE_FLEXFILEDS, Financials / Fixed Assets;
resolve task sequence and eligibility through the authoritative catalog
and shared export workflow.
Retain ProcessId, ZIP reference, outcome, environment, and batch identity.

Reuse that export for every convention in the unchanged batch. Do not export
per convention, generated date row, or approval reply. Obtain a new export
for a new batch or changed batch/environment.

1. Confirm ApplicationId=140 and DescriptiveFlexfieldCode=FA_CONVENTION_TYPES
   from current metadata. Scope every definition row to that exact identity.
2. Read all enabled global definitions from
   ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_GLOBAL_SEGMENT.csv.
3. Resolve each supplied context from
   ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.csv in the same export:
   one exact enabled ContextCode, otherwise one exact enabled Name.
4. Read enabled context-sensitive definitions from
   ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_SEGMENT.csv for the exact application,
   DFF, and resolved context. Blank context never waives global requirements.
5. Require nonblank values for applicable RequiredFlag=Y segments, including
   hidden segments. Validate optional supplied values too. Map by unique
   current ColumnName, SegmentCode, or Prompt within the applicable scope.
   Reject unknown, disabled, out-of-context, or conflicting assignments.
6. Delegate only read-only value-set verification through Manage Fixed Assets
   Flexfield Value Sets. Never create, enable, or modify sets or values.
   With no ValueSetCode, validate the supported column contract.
   Format Only requires applicable type/format/length/precision/scale/range
   checks, not enumerated membership. Independent requires exact eligible
   membership; Dependent also requires the exact eligible parent/value pair.
   Table membership is unsupported by the current delegated workflow:
   report unverified and stop. Unsupported types, incomplete coverage, or
   unresolved visibility also blocks readiness.
7. Retain supplied values and documented canonical conversions separately.
   Show conversions in review, then use resolve_convention_info_mapping
   for the actual parent import headers. Do not add DFF fields to date rows.

For updates, preserve omitted values only from verified exact-parent evidence.
Require the same resolved segment/context identity; matching physical columns
across contexts is insufficient. Clearing or remapping requires an explicit
change and supported import semantics. Missing preservation evidence blocks.

For an existing ZIP, validate every serialized parent against the same
definition and contract without altering archive bytes. Missing or invalid
DFF values require correction through the existing immutable-artifact review
flow; do not collect values and silently patch the archive.

Keep this definition export separate from the prorate template/spec contract.
A failed or incomplete definition export does not establish no requirements.
Fiscal-year inquiries and export-only requests do not invoke this resolver.
An existing create-name conflict still stops immediately without DFF lookup.

## Existing-Date Retrieval

1. For update date comparison and audit preservation, acquire a fresh populated export for FA_MANAGE_PRORATE_CONVENTION directly through shared.setup-export.task-level-export with --data, the current project ID, Financials and Fixed Assets context, and the same configured target. Do not query BOSS for existing date rows or attempt date-child discovery. Save the export under the current project exports directory. Reuse an already-started export process rather than duplicate submission. Keep this data export separate from the create template/spec contract.
2. From FA_PRORATE_CONVENTION.csv require exactly one parent whose ProrateConventionCode equals the requested Name and whose SetCode equals the verified selected code. From ORA_FA_PRORATE_CONVENTION_DATE.csv select only rows whose FA_PRORATE_CONVENTION.ProrateConventionCode and FA_PRORATE_CONVENTION.SetCode match that exported parent. Read StartDate, EndDate and ProrateDate; preserve exact audit-field text from those same rows for update serialization. Do not map BOSS setId or its Boolean. The proposed business flag still uses supplied input or Standard Defaults.
3. Parse dates for comparison using the task business date contract; index by the exact exported parent plus date-only StartDate and EndDate. A complete export with no detail row for a proposed range means a new detail. Duplicate parent matches, duplicate ranges, conflicting values, malformed dates or unproven ownership block update preparation.
4. Record the export source, target, completion time, archive/process reference and completeness checks. Reuse only within the pending update on the same target. If the export fails or is incomplete, stop update preparation with its observed error and normal diagnostics. No import, repair or update is authorized by reading the export.

## Fiscal-Year Selection Rules

Apply [Fiscal-Year Lookup Freshness](#fiscal-year-lookup-freshness) before using retained evidence.

| Situation | What Happens |
|---|---|
| Exact name, including existing-ZIP validation | Complete name-filtered paging and retain exact case-sensitive fiscalYearName matches. Zero means invalid name. Never replace an invalid supplied name by cycle discovery or infer/change an archive's name. |
| Cycle-only discovery | Complete the unfiltered collection before selecting/listing names. Group by exact fiscalYearName; multiple years or duplicate rows are one candidate name. Do not invent month-extraction query syntax. |
| Match a fiscal-year cycle | Parse startDate/endDate as ISO date-only values. Every row of a nonempty name group must have the requested start/end months. Compare only month numbers; do not discard rows with another pair. Missing names, malformed dates, or startDate after endDate make discovery incomplete, not a no-match result. |
| Cycle-only create/update result after complete discovery | Zero matching names, including an empty collection, means no matching cycle. One resolves automatically; multiple use Most recently updated matching name. Do not ask to choose/confirm or show candidates unless requested. Retain the selected exact name for review. |
| Most recently updated matching name | Required for automatic selection among multiple matches, latest-for-cycle inquiries, and named last-updated information. Parse every relevant timeUpdated as an ISO timestamp with Z or an explicit offset; compare UTC instants. Per name, take the maximum across all its rows; among names choose the greatest maximum, with the last tied name encountered as tie-breaker. Missing/null/malformed/timezone-less values make comparison unavailable. Never rank by strings, averages, fiscal dates, timeCreated, or name spelling, or fall back to an older known candidate. Explicit-name/single-match convention validation and names-only lists require no ranking. |
| Inquiry lookup scope | A matching-name list uses cycle discovery; latest-for-cycle also uses timestamp ranking, even for one match. For latest-for-cycle when only a name is known and its cycle is not, first establish its consistent month pair by fresh exact-name lookup, then discover all names for that pair. A named last-updated question uses the exact-name rows and their per-name maximum; this alone cannot establish newest-for-cycle. |
| Explicit request to show matching fiscal years | Return distinct matches in ascending case-sensitive ordinal name order with the cycle; this is display order, not selection. Zero uses the period-specific error response. If list and create/update are explicitly combined, include the list and apply the operation's selection rule unless the user asks to choose first. |
| Exact name plus a cycle, including a later user-selected name | Apply the cycle test to all filtered rows. An existing name with different/mixed months returns name/cycle conflict, not invalid name; do not replace the name or drop the constraint. |
| Fetch years for the resolved name | After cycle selection, make a separate fully paged exact-name request using the Live Lookups contract; discovery rows cannot replace it. A supplied exact name's completed request already satisfies this step. Recheck any cycle constraint against all returned years. Names-only listing needs no second fetch. |
| Resolved create/update or existing-ZIP result | Preserve the exact returned name as Fiscal Year Name and normalize its filtered rows through Fiscal-year date context. Never serialize cycle text or invent a name. Apply Fiscal-year setup preservation in [Design Rules](ora_design_enforcement.md#design-rules). The normalized context supplies fiscal_year_date_rows to Generation Contract. |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Configured API connection | Read the [Core REST client](../../../../../../core/fusion-api/rest-api-client/SKILL.md) and its routed endpoint instructions. Use its default core/auth/fusionEnv.properties from the canonical FSCR repository; resolve paths there, not from the working directory or installed skill folder. Browser inventory is not connection preflight, and an open Fusion setup page is not required. Never substitute manual UI creation for this route. |
| Request delegation | Invoke the Core REST client's declared script from the canonical repository root for these GETs and raw query values via its BOSS route. Core delegates authentication to core.auth.fusion-oauth-authentication and owns token acquisition/cache/refresh and request/response handling. Target consistency follows Fiscal-Year Lookup Freshness. |
| Filter construction | Double embedded apostrophes in a supplied name before building the single-quoted filter literal, pass raw query key/value pairs to the shared client, and let the client URL-encode once. |
| Live collection pagination | Begin at offset 0, preserving each Live Lookups query on every page. If hasMore is true, advance by raw item count. If absent, continue after a full 25-item page and stop at the first short page. A zero/non-increasing next offset, malformed indicator, or missing expected page makes the lookup incomplete. Complete paging before consuming any result. |
| Repeated-page protection | Fingerprint each raw page as an order-independent multiset of canonical item content, including duplicate counts. Stop if a later page repeats an earlier fingerprint. |
| Fiscal-year date context | Normalize the completed exact-name matches: parse ISO date-only boundaries without timezone conversion; parse each non-null midyearStartDate inside its own inclusive interval. Group by exact startDate/endDate, retaining one interval with its single distinct non-null midpoint, or null if all copies are null. Conflicting non-null midpoints are a lookup gap. Return normalizedFiscalYearRows sorted by parsed startDate then endDate, retaining assetFiscalYear and dates. Keep duplicate evidence/raw counts separately. coverageStart/coverageEnd summarize first start/last end only; never use them as generation input or merge returned-year boundaries. |
| Request failure policy | Apply the read-only retry, authorization, and stop rules owned by ora_error_handling.md. |
| Evidence retention | Bind sanitized results to operation, resolved target identity/host, selector/constraint, and actual UTC start/completion times. Keep separate discovery/name-fetch completion, match counts, SetCode, normalized date context and summary bounds, paging evidence, and redacted failures. Keep candidate names and per-name/selected maximum timeUpdated when comparison/reporting requires them. Do not persist raw responses or unrelated discovery groups. Timestamps are evidence, not package audit/default values; Disclosure Rules owns user-facing timestamp wording. |

## Fiscal-Year Lookup Freshness

| Situation | What Happens |
|---|---|
| New create/update validation or explicit restart/revalidate request | Resolve the current configured target through the shared connection and perform fresh fiscal-year requests beginning at offset 0. For a cycle selector, rediscover all matching names and rerank before fetching the selected exact name; do not substitute a previously auto-selected name as user input. For an explicit exact name, fetch only that name and preserve its constraint. Old conversations, run files, exports, and completed lookups are historical evidence, not the current result, even when the target and input are unchanged. |
| Explicit latest, refresh, recheck, list, or last-updated question | Start a fresh inquiry on the current target using Inquiry lookup scope. Resolve references from retained selectors; ask only when scope is unclear. Asking when a past lookup ran uses its recorded evidence, not a new lookup. |
| Several conventions in one validation operation | A completed fresh lookup may serve identical selectors on the same resolved target within that operation. Do not reuse that snapshot as fresh evidence for a later independent request. Token-cache reuse through Core is independent of lookup freshness. |
| Continuing a pending workflow | Conversation State and Resume determines the retained selection. An unchanged approval or unrelated correction does not trigger discovery. Required revalidation uses fresh rows for that retained exact name, not cycle reranking; an explicit restart instead follows the new-validation rule. |
| Configured target changes | Re-resolve the target when starting or resuming validation and before handing a pending approval to its parent-owned step. If its identity or host differs from the evidence target, do not reuse target-bound lookup, export, package, or approval evidence. Preserve business input, invalidate affected readiness, and return through validation and the existing parent review gates for the new target. Never submit an old approved ZIP to the changed target. A change during paging makes the operation incomplete; do not combine pages from different targets. Accepted-submission status stays bound to the original submission target through its owner; do not rebind it or resubmit. |
| Evidence has no operation, target, or completion-time provenance, or a required refresh fails | It cannot establish current validity or newest selection. Obtain a fresh complete result, or use the owning lookup-failure response. Keep an older selection only as historical/pending-review context, never as a successful substitute for the failed current check. |

## Setup-Data Mapping

| Source | Export-Backed Target |
|---|---|
| Name | FA_PRORATE_CONVENTION.csv ProrateConventionCode |
| Description result | FA_PRORATE_CONVENTION.csv Description |
| Reference Data Set result | Verified setCode for the supplied or defaulted Reference Data Set fills parent SetCode and detail FA_PRORATE_CONVENTION.SetCode using the exact template headers. Never populate either CSV field from BOSS setId |
| Resolved Fiscal Year Name | FA_PRORATE_CONVENTION.csv FiscalYearName |
| Convention Info result | Verified context and enabled-segment headers in FA_PRORATE_CONVENTION.csv, as established by current DFF metadata and the task contract |
| Depreciate when placed in service result | FA_PRORATE_CONVENTION.csv DeprWhenAcquiredFlag: `YES` for affirmative input and `NO` for negative input; stored column FA_CONVENTION_TYPES.DEPR_WHEN_ACQUIRED_FLAG |
| Required normalized Prorate basis variant | Not serialized; used by Generation Contract |
| Validated supplied or generated dates | ORA_FA_PRORATE_CONVENTION_DATE.csv StartDate, EndDate, and ProrateDate |
| Detail parent name | ORA_FA_PRORATE_CONVENTION_DATE.csv FA_PRORATE_CONVENTION.ProrateConventionCode |

## Package Mapping Rules

| Situation | What Happens |
|---|---|
| Archive member and header selection | Expect FA_PRORATE_CONVENTION.csv, ORA_FA_PRORATE_CONVENTION_DATE.csv, and ASM_SETUP_CSV_METADATA.xml, but use the exact current target export members and headers if they differ. |
| Create package source | The template supplies structure only. New convention rows use supplied business values, explicit Standard Defaults, generated dates, and declared live reference results. Never copy values from a populated CSV or require existing rows to establish defaults or formats. Preserve exact template members, header bytes/order, encoding, and metadata. |
| Fiscal-year boundary dates | When present in the current template, FA_PRORATE_CONVENTION.csv FirstFYStartDate and LastFYEndDate use the boundary-date default in ora_defaulting_rules.md. Do not add absent columns or run a separate import-acceptance check. |
| Audit-field mapping | Use [Audit-Field Defaults](ora_defaulting_rules.md#audit-field-defaults). |
| Other system-maintained fields | Resolve identifiers and unknown server-maintained fields only from explicit same-task mapping/import constraints. Do not extend audit defaults to them or copy another convention's values. |
| Unresolved package-only field | Return the exact technical mapping gap to error handling; do not invent a technical value. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PRC.LOOKUP_CONTEXT | decision | 10 | reference_lookup | resolved->PRC.GENERATE_DATES;name_exists->PRC.DONE_EXISTS;matches_listed->PRC.DONE_FISCAL_YEARS;not_found_or_failed->PRC.HANDLE_LOOKUP;missing_required_dff->PRC.HANDLE_INPUT;invalid_dff_value->PRC.HANDLE_INPUT | PRC.VALIDATE_INPUT | stop | Apply Lookup Execution Rules and Fiscal-Year Lookup Freshness for the route selected by Required Dependency Order in ora_dependency_readiness.md. For create, any exact convention-name match returns name_exists immediately, without existing-definition or date-row comparison. Otherwise, under Fiscal-Year Selection Rules, return matches_listed for a complete nonempty inquiry finding, resolved for completed generation context and all applicable lookups, or not_found_or_failed for invalid, unresolved, or failed lookups. For a create candidate, explicit update, or existing ZIP, execute resolve_prorate_dff_segments before returning resolved. Route missing required DFF input and invalid values to their input outcomes; unverified definition, membership, or mapping evidence follows not_found_or_failed. Preserve immediate create-name-conflict and fiscal-year inquiry outcomes. |
