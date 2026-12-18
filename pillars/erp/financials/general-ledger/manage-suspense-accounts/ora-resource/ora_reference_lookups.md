# Manage Suspense Accounts Reference Lookups

The confirmed spreadsheet supplies the attribute and policy contract. Current
reference facts come from the named live GETs and native FSM export receipts
below, not assumed caller-maintained inventories. Use the selected environment,
its current release and advertised metadata. The original supplied export remains
a historical package-shape source; it is not a fresh target baseline.

Live GETs use core.fusion-api.rest-api-client. Native populated exports use
shared.setup-export.task-level-export only after the active workflow requests
the named reference/setup data and passes its catalog, scope and approval gates.
The export skill creates and polls its own process, downloads FileContent and
binds the artifact to TaskCode, ProcessId, target and capture time. Do not launch
export jobs from a reference_lookup node or read an unrelated latest process.

## Reference Export Acquisition

| Required Evidence | Declared Acquisition | Fields and Join Contract | Missing Evidence Behavior |
|---|---|---|---|
| Source keys | Populated GL_MANAGE_JOURNAL_SOURCES export through shared.setup-export.task-level-export | GL_JOURNAL_SOURCE_DEF parent JeSourceKey, JeSourceName; translation display name/language from metadata-declared child relations | A LOV label/internal name alone does not supply JeSourceKey; request this exact export, never equate key and label |
| Category keys | Populated GL_MANAGE_JOURNAL_CATEGORIES export through the same exporter | GL_JOURNAL_CATEGORY_DEF parent JeCategoryKey, JeCategoryName; translation display/language joined through actual exported relation metadata | Request exact category export when key mapping is absent; no key inference from a label |
| Physical segment mapping | Reuse a current verified COA structure receipt, otherwise request populated GL_MANAGE_CHARTS_OF_ACCOUNTS_STRUCTURE_INSTANCES and GL_MANAGE_CHARTS_OF_ACCOUNTS reference exports through the same exporter | Resolve selected instance/structure, application 101 and GL#, enabled segment SegmentCode, Name, ColumnName, SequenceNumber; join the instance to its exact structure using current export metadata | No position inferred from display order or JSON property order. Block absent/conflicting physical mapping; do not mutate or deploy KFF setup |
| Existing suspense tuples | Populated GL_MANAGE_SUSPENSE_ACCOUNTS export through the same exporter | GL_SUSPENSE_ACCOUNT.csv with Name, JeSourceKey, JeCategoryKey, CcidSegments and retained fields; verify complete affected scope and current metadata | A template or historical export cannot establish current update state or create absence |

Source, category and suspense exports are concrete Oracle-source evidence, not
new custom local data authorities. Validate receipt provenance before reading
them. Any unrelated externally supplied file requires explicit caller authority
and the same field, target and scope checks before it can substitute for a receipt.

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| inspect_suspense_package | Candidate preparation and Task Hook | Selected source/candidate bytes from the calling workflow, normalized request, current task specification and export receipts | Require correct task/BO, exact headers and XML types by name; parse multiline CSV; verify digest and receipt-bound target/scope. Parse named reference exports using their actual metadata, not guessed headers | Package identity/digest, field dispositions, source/category key-to-internal-name joins, physical segment map and compatibility findings | Wrong/missing task, malformed or incompatible package, invalid receipt or changed bytes blocks |
| find_suspense_row | Create collision, update identity and readback reconciliation, after live reference resolution | Fresh populated suspense export/readback receipt from Reference Export Acquisition and resolved identities | Match exact Name + JeSourceKey + JeCategoryKey, reconcile internal identities, and require operation-specific cardinality. Preserve unrelated rows and unrequested values | Original row, exact tuple, collision/no-change/change classification and readback differences | Zero update matches is MISSING; distinct-many or create collision blocks. Identical updates are no_change and need no import. Incomplete/secured evidence is not global absence proof |
| verify_suspense_ui_eligibility | After account GET resolution, before baseline/design approval | Oracle-native task Search Results receipt acquired by the explicitly selected Assisted Account Eligibility procedure below; calling workflow stores the receipt in the selected project | Match target, task code, chart, resolved ledger/tuple, full ordered segment vector, principal/role context, task-default validation-date mode and request fingerprint. Require a fresh completed native search with one exact existing combination; reject mere prefilled display/open picker, generic LOV membership or an arbitrary caller assertion | eligibility=eligible_existing; balancing_result=passed_by_native_task_search; context_mode=oracle_native_not_extracted; evidence reference and capture time | Missing/stale/mismatched receipt returns missing_suspense_ui_eligibility and pauses for the declared assisted procedure. Explicit rejection blocks; no completed result is inconclusive, never passed. A future/historical validation-date request is unsupported by this current-date UI receipt |

## Live Lookups

All paths below are GETs. Pass query values through the client's query encoder;
escape ADF quoted literals. Use onlyData=true, limit=500 and offset paging for
collection reads; advance by returned item count until hasMore=false. Reject
non-advancing/incomplete pagination. Exact postfiltering and consistent stable-ID
deduplication are required before zero/one/many decisions.

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| find_suspense_ledger | Each target ledger | Exact Name and optional LedgerId | GET /fscmRestApi/resources/11.13.18.05/ledgersLOV with q Name='{escaped name}' or LedgerId={id} | LedgerId, Name, LedgerCategoryCode, LedgerTypeCode, ChartOfAccountsId; paging metadata | One exact ledger, ID/name agreement, LedgerTypeCode L and category not ALC; do not impose PRIMARY-only eligibility | Target LedgerId, Name, ChartOfAccountsId and category | Missing/ambiguous/wrong type blocks; failed or unauthorized read is not not-found |
| resolve_suspense_chart | After ledger resolution | Ledger ChartOfAccountsId and optional selected chart Name | GET /fscmRestApi/resources/11.13.18.05/chartOfAccountsLOV with q StructureInstanceNumber={ledger COA}; optional independent exact Name lookup | Name, StructureInstanceId, StructureInstanceNumber, StructureInstanceCode, EnabledFlag | One enabled chart; StructureInstanceNumber equals ledger COA; explicit chart choice must agree. Never substitute StructureInstanceId for COA | Chart identity and structure-instance code | Zero/many, disabled or mismatched explicit chart blocks |
| find_suspense_source | After native source-key extraction | JeSourceName resolved from exact JeSourceKey in source export; optional supplied display label/language | GET /fscmRestApi/resources/11.13.18.05/journalSourcesLOV with q JeSourceName='{escaped internal name}' | JeSourceName, UserJeSourceName, Description | One exact internal identity; reconcile display label in its language context and key through the export join. JeSourceKey is not an exposed LOV field | Source key/internal/display mapping with live-read evidence | Zero/many or conflicting key/display identity blocks; no key inferred from LOV output |
| find_suspense_category | After native category-key extraction | JeCategoryName resolved from exact JeCategoryKey in category export; optional display label/language | GET /fscmRestApi/resources/11.13.18.05/journalCategoriesLOV with q JeCategoryName='{escaped internal name}' | JeCategoryName, UserJeCategoryName, Description; DisallowMjeFlag only when needed | One exact identity; reconcile requested label/language and export key. Manual-entry exclusion does not by itself make a suspense category invalid | Category key/internal/display mapping | Zero/many or inconsistent mapping blocks; do not query nonexistent JeCategoryKey in this LOV |
| resolve_suspense_account | After ledger, chart and physical structure map | Target COA, requested account/vector, current structure map and validation date | GET /fscmRestApi/resources/11.13.18.05/accountCombinationsLOV/describe; follow advertised subtypes.mapping.$ref and exact COA subtype $ref; GET /fscmRestApi/resources/11.13.18.05/accountCombinationsLOV with q _CHART_OF_ACCOUNTS_ID={COA}, deliberately omitting fields to retain dynamic segments; follow only advertised segment lovResourcePath GETs and their returned filters when segment-domain checks are needed | Fixed _CHART_OF_ACCOUNTS_ID, _CODE_COMBINATION_ID, EnabledFlag, StartDateActive, EndDateActive; runtime Describe-advertised SummaryFlag, DetailPostingAllowedFlag, Reference3 and chart dynamic attributes; FND_ACFF_LabelCode, segment/value-set properties and LOV links | Join dynamic segments to actual structure ColumnName; require exact vector/chart, active enabled nonsummary detail-postable account and Reference3 exactly N. Resolve GL_BALANCING from metadata; the following assisted eligibility node consumes the native task search result rather than reconstructing its hidden context | Existing CCID or missing-combination state, physical vector, control-account result and evidence scope | Missing/ambiguous data or Reference3 blocks; failed reads are not absence. Zero existing matches returns UNSUPPORTED missing_existing_account_combination before preview/import; this skill requires an existing eligible combination and does not invoke another preparation workflow |

## Account Control and Balancing Contract

Runtime Describe was read successfully during maintenance and advertised
SummaryFlag, DetailPostingAllowedFlag, chart-specific segment properties and
value-set LOV links, beyond the fixed public response schema. This establishes
a discovery contract, not a tenant-independent field promise. The metadata's
FND_ACFF_SegSeqNo is not evidence of a physical SEGMENTn column.

The suspense UI accessor selects EXCLUDE_CONTROL_ACCOUNT,
EXCLUDE_SUMMARY_ACCOUNT, FILTER_DETAIL_POSTING_ALLOWED and
FILTER_BALANCING_SEGMENT_VALUE. Its extra SQL requires SUMMARY_FLAG != Y,
DETAIL_POSTING_ALLOWED_FLAG = Y and ENABLED_FLAG = Y. Generated AccountVO code
maps EXCLUDE_CONTROL_ACCOUNT to GL_CODE_COMBINATIONS.REFERENCE3 = 'N'. Read the
Describe-advertised Reference3 attribute and require exactly N; null or another
value does not pass. Oracle's current Third Party Control Account documentation
defines No as not a control account; the exact storage mapping comes from code,
not the generic table reference's reserved-for-localization description. Do not
substitute Reference4/5 or AccountType. Generated example chart segment names
are evidence of the algorithm, never reusable tenant defaults.

FILTER_BALANCING_SEGMENT_VALUE calls
gl_additional_where_clause.gl_valid_flex_values(:Bind_ValidationDate, balancing_value)
= 'Y' on the segment labelled GL_BALANCING. The inspected function reads
GL_GLOBAL.context_ledger_id, context_ledger_le_id, context_le_id and
context_le_ledger_id. The rule is not a universal requirement that every
balancing value be explicitly assigned to the row's ledger:

| Actual Context | Source Behavior | Required Run Evidence |
|---|---|---|
| Ledger, legal entity and ledger/legal-entity contexts all null or zero | Return Y immediately | Positive evidence that this is the actual validation context; missing context data is not an unset context |
| Ledger context; BAL_SEG_VALUE_OPTION_CODE I | Require matching SEGMENT_TYPE_CODE B assignment in GL_LEDGER_SEGMENT_VALUES, status not I, within validation-date bounds | Current context, ledger option and applicable assignment/result; ledger ID alone is insufficient |
| Ledger context; option other than I | DECODE returns Y when the query produces a row | Preserve query/result semantics; do not manufacture a passed result from an unknown option or incomplete read |
| Ledger/legal-entity context present | Restrict assignments to that legal entity; sentinel -99 requires a nonnull legal entity | Preserve actual context, including the -99 branch; do not replace with all ledger assignments |
| Legal-entity context present | Requires legal-entity ledger context; evaluates GL_LEDGER_NORM_SEG_VALS with matching or null legal entity and corresponding ledger option/date/status predicates | Missing legal-entity ledger returns N; if ledger context is also set, the subsequent ledger branch overwrites the earlier result |
| No data found or any exception | Return N | Retain failed/negative result; never treat an exception as unrestricted |

Date comparisons are inclusive. Null start/end use 1950-01-01/9999-12-31;
null validation date uses the opposite upper/lower bounds as the package shows.
This function is distinct from gl_valid_flex_values_with_das: do not add the
latter's GL_CURRENT_ACCESS_SET_ID check to this rule. Normal authorization and
segment security still apply through their own selected routes.

The GL_GLOBAL accessors read four FND_GLOBAL session attributes and normalize
zero to null (gl_global.pkb lines 283–389). The suspense AM prepareSession calls
AccountUtil.resetCSSVSContext, which calls FUN_SVS_UTILS.reset_cs_svs_context;
that procedure resets FND data-security context, not these four GL attributes.
Do not interpret this separate security reset as proof of unset balancing
context. No documented GET for extracting these attributes was established.

The supported assisted result route below closes the context/result acquisition
gap without extracting or emulating session attributes: Oracle evaluates the
task's own constrained account search in its actual native context. Keep the
algorithm above as explanatory provenance, not an independent SQL execution
route. Generic REST results alone are not a substitute. Fully unattended
balancing validation is not claimed.

## Assisted Account Eligibility

This is an explicit preparation phase of this assisted skill, selected by the
invoking workflow. It is not an automatic UI fallback from a failed REST call.
The Task Hook only evaluates its recorded result; it does not launch a browser
from a reference_lookup node. With no fresh receipt, return MISSING, acquire the
result through this declared phase, then resume MSA.CHECK_ACCOUNT_ELIGIBILITY
after rechecking reference freshness. No new loader approval is introduced.

1. In the internal browser, open the selected environment's Setup and Maintenance
   task Manage Suspense Accounts. Select the resolved chart and wait for the
   actual table refresh. A changed dropdown label alone is insufficient.
2. Use the exact existing row for updates. For a create, an unsaved row may be
   used only after the ledger is positively resolved in the refreshed chart.
   A typed unresolved ledger name or an open Search and Select dialog is not
   resolved context. Do not alter Source/Category or DFF for an existing row.
3. Open Select: Account for that row. Enter/select the requested full segment
   vector using chart metadata. Search and wait for the native Search Results
   table to finish. Require one exact matching existing combination, preserving
   leading zeros and all enabled segments. Use the prior GET to bind its CCID
   and physical vector. Do not accept the prefilled account as new evidence.
4. Record target identity, TaskCode, exact chart/ledger/tuple and account
   fingerprint, principal/role scope, capture time, task-default validation-date
   mode, completed exact search result and source observation reference. Record
   context as oracle_native_not_extracted and balancing result as
   passed_by_native_task_search; do not report hidden context values or an
   independently observed PL/SQL return value. An exact result under the
   source-proven suspense filters is the evidence-backed eligibility inference.
5. Cancel the picker and task without Save or Save and Close. A picker OK is
   unnecessary; never accept/create a missing combination. Verify exit/discard
   state. Retain the receipt in the selected project's validation artifacts,
   not reusable skill files. Repeat per distinct account/context and after
   relevant target, principal, chart, ledger, account or validation-date changes.

No match is not proof that an account is globally absent: security, filters or
missing setup can hide it. Report ineligible/inconclusive with actual messages;
do not fabricate the reason or retry via import. Account-combination creation is outside this skill's scope. Return UNSUPPORTED
with missing_existing_account_combination; no preview/import or automatic
handoff to an unnamed workflow. A separate explicitly scoped task must finish
before a new request can resolve an existing combination.

On 2026-12-02 an inspected test environment displayed one exact existing account in the native
Search Results for a resolved existing ledger row; picker OK returned the same
account, then task Cancel discarded the inspection without saving. This is a
representative positive result, not blanket qualification of every export row,
a negative-case test, proof of raw session values or a successful import. The
earlier blank-row search without resolved ledger was inconclusive and is
superseded for this result route.

## BOSS / Spectra Selection

Oracle's current Quick Start documents the /api/boss/data/objects module/v1
family and requires OAuth for Spectra. A specifically documented BOSS lookup is
permitted when the selected resource and release expose the required fields,
match semantics and pagination. Route it through core.fusion-api.rest-api-client
and its boss-rest_client.py with configured boss_scope; do not use the ADF client
or translate ADF q/offset syntax into BOSS syntax. Record the selected exact
Oracle operation URL and returned field mapping before use. No GL-specific BOSS
replacement was verified in this maintenance, so the concrete default contracts
above remain the documented ADF GETs, not a guessed BOSS endpoint.

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Selected evidence | Verify receipt provenance, environment, current specification, freshness and affected scope. Acquire only the exact named export through its declared workflow when authorized. A failed read is never a zero match |
| Current values | Retain exact case, leading zeros and original identity selectors; do not silently trim or normalize business keys |
| DFF | Do not validate DFF and do not require DFF metadata or validation lookups. Transport/readback comparison does not establish domain validity |
| Resolver side effects | Local package/baseline evaluation is read-only. Live lookup nodes perform only declared GETs. Export-job creation and imports remain owned by the selected exporter/loader |
| Assisted UI result | Acquire only through the named procedure when explicitly selected. Task nodes evaluate the native receipt; they do not bypass failed API authorization or automate a hidden UI fallback |
| Authentication | Successful Describe metadata does not prove collection-data access. A direct browser collection read required API credentials during maintenance; retain auth/authz as failure, never empty data. Runtime uses the routed OAuth client |

## Evidence and Release Boundaries

Reviewed on 2026-12-02 using the internal browser. Applicability is Current Oracle
Fusion Cloud release; the developer confirms unchanged inspected implementation
through 27.04. Public Financials and FSM docs
were 26D; code was 27.01, with MigratorHelper from FSCORE_MAIN_GENERIC. The live
27.04 UI confirmed required headers and editability, but no import was run.
No environment-specific rows or populated exports are shipped with this skill.

| Evidence | Source | Establishes |
|---|---|---|
| Storage | https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/glsuspenseaccounts-10073.html | Required stored columns, actual lengths, ledger/CCID references, unique ledger/source/category key |
| Ledger | https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/glledgers-9829.html | Ledger Name length 30 and NUMBER(18) ledger/chart identifiers |
| Source | https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/gljesourcesb-10202.html | Source key/internal name lengths 25 |
| Category | https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/gljecategoriesb-10197.html | Category key/internal name lengths 25 |
| Account storage | https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/glcodecombinations-9826.html | SEGMENT1..30 VARCHAR2(25), CCID and chart identifiers |
| Ledger options | https://docs.oracle.com/en/cloud/saas/financials/26d/faugl/how-single-currency-journals-are-balanced.html | Enable Suspense and default suspense account belong to ledger options |
| Error reporting | https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/guidelines-for-troubleshooting-errors-from-setup-data-export-and.html | Warnings/errors, process summaries, business-object logs and row identifiers |
| Ledger GET | https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-ledgerslov-get.html | Exact ledger identity, category and chart fields; q and pagination |
| Chart GET | https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-chartofaccountslov-get.html | StructureInstanceNumber versus StructureInstanceId, chart code and enabled state |
| Source GET | https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-journalsourceslov-get.html | Internal/display identity only; runtime Describe confirmed no JeSourceKey |
| Category GET | https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-journalcategorieslov-get.html | Internal/display identity; runtime Describe confirmed no JeCategoryKey |
| Account GET | https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-accountcombinationslov-get.html | Fixed CCID/chart/enabled-date fields and supported primary-key finder; richer attributes require runtime Describe |
| Runtime Describe and Spectra | https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/Quick_Start.html | Describe discovery, Spectra /api/boss path family and OAuth requirement; no invented GL-specific BOSS path |
| GL lookup privilege | https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/Get_General_Ledger_Setups_Using_REST_API.html | GL_GET_GENERAL_LEDGER_SETUPS_USING_REST_SERVICE_PRIV covers journal source/category LOV reads |
| Control semantics | https://docs.oracle.com/en/cloud/saas/financials/26d/fausl/how-to-enable-third-party-control-account.html | No means not a control account; segment attribute changes require inheritance to combinations |

Within the task importer's model directory, service view SuspenseAccountVO.xml
declares non-updateable audit fields and read-only transient CcidSegments precision
255. The active SuspenseAccountEO.xml agrees with documented storage sizes;
the public PEO's larger precisions do not expand accepted storage. UI-model
SuspenseAccountVO.xml supplies KFF filters; EOImpl and VORowImpl protect the
existing Other/Other pair. Recheck latest Oracle documentation when maintaining
this skill; keep source-version provenance separate from compatibility decisions.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MSA.CHECK_PACKAGE | decision | 15 | evaluate_result | pass->MSA.RESOLVE_REFERENCES;blocked->MSA.HANDLE_ERROR | MSA.VALIDATE_INPUT | stop | Evaluate inspect_suspense_package against source/candidate and declared export receipts; no REST call or export-job creation |
| MSA.RESOLVE_REFERENCES | decision | 20 | reference_lookup | pass->MSA.CHECK_ACCOUNT_ELIGIBILITY;blocked->MSA.HANDLE_ERROR | MSA.CHECK_PACKAGE | stop | Run declared GETs, physical-map and Reference3 N checks; no browser acquisition from this node |
| MSA.CHECK_ACCOUNT_ELIGIBILITY | decision | 22 | evaluate_result | pass->MSA.CHECK_BASELINE;blocked->MSA.HANDLE_ERROR | MSA.RESOLVE_REFERENCES | stop | Evaluate verify_suspense_ui_eligibility against fresh native-task receipt from explicitly selected assisted preparation; missing receipt returns MISSING for acquisition/resume, never inferred passed |
| MSA.CHECK_BASELINE | decision | 25 | evaluate_result | pass->MSA.CHECK_DEPENDENCIES;no_change->MSA.NO_CHANGE;blocked->MSA.HANDLE_ERROR | MSA.CHECK_ACCOUNT_ELIGIBILITY | stop | Evaluate find_suspense_row using exact current receipt and resolved identities; pass for an eligible create or changed update; no_change only for an identical update excluding FSM-managed audit values, with DFF comparison limited to transport equality; blocked for unresolved/conflicting evidence |
