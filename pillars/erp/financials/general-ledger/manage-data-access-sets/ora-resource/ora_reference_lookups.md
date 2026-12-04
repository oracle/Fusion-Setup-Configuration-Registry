# Manage Data Access Sets Reference Lookups

Authoring source: the derived Manage Data Access Sets FSCR resource analysis workbook, RESTEvidence!A5:F8, ExportFiles!A5:E12, DependencyReadiness!A5:G12 and ImportFields!A5:F87. The workbook supplies authoring evidence; these canonical tables own runtime rules. Live qualification on 2026-11-18 additionally confirmed the quoted CoA identifier query and CalendarTypeCode field.

Runtime boundary: use FSCR standard REST, BOSS REST and FSM export/import only. No UI, DOM/network inspection, database or SQL execution. Read the Runtime REST Contracts section below before any request. Historical research is not a runtime adapter.

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_ledgers | Before package generation for each assignment/default/implicit target | Exact LedgerName or LedgerId | GET /fscmRestApi/resources/11.13.18.05/ledgersLOV; q=Name='<escaped name>' or LedgerId='<validated integer>'; onlyData=true; limit=100; offset=0; REST-Framework-Version=9 | LedgerId,Name,LedgerCategoryCode,LedgerTypeCode,ChartOfAccountsId,PeriodSetName,AccountedPeriodType,CurrencyCode | One distinct exact object after paging. Explicit: L or S; do not discard ALC merely because the implicit branch excludes it. Implicit: L and PRIMARY or SECONDARY only. If both name and ID supplied require agreement | Exact ledger name/ID, type/category and CoA/calendar/type tuple | Missing visible match is unresolved, not permission to create a ledger; many distinct IDs block |
| resolve_coa_calendar | Ledgers resolved | Ledger dimensional tuple and optional explicit CoA/calendar inputs | GET /fscmRestApi/resources/11.13.18.05/chartOfAccountsLOV?q=StructureInstanceNumber='<validated ChartOfAccountsId>'; GET /fscmRestApi/resources/11.13.18.05/accountingCalendarsLOV?q=PeriodSetName='<escaped internal name>'; CoA uses limit=100; calendar uses limit=500; both use onlyData=true, offset=0 and REST-Framework-Version=9 | CoA Name,StructureInstanceId,StructureInstanceNumber,StructureInstanceCode,EnabledFlag; calendar CalendarId,PeriodSetName,PeriodType,UserPeriodSetName,CalendarTypeCode | One enabled CoA whose StructureInstanceNumber equals ChartOfAccountsId. One CalendarTypeCode=ACCOUNTING calendar matching BOTH PeriodSetName and PeriodType=AccountedPeriodType; all assignments share the same tuple. Optional supplied names/codes must match | Header StructureInstanceCode/Number, internal PeriodSetName, display UserPeriodSetName; runtime AccountedPeriodType | Block missing/ambiguous/disabled or conflicting values; never equate StructureInstanceId to ChartOfAccountsId or display to internal calendar name |
| verify_segment_values | Restricted B/M assignments have verified ValueSetCode | Exact ValueSetCode and SegmentValue; current evaluation date; hierarchy evidence for parents | GET /fscmRestApi/resources/11.13.18.05/valueSets?q=ValueSetCode='<escaped code>'; follow returned values child href and query q=Value='<escaped value>'; limit=100; offset=0; REST-Framework-Version=9; retain links on the value-set request. If the returned child link fails, preserve the error and use the documented same parent collection with the exact ValueSetCode q plus expand=values and onlyData=false; follow the complete nested-paging checks in the Runtime REST Contracts section below, never decode or reconstruct the key | ValueSetCode,MaximumLength,ValidationType,ValueDataType,links or @context.links; Value,EnabledFlag,SummaryFlag,StartDateActive,EndDateActive | One exact value-set code. For S, one exact non-summary value effective on the requested access date; require EnabledFlag Y as FSCR policy. For C, use resolve_segment_context evidence of the exact associated tree/version/node, including named nodes; a missing valueSets row does not invalidate a named hierarchy node | Verified single value or verified parent node, flags/dates and exact code | Stop ambiguous, wrong value set, inactive single value or incomplete paging; do not fabricate a numeric ValueSetId or convert a parent into single |
| find_visible_das | Optional corroboration of a known DAS, before or after import | Exact DAS Name | GET /fscmRestApi/resources/11.13.18.05/dataAccessSetsLOV?q=Name='<escaped name>'; onlyData=true; limit=100; offset=0; REST-Framework-Version=9 | AccessSetId,Name,Description,SecuritySegmentCode,ChartOfAccountsId,PeriodSetName,AccountedPeriodType | Positive exact matches may corroborate identity/dimensions; response contains no assignments, default ledger, enabled flag or automatically-created flag | Corroborated visible identity only | Zero is visibility-unknown, not absent; many distinct IDs block identity selection |
| resolve_boss_ledger | After exact ledger identity resolution | Validated LedgerId and expected Name/type | GET /api/boss/data/objects/ora/erpCore/structure/v1/ledgers/{LedgerId}; $fields=ledgerId,name,completeFlag,objectTypeCode,enableAverageBalancesFlag,implicitAccessSet; FSCR boss-rest_client.py and boss_scope | Exact lower-camel fields listed; current ledger ID/name, Boolean completeFlag and implicit reference | One exact ID/name/type matching standard REST. Explicit L requires completeFlag=true. Implicit definition creation does not require completion. S requires separate current membership evidence. Missing/null flag is unresolved, never default true | Ledger readiness, actual linkage reference and current evidence; enableAverageBalancesFlag is not income-statement ADB status | Failed/404/missing/conflicting values block the affected check. No UI/DB fallback; do not ask the user to supply internal ledger flags |
| read_linked_implicit_das | Implicit mode and current ledger has an implicitAccessSet reference | Exact LedgerId; fixed requested implicit semantics | GET /api/boss/data/objects/ora/erpCore/structure/v1/ledgers/{LedgerId}; use the exact linked-implicit $fields list in the Runtime REST Contracts section below | implicitAccessSet.name,accessSetTypeCode,automaticallyCreatedFlag,enabledFlag,defaultLedger,calendar,chartOfAccount and returned identity | Compare expanded fixed F/true/true header, exact default ledger, calendar/period and CoA StructureInstanceId from CoA LOV. Do not confuse CoA number with structure ID. A null reference proves no linkage only, not global definition absence | Verified linked implicit header and linkage independently of effective children | No readable link is expected before implicit creation; continue its manifest creation contract. Known conflicting linked evidence blocks. Do not require an independent unlinked-definition lookup |
| read_boss_effective_das | After terminal explicit import or when verifying an existing matched explicit set | Exact resolved effective LedgerId and DAS Name | GET /api/boss/data/objects/ora/erpCore/structure/v1/ledgers/{LedgerId}/dataAccessSetAssignments; $filter=accessSet.name = '<escaped exact DAS name>'; $limit=100; $offset=0; exact verification $fields list in the Runtime REST Contracts section below | Effective IDs, value, accessLevelCode and dates; expanded accessSet header and complete accessSetNormalizedAssignments | Page outer and nested collections completely. Exact header, normalized assignment multiset and requested effective scope must agree. Compare structureInstanceId using CoA LOV mapping. Null defaultLedger means omitted default. I/D lifecycle or missing effective rows means pending, never import success by assumption | Current saved header, normalized/effective rows, exact ID/name and completion level | No rows or missing nested pages after import is pending/incomplete verification. Follow valid returned pagination links or select a declared post-import populated export for missing normalized evidence; no SQL/UI or replay |

## Local Lookups

These rows inspect the named current project exports and evidence artifacts already supplied by the selected workflow. They do not initiate an export, UI navigation, SQL query or import. Missing evidence returns a specific requirement to the enclosing workflow, which selects and authorizes acquisition. Historical workbook observations cannot stand in for current target facts.

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| read_das_template | Before a create package | One current branch-selected GL_MANAGE_DATA_ACCESS_SETS source: template-only for implicit-only creation, populated for explicit comparison | Require same task/environment, terminal completed EXPORT metadata, exact two CSV members, ordered headers, XML fields/types/hierarchy and service. Implicit template CSVs must be header-only. Preserve source and metadata; never obtain both template and populated packages just for headers | Original metadata, ordered headers, release, checksum and source mode | Wrong task/environment, malformed package or unknown export result blocks; recover the same accepted process |
| read_ledger_readiness | After exact ledger/dimension resolution | Exact standard REST ledger; explicit mode additionally requires current BOSS readiness and applicable ledger-set/ADB evidence | Explicit L requires completeFlag=true; expand S membership and compare ADB across leaves. Implicit requires PRIMARY or SECONDARY and resolved dimensions only; null/missing completion or linkage does not block definition creation | Eligible scope, dimensions and separately observed completion/linkage | Missing exact ledger/dimensions blocks. Do not impose explicit completion or definition-read requirements on implicit creation |
| resolve_segment_context | B/M selected and for each parent assignment | Current scoped ledger/options CSV BalSegValueSetCode or MgtSegValueSetCode; current CoA role/segment and hierarchy artifacts acquired through declared FSCR exports/REST | Join exact CoA GL_BALANCING or GL_MANAGEMENT role to its segment/value set using the existing Manage Primary Ledgers CoA role export contract. Require one applicable role, not a guessed segment position. Parent requires exact associated GL_ACCT_FLEX tree, ACTIVE nonexpired version and node membership supplied by a declared FSCR hierarchy contract. Future dates require explicit scheduling intent | SecuredSegValueSetCode; optional Description1 only for disambiguation; exact TreeCode,TreeCode1,TreeVersionName and node | Missing role, value set, hierarchy acquisition contract or node evidence blocks that branch as missing_framework_evidence. No source-code assertion, UI or database substitute |
| compare_existing_das | Before package generation and on resume | Explicit: complete populated export and normalized request. Implicit: requested exact ledger, any known current matching/conflicting definition and accepted import receipts | Explicit: compare exact header and active child multiset; absent/identical/conflicting/pending/unknown. Implicit: reconcile accepted prior imports first; verified existing match is no-op, known conflict blocks, otherwise select implicit_create_requested under the manifest creation contract. Do not require an unlinked-definition read or global absence proof for that branch | Explicit comparison or implicit_create_requested; excluded verified matches; pending/conflicting requests | Explicit unknown blocks. An empty secured implicit lookup or null linkage alone does not block fresh implicit creation and is not recorded as proof of absence. Never replay an uncertain prior import |
| verify_new_das_rows_only | Final package and captured Data Loader content before preview | Branch-specific comparison; normalized selected requests; import_row_selection; source package and final/captured ZIP | Exact requested row multiset only. Explicit parents must be verified new. Implicit parents require implicit_create_requested, exact eligible ledger/default/dimensions, F/Y/automatic flags and no assignment data. Exclude unrelated or verified-identical existing groups; reject known conflicts, uncertain prior imports, extra/duplicate/missing/orphan rows and updates to known existing definitions. Preserve headers/metadata. All verified-identical requests return NO_CHANGE without import | Included explicit-new and requested implicit definitions; excluded matches; expected/actual counts and fingerprint | Reject scope contamination or wrong fixed implicit values; regenerate before capture or cancel and re-preview. Do not apply explicit global-absence gate to implicit creation |
| verify_das_result | After terminal import or existing-match validation | Terminal Data Loader/FSM status and log; captured package and expected counts; explicit current header/normalized/effective readback; optional current exact implicit match for a no-op | Explicit requires complete saved and effective semantics. Implicit import uses verify_implicit_import_log; no further definition read, ledger link or effective children are required for its return. Existing implicit no-op requires exact positive matching header evidence | IMPORT_VERIFIED, EFFECTIVE_ACCESS_VERIFIED, DEFINITION_CREATED_PENDING_ACCOUNTING_CONFIGURATION or NO_CHANGE with verification_basis | Failed, uncertain, wrong-count or warning-bearing imports block. Missing future implicit linkage does not block the successful import-log return |
| verify_implicit_import_log | After accepted implicit FSM import reaches terminal status | Captured header-only package fingerprint and parent-row count; accepted loader/FSM IDs; terminal ProcessLog | Require General Ledger Data Access Set business object and DataAccessSet detail object completed successfully; processed definitions equal submitted parent count; zero failed and warning rows. Cross-check accepted IDs and source package. No independent BOSS readback prerequisite | definition_verified=true; verification_basis=fsm_import_log; expected_definition_count; terminal receipts; linkage/effective access pending | Missing/unparsable log, count mismatch, failures, warnings or nonterminal state blocks; reconcile the same request without replay |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Live REST | Use core.fusion-api.rest-api-client with its standard client/scope for /fscmRestApi and BOSS client/boss_scope for /api/boss. Use exact request shapes in [Runtime REST Contracts](#runtime-rest-contracts). GET only; DAS writes remain FSM imports. |
| Query input | Validate integer keys and quote their q literals for REST-Framework-Version 9; escape apostrophes in Fusion q literals and let the shared client URL-encode query parameters. Preserve exact case and whitespace; compare returned values locally. |
| Pagination | Follow all pages needed for exact identity/cardinality; do not claim absence from a failed/truncated response. Expanded values can be truncated independently even if parent hasMore=false. Prefer the returned values collection link and an exact query. |
| Returned links | Require the selected HTTPS origin. Read links from the returned resource links or REST-Framework-Version 9 @context.links. Follow hrefs unchanged, including opaque keys; do not construct a child key from code or optional/unreturned ValueSetId. |
| Evidence acquisition | Follow the Task Export Receipts section below: the shared task-export helper creates once; the existing core REST client reads the exact result and downloads it; the existing shared decoder handles FileContent. Exports remain under project/{project_id}/exports. Implicit-only creation selects one template-only export; explicit comparison selects one populated export. Do not acquire both solely for headers. UI/SQL evidence is prohibited. |
| Evidence authority | Supplied user values define requested intent. Named current project export/evidence artifacts supply the facts explicitly declared by Local Lookups; live Fusion facts require the selected Live Lookups. Do not treat an arbitrary CSV, historical workbook or source-code observation as current target authority. |
| Environment/release | Bind all evidence to one environment and observation time. The local profile label may differ from XML ProcessEnv; verify the export process binding against the active target, then use the exact physical ProcessEnv in the package plan as described in the Normalized Package Plan in SKILL.md. Never rewrite metadata to match a profile label. Refresh current/future dates and collision checks before submission. A changed live header/type contract blocks packaging until requalified. |
| GET failure | Eligible cached-token 401/403 may refresh and retry once through core auth; bounded read-only transport retries only. Never convert 403, timeout, invalid JSON or schema error to a zero-match result. |

## Import Field Mapping

The canonical Standard Defaults table in ora_defaulting_rules.md lists all 46 parent and 37 child CSV columns, including direct, derived, fixed, server-generated and intentionally empty values. Input constraints are owned by ora_input_validation.md and business gates by ora_design_enforcement.md. No input value is copied solely because its header matches.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DAS.LOOKUPS | decision | 30 | reference_lookup | resolved->DAS.DEFAULTS;blocked->DAS.RETURN_ISSUES | DAS.DEPENDENCIES | stop | Resolve applicable live and local contracts at their declared stage; verify_new_das_rows_only runs after package generation and on captured content, and verify_das_result runs after import or existing-match validation |

## Runtime REST Contracts

Read this before any runtime request. All paths are relative to the selected
environment. Use FSCR's shared clients and authentication; no task UI, browser
inspection, direct database connection, SQL helper, or manually transcribed
screen values are execution or verification routes. Core OAuth sign-in is
authentication only and does not authorize task UI access.

## Clients and request formatting

| Service | FSCR client | Authentication | Query contract |
|---|---|---|---|
| Standard Fusion REST | core/fusion-api/rest-api-client/scripts/fusion_rest_client.py | standard scope; token-cache auto | REST-Framework-Version=9; resource-specific limit from the table below; offset=0 initially; onlyData=true except when discovering value child links |
| BOSS REST | core/fusion-api/rest-api-client/scripts/boss-rest_client.py | boss_scope; separate token-cache auto | Case-sensitive lower-camel field names; $fields, $filter, $limit=100, $offset=0; do not send standard q or REST-Framework-Version |

Pass query arguments separately to the client; let it URL-encode them. Quote
shell arguments containing `$`. Validate path IDs as positive decimal integers.
Escape apostrophes in filter strings by doubling them. Never insert raw user
text into a shell command. Page until `hasMore=false`; advance by the returned
page count and stop if a page fails or does not advance. A zero result after a
failure or incomplete page is not absence. Preserve returned booleans as
booleans and compare identifiers as decimal strings without substituting IDs.

Use the page size qualified for each resource. chartOfAccountsLOV returned HTTP
400 with limit=500 and succeeded with 100. accountingCalendarsLOV returned HTTP
400 with limit=100 and succeeded with 500 using the same exact filter, version
header and offset. The calendar limit=100 failure reproduced during authoring;
its live describe metadata still marks PeriodSetName queryable. These are
qualified target request shapes, not documented minimum/maximum limits or a
proven explanation of the server defect. Do not apply one global page size.
HTTP 400 is a request failure: preserve it and compare against this contract;
do not invent fields, remove business filters, or reinterpret it as no match.

## Standard reference reads

All paths below start with `/fscmRestApi/resources/11.13.18.05`.

| Purpose | Resource and exact query | Required returned facts |
|---|---|---|
| Ledger identity or name collision | /ledgersLOV; q=Name='<escaped exact name>' or q=LedgerId='<validated ID>'; onlyData=true; limit=100; offset=0 | LedgerId,Name,LedgerTypeCode,LedgerCategoryCode,ChartOfAccountsId,PeriodSetName,AccountedPeriodType; CurrencyCode when needed |
| CoA | /chartOfAccountsLOV; q=StructureInstanceNumber='<ledger ChartOfAccountsId>'; onlyData=true; limit=100; offset=0 | StructureInstanceNumber,StructureInstanceId,StructureInstanceCode,Name,EnabledFlag. Require the number to equal ChartOfAccountsId, retain the distinct StructureInstanceId for BOSS chart-reference comparison |
| Calendar | /accountingCalendarsLOV; q=PeriodSetName='<internal name>'; onlyData=true; limit=500; offset=0 | Require exactly one ACCOUNTING CalendarTypeCode with PeriodType equal to ledger AccountedPeriodType; retain internal PeriodSetName and display UserPeriodSetName |
| Value set | /valueSets; q=ValueSetCode='<exact code>'; onlyData=false; limit=100; offset=0 | Exact ValueSetCode, value metadata and returned values child link |
| Restricted value | Follow the same-origin values child href; q=Value='<exact value>'; onlyData=true; limit=100; offset=0 | Value,EnabledFlag,SummaryFlag,StartDateActive,EndDateActive; preserve leading zeros |
| Optional visible DAS identity | /dataAccessSetsLOV; q=Name='<exact name>'; onlyData=true; limit=100; offset=0 | Positive identity corroboration only; zero never proves absence |

Do not request CompleteFlag, ImplicitAccessSetId, assignments or other absent
fields from ledgersLOV. Obtain ledger completion from the BOSS read below.

### Restricted-value collection expansion

If the returned values child href fails, preserve its error; a failed read does
not establish that the requested value is absent. Do not decode or reconstruct
its opaque resource key. The same `verify_segment_values` step may instead read
the documented parent collection with `q=ValueSetCode='<exact code>'`,
`expand=values`, `onlyData=false`, `limit=100`, `offset=0`, and
`REST-Framework-Version: 9`. Do not combine `fields` with `expand`.

This read must return exactly one matching parent, an expanded `values`
collection with complete nested pagination, and exactly one matching `Value`.
Check its actual EnabledFlag, SummaryFlag, StartDateActive and EndDateActive;
preserve text values and leading zeros. Missing required fields, duplicate
matches, unknown/truncated nested pagination or another failed read remain
blockers. Record which route supplied the evidence and retain the earlier error.
The parent limit does not establish the completeness of the nested collection.

Oracle documents collection expansion in [Get all value sets (26D)](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-servername-fscmrestapi-resources-11.13.18.05-valuesets-get.html).
The [current Applications Common landing page](https://docs.oracle.com/en/cloud/saas/applications-common/index.html)
resolved to 26D on 2026-11-19. Qualify the expanded response on the selected
target before relying on it; this documentation does not prove target success.
A live 27.01 target qualification on 2026-11-19 returned HTTP 200, complete
parent/nested pagination and the exact requested value after its supplied child
link returned HTTP 404. This proves the alternate read, not the server-side cause
of that failed link.

## Ledger readiness and linked implicit definition

GET `/api/boss/data/objects/ora/erpCore/structure/v1/ledgers/{LedgerId}`.
The basic readiness request uses exactly:

```text
$fields=ledgerId,name,completeFlag,objectTypeCode,enableAverageBalancesFlag,implicitAccessSet
```

Require exact ID/name agreement with standard REST and objectTypeCode agreement.
For an explicit L assignment, require `completeFlag` to be the Boolean `true`.
False means incomplete; missing/null or failed reads mean unresolved. For a
requested implicit definition, completion is reported independently and is not
a prerequisite for creating the fixed definition. The implicitAccessSet
reference supplies actual linkage, not proof that every header field matches.

For a linked implicit definition, use the same ledger item with:

```text
$fields=ledgerId,name,completeFlag,implicitAccessSet.name,implicitAccessSet.accessSetTypeCode,implicitAccessSet.automaticallyCreatedFlag,implicitAccessSet.enabledFlag,implicitAccessSet.defaultLedger,implicitAccessSet.calendar,implicitAccessSet.chartOfAccount
```

Compare the expanded implicit header with the requested fixed identity: F,
automatic=true, enabled=true, exact ledger default, calendar/period and CoA.
BOSS chartOfAccount.structureInstanceId matches the separate CoA LOV
StructureInstanceId, not ChartOfAccountsId. Use the returned `$id` or reference
ID for linkage. Do not require manually authored implicit child rows.

For multiple distinct effective leaf ledgers, compare IncomeStmtAdbStatusCode
from current scoped ledger exports. A single leaf requires no cross-ledger ADB
comparison. `enableAverageBalancesFlag` is not IncomeStmtAdbStatusCode. Nested
ledger sets require complete current Manage Ledger Sets export membership,
recursive leaf expansion and cycle detection before compatibility checks.

## Saved explicit DAS and effective access

GET `/api/boss/data/objects/ora/erpCore/structure/v1/ledgers/{LedgerId}/dataAccessSetAssignments`
for each resolved effective ledger, with:

```text
$filter=accessSet.name = '<escaped exact DAS name>'
$limit=100
$offset=0
$fields=accessSetId,ledgerId,accessLevelCode,segmentValue,startDate,endDate,accessSet.name,accessSet.accessSetTypeCode,accessSet.enabledFlag,accessSet.automaticallyCreatedFlag,accessSet.description,accessSet.defaultLedger,accessSet.calendar,accessSet.chartOfAccount,accessSet.accessSetNormalizedAssignments.accessSetId,accessSet.accessSetNormalizedAssignments.ledgerId,accessSet.accessSetNormalizedAssignments.allSegmentValueFlag,accessSet.accessSetNormalizedAssignments.segmentValueTypeCode,accessSet.accessSetNormalizedAssignments.segmentValue,accessSet.accessSetNormalizedAssignments.accessPrivilegeCode,accessSet.accessSetNormalizedAssignments.statusCode,accessSet.accessSetNormalizedAssignments.treeCode,accessSet.accessSetNormalizedAssignments.treeVersion
```

Require the exact DAS name and ledger ID. Compare header semantics, complete
normalized assignments, privileges, restrictions and effective rows. Inspect
both outer and nested `hasMore`; an incomplete nested collection cannot prove
a complete assignment set. Follow returned same-origin pagination links when
available; otherwise report incomplete evidence rather than guessing a page.
Null defaultLedger is an intentionally omitted default. BOSS uses
accessSetTypeCode where the CSV uses SecuritySegmentCode, Boolean
allSegmentValueFlag where CSV uses Y/N, and accessLevelCode for effective R/B.
I/D normalized status remains pending processing/removal.

Current qualification confirmed full-ledger effective SegmentValue=-1 and
blank CSV dates represented as 1950-01-01/9999-12-31. These are readback
equivalences only; never populate a user CSV with those sentinels. Restricted
values must still match exactly. Missing effective rows after a successful
import mean verification pending, not permission to replay the import.

The direct BOSS dataAccessSets collection and its list/extract views returned
no rows for known existing sets under the previously qualified identity, while
the ledger relationship returned them. That observation does not establish
visibility for a different environment or identity. Empty collection results
must not replace the relationship verification or prove definition absence.

## Implicit definition creation and return

The implicit branch follows the `origin/erp_demo` definition import contract.
Resolve exact PRIMARY/SECONDARY identities and their CoA/calendar dimensions,
then create the requested fixed parent rows with an empty assignment member.
Do not select BOSS definition-collection qualification, ledger completion,
nonnull linkage or global absence proof as prerequisites to this creation.
A previously observed empty collection is neither a no-op nor an import blocker.
Known matching/conflicting definitions and uncertain earlier imports still use
the manifest's reconciliation rules.

For this branch, terminal FSM evidence verifies the loaded definition:
General Ledger Data Access Set and DataAccessSet completed successfully, exact
submitted definition count, zero failed/warning rows, and matching captured
package/request IDs. Record `verification_basis: fsm_import_log` in the normal
import result. Independent header/linkage/effective reads are not prerequisites
for definition-load success.

## One branch-selected DAS package source

An implicit-only create uses one template-only GL_MANAGE_DATA_ACCESS_SETS export
through shared.setup-export.task-level-export, matching the erp_demo workflow.
Use the [Task Export Receipts](#task-export-receipts)
for creation, exact-result verification and download without framework changes.
Require both CSVs to be header-only and preserve the metadata. A request containing
explicit sets uses one populated export for explicit comparison and the package
headers; do not create another template export. Reuse a successful matching
source already acquired for the same attempt instead of submitting a duplicate.

Keep the source immutable. The builder preserves its exact headers and metadata,
discards all source data rows, and writes only selected explicit-new groups and
requested implicit headers. Implicit definitions have no manual assignment rows.
It rejects a planned name already present in a populated source; known conflicts
remain blockers. Use `--source-export` or its `--template` alias for either
branch-selected source. The runtime rules own selection and import approval.

Explicit verification uses the current BOSS relationship read. A specifically
selected post-import populated export may supply missing explicit normalized
facts. An implicit import returns after the verified FSM log; it requires no
post-import DAS export or unlinked-definition read.

## Qualification and documentation

The target was qualified on 2026-11-18 using standard REST plus the live BOSS
OpenAPI contracts at `/api/boss/data/objects/ora/erpCore/structure/v1/$en/$openapi/ledgers`
and `/api/boss/data/objects/ora/erpCore/generalLedgerSetup/v1/$en/$openapi/dataAccessSets`.
The qualified target build was 11.13.27.04.0. Changed/missing fields require
requalification; no historical customer row substitutes for a fresh lookup.

The latest available public Financials documentation found was
[26D](https://docs.oracle.com/en/cloud/saas/financials/26d/api.html); the 27A
landing was unavailable. Public references: [Ledgers LOV](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-ledgerslov-get.html),
[CoA LOV](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-chartofaccountslov-get.html),
and [Ledger business object](https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreStructure_Ledger.html).
The exact BOSS operational paths and fields above are supported by live target
metadata and successful GET receipts, not inferred solely from public listings.
Calendar qualification additionally used live accountingCalendarsLOV/describe
metadata. The 26D calendar detail page was inaccessible during requalification;
the live target contract and successful response provide its execution evidence.

## Task Export Receipts

Use this procedure for the exports selected by Manage Data Access Sets and
Review and Submit Accounting Configuration. It composes existing FSCR services;
no change to `core/` or `shared/`, or task-local export client, is required.

| Task | Mode and scope |
|---|---|
| `GL_MANAGE_DATA_ACCESS_SETS` | Template-only for implicit-only creation; populated data for explicit comparison, as selected by DAS |
| `GL_MANAGE_PRIMARY_LEDGERS` | Populated data with the exact primary-ledger criterion from Review and Submit |
| `GL_SPECIFY_LEDGER_OPTIONS` | Populated data with the exact configuration-root criterion from Review and Submit |

Read the existing [task export skill](../../../../../../shared/setup-export/task-level-export/SKILL.md)
and the [standard REST client instructions](../../../../../../core/fusion-api/rest-api-client/references/fusion-rest-api.md).
Keep task selection, business criteria, approval, verification and project
evidence in the calling pillar workflow. Reuse framework authentication,
request transport, export creation, endpoint construction and content decoding.

## Create once

1. Complete the caller's environment, identity, privilege, catalog, scope and
   project checks. Require an exact task with CSV export/import supported; a
   missing catalog match blocks even if a low-level helper could continue.
   Preflight new receipt, response, ZIP and log paths under the current project.
2. Present the exact environment, operation and body and obtain export approval.
   Use the existing create-only helper:

   ```text
   python3 shared/setup-export/task-level-export/scripts/create_setup_task_csv_export.py
     --task-code <selected-task-code>
     --token-cache auto
     --output project/<project-id>/exports/<task>/<run>/create-receipt.md
     --print
   ```

   Add `--template-only` only for an implicit-only DAS template. This helper
   defaults to populated data otherwise; it does not take `--data`. For a
   filtered ledger/options export, pass the approved array through
   `--export-criteria-file`. Do not send criteria for a template.
3. Persist the returned positive `ProcessId` in the caller's checkpoint before
   any further operation. If a request was accepted earlier, resume that ID
   and skip creation. An uncertain POST must be reconciled before another POST.

## Read the exact result and download

Use the existing `fsm_csv_export_engine` module in
`shared/setup-export/fsm-csv-export/scripts/` to construct the resource paths:
`ExportScope(kind="task", primary_code=<TaskCode>, template_only=<selected mode>)`,
then `result_resource(scope, process_id)` and
`enclosure_resource(scope, process_id, "FileContent" or "ProcessLog")`.
These existing functions include the accepted process ID in the result-item
path. Do not use the result collection or the combined polling helper here:
collection visibility is not terminal result evidence.

1. Invoke `core/fusion-api/rest-api-client/scripts/fusion_rest_client.py` with
   the constructed result-item path, `--method GET`, `--query onlyData=true`,
   `--header REST-Framework-Version=9`, `--token-cache auto`, and `--output`
   pointing to a new project evidence file. This route is the selected read
   step, not an additional export. Require one object whose `ProcessId`
   exactly matches the accepted ID; reject missing/mismatched identities.
2. Poll that same item for at most 300 seconds, at 15-second intervals, unless
   the caller supplied another bounded wait. Only `StatusCode=COMPLETED`
   permits package consumption. `COMPLETED_ERRORS` or `COMPLETED_WARNINGS`
   selects the same item's `ProcessLog` through the existing REST client's
   `--output` option and stops before import. Unknown statuses, failed reads
   and timeouts remain unresolved; preserve the last status and safe next-check
   path without creating a replacement process. A completion flag alone is
   insufficient.
3. After exact success, GET the constructed `FileContent` enclosure through
   that same REST client, saving response bytes under the project's `exports/`
   directory. Decode them with the existing framework function
   `fsm_csv_export_engine.decode_file_content(raw_content)`, which accepts
   ZIP bytes or base64. Write the decoded bytes to the preflighted new ZIP
   path without overwriting an existing file. Do not implement another decoder
   or HTTP/authentication helper in the pillar.
4. Apply the owning task's ZIP/member/header/metadata and exact business-scope
   checks before use. Preserve the downloaded ZIP unchanged and record its
   SHA-256, task/mode/criteria, environment, ProcessId, exact terminal result,
   download time and artifact references. Register the receipt and token usage
   in the current project through the existing project-management services.

If the selected framework entry points are missing or a declared operation
fails, preserve the accepted IDs and report the service gap. Do not patch the
framework, replay an uncertain export, or treat a downloaded file as proof of
a successful export.
