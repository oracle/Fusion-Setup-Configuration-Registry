# Reference Lookups

## Lookup Operations

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_ds_book | Before ledger/account resolution | Exact target and selected book code | Delegate read-only resolution to erp.financials.fixed-assets.manage-asset-books resolve_asset_book_existence, using its BOSS route and only its declared explicitly authorized export fallback | Exact BookTypeCode, BookClass, ledger identity and AccountingFlexStructure from permitted current reference evidence; no unrelated book defaults | Consume the owning resolver's exact-code match and complete target coverage; return the book's actual class and ledger/COA bridge for this task's dependency decision | book_exists, exact match count, book/class, ledger selector and AccountingFlexStructure evidence | Complete zero matches means missing. Missing required reference fields, many matches or failed/incomplete reads are unverified. Do not run book-create, book-definition comparison or DFF intake |
| resolve_ds_ledger | After book resolution | The ledger identity returned for the selected book, plus its accounting flex structure | GET /fscmRestApi/resources/11.13.18.05/ledgersLOV then chartOfAccountsLOV through the core client; exact resolved ledger predicate, then exact StructureInstanceNumber equal to its ChartOfAccountsId, complete paging | LedgerId, Name, LedgerTypeCode, ChartOfAccountsId; chart StructureInstanceNumber, StructureInstanceCode, enabled state and current GL application/flexfield reference mapping | Match one real ledger, not a ledger set. Reconcile ChartOfAccountsId to the book accounting flex structure; do not replace the book ledger with caller-supplied COA or another ledger sharing account text | Exact ledger and COA number/code, GL application/flexfield mapping, coherence result and eligibility date context | Zero, many, missing COA or conflicting book/ledger evidence blocks |
| resolve_ds_accounts | After book readiness; once per distinct supplied account/COA/date tuple | Selected book ledger/COA, customer-supplied full account and validation date | GET /fscmRestApi/resources/11.13.18.05/accountCombinationsLOV/describe and its COA-specific polymorphic metadata, then read-only accountCombinationsLOV calls through the core client using advertised fields | Complete returned account segments, combination identity, COA, AccountType, EnabledFlag, SummaryFlag, DetailPostingAllowedFlag and active-date bounds | Apply Account Resolution below to compare the exact supplied full combination; return evidence for Account Eligibility in ora_dependency_readiness.md | account_exists, exact match count, COA match, canonical returned segments and eligibility facts | Complete zero matches means the supplied account is absent in the selected COA; multiple exact matches or incomplete/failed retrieval is unverified. Business correction and technical-failure responses belong to ora_error_handling.md |
| resolve_ds_locations | Once per distinct location/structure/date tuple | Requested full Assets location and validation date | Delegate read-only resolution to erp.financials.fixed-assets.manage-asset-locations as scoped by Location Reference Handoff below | Structure code/number, full mapped segments, canonical Location value, existence, EnabledFlag, StartDateActive, EndDateActive and complete coverage | Consume the owning resolvers' exact full-combination match in the System Controls-selected LOC# instance; return identity and lifecycle evidence for this task's dependency decision | location_exists, exact match count, selected structure, canonical Location and lifecycle evidence | Complete zero matches means missing. Many matches or incomplete evidence is unverified. Do not run location-create, HR mapping or DFF intake |
| resolve_ds_person | Only a line explicitly assigns an employee | PersonNumber or EmployeeName/ListName, optional WorkEmail disambiguator and validation date context | GET /hcmRestApi/resources/11.13.18.05/publicWorkers/describe, then publicWorkers and its returned assignments child link through core.fusion-api.rest-api-client; apply Employee Resolution below | PersonNumber, PersonId, ListName, WorkEmail; assignment PrimaryFlag, PrimaryAssignmentFlag, WorkerType and current-date contract evidence when advertised | Apply Employee Resolution; resolve one exact person and return primary-assignment/effectivity findings for dependency readiness | Canonical PersonNumber and ListName, internal identity, selector and query coverage, primary-assignment/effectivity findings and supported import reference fields | No exact match or multiple exact matches returns missing_input with the clarification defined below. Failed/incomplete retrieval or unsupported mapping returns unverified. Skip entirely for unassigned lines |
| resolve_ds_existing | Before classification and parent read-back | Exact target and requested set Names | Complete populated FA_MANAGE_DISTRIBUTION_SET export through shared.setup-export.task-level-export | Header Name, BookTypeCode, Description, BeginDpis, EndDpis and every owned line with reference fields, percentages and person fields | Apply Existing State and Operation Classification below; do not filter only by requested book when proving global Name absence | Exact existing header and full line state, complete absence or differences | Template, failed/partial export, duplicate headers or orphan/ambiguous children is unverified; never infer absence from a template |
| resolve_ds_package | On the parent-prepared artifact after design approval | Exact task/target, approved delta, current same-task template and native artifact | Template/spec through shared.setup-export.task-level-export, then inspect the artifact supplied by the parent | Required members, exact ordered headers, encoding/BOM, attribute-name/type map, parent joins, dates and immutable artifact identity | Apply Observed FSM Contract; compare complete scoped rows against approved design | Verified task contract, parent/child shape and artifact fingerprint | Wrong task/target, missing member, orphan child, extra rows, incompatible types or unsafe archive blocks |

## Account Resolution

The business input is the customer's full account combination. The selected
book determines its ledger and COA; lookup metadata interprets the supplied
combination and compares it with an existing target record. Account eligibility
is owned by ora_dependency_readiness.md. Package encoding is a separate step in
Account Import Serialization and does not determine business-input validity.

Resolve the ledger through GET /fscmRestApi/resources/11.13.18.05/ledgersLOV.
Use an exact verified LedgerId or escaped Name predicate from the book result;
request LedgerId, Name, ChartOfAccountsId and LedgerTypeCode. Require one real
ledger (LedgerTypeCode L), with complete query coverage. Do not accept a ledger
set or a ledger selected independently of the book.

Resolve its chart through GET /fscmRestApi/resources/11.13.18.05/chartOfAccountsLOV
with q=StructureInstanceNumber=<ledger ChartOfAccountsId> and fields Name,
StructureInstanceId, StructureInstanceNumber, StructureInstanceCode, EnabledFlag.
Use onlyData=true, totalResults=true and supported limit/offset paging for both
LOVs. Require exactly one enabled chart and reconcile its StructureInstanceNumber
with the book's AccountingFlexStructure. StructureInstanceId is a separate identity
and must not replace StructureInstanceNumber.

Inspect GET /fscmRestApi/resources/11.13.18.05/accountCombinationsLOV/describe
for base fields and query contracts, plus the same endpoint with
polymorphicType=accountCombinationsLOV:<resolved StructureInstanceNumber> for
configured account attributes and delimiter. Use this metadata only to interpret
and match the supplied full combination; no natural-account label selection,
segment-value derivation or individual value-set creation flow is required.

Query the accountCombinationsLOV collection within that exact COA. Use supported
exact segment predicates when available. If dynamic segment predicates are not
accepted, retrieve the complete COA-scoped collection with supported paging and
compare every configured segment locally. A metadata-supported exact returned
combination-key query may recheck a candidate; compare all returned segments and
COA with the original business input. Preserve case and leading zeroes, respect
verified delimiter/escaping semantics, and never infer segment count or order
from an example. Record complete coverage of the selected matching scope.
Pass raw query parameters once to the core client for encoding.

Return the existing combination and its actual eligibility fields. The UI source
sets AccountUtil LG context and FILTER_BALANCING_SEGMENT_VALUE; the reviewed FSM
existing-account branch resolves COA plus physical segments and non-summary
state. Do not invent a separate ledger/security proof gate from undocumented
CF finder variables. Honor any explicit target validation rejection; privilege
or incomplete-response failures remain unverified, not invalid customer input.
The importer can create missing combinations internally, so target import
acceptance is not evidence that the combination existed before the request.

## Location Reference Handoff

Invoke only the read-only resolvers in Manage Asset Locations:
resolve_location_system_control, discover_location_kff_structure,
resolve_location_kff_combination and resolve_existing_asset_location, in that
order. They own System Controls export resolution, delegated KFF discovery,
physical segment mapping and complete BOSS/export combination retrieval.
Use their declared core/shared services and approval gates; do not reproduce
those lookup procedures here or enter their creation workflow.

Retain the selected structure, mapped physical segments, canonical Location,
match count, enabled/effective state, target and complete-coverage evidence.
A create-ready no-match result from the owning location resolver becomes
location_exists=false here; it does not authorize a new prerequisite.
Distribution Sets applies Location Eligibility in ora_dependency_readiness.md
to the returned evidence. Missing required lifecycle or mapping evidence remains
unverified rather than being filled from another structure or an alias.

## Employee Resolution

| Step | Lookup contract |
|---|---|
| Discover current fields | Inspect publicWorkers/describe. Require the supplied selector fields to be queryable and retain their exact names/types. EmployeeName is business input mapped to ListName; do not substitute DisplayName, reorder a name or use fuzzy matching. |
| Build exact query | Use PersonNumber for a supplied number or ListName for a supplied listed name. If both are supplied, require both on the same person. Add an explicitly supplied WorkEmail as an AND condition, not an alternative selector. Quote and escape each literal under the REST query grammar and pass raw query parameters once to the core client for encoding. |
| Retrieve complete scope | GET publicWorkers with q containing those exact predicates, fields=PersonId,PersonNumber,ListName,WorkEmail, totalResults=true and supported limit/offset paging until hasMore=false. Retain current target and filter/coverage evidence. Apply exact local comparisons to every supplied selector; a broad or ineffective filter cannot prove a unique match. Group lookups for the unchanged batch rather than querying each repeated line. |
| Resolve unique identity | One exact person supplies its returned PersonNumber and ListName. Use that canonical PersonNumber for subsequent reference preparation even when the user supplied only a name. Keep internal PersonId out of business input and previews. Supplied number/name/email must agree; never discard a conflicting selector to obtain a match. |
| Clarify no match | Return missing_input and request a corrected person number or the exact listed name; a supplied email may also need correction. Do not create a worker, switch selector type silently or infer that a failed request means the person is absent. |
| Clarify multiple matches | Return missing_input and ask for the employee's person number or work email. Retain the original name and add the answer to the exact query. Repeat the complete lookup and require uniqueness; never select the first person or the first person with a primary assignment. If the answer still matches multiple people, keep input pending. |
| Resolve assignment evidence | For a uniquely resolved person, follow only its returned same-origin assignments child link. Retrieve advertised PrimaryFlag, PrimaryAssignmentFlag, WorkerType and needed lifecycle fields with complete paging. Return those findings for the employee dependency decision; do not invent a finder or construct a child resource key. |
| Respect date semantics | The verified publicWorkers and assignments metadata describe active workers/assignments as of the current date. This proves current-date context only. A requested different as-of date needs an advertised, verified contract; otherwise return unverified. Assignment StartDate is not a person's or person's name effective-date range. Do not fill EffectiveStartDate1/EffectiveEndDate1 from it. |
| Map import fields | Use returned ListName directly. WorkEmail may disambiguate the REST lookup; it is not automatically the importer's primary EmailAddress. Fill optional email/date disambiguation columns only with verified semantic mappings. Keep permitted unused fields blank under the current task contract rather than inventing values. |

## Account Import Serialization

This section owns internal package encoding of an already validated account.
It does not construct or change the customer's business combination.

DistributionSetDefaultVO.DeprnCcidSegments is a SQL expression concatenating
physical GL SEGMENT1 through SEGMENT30, each followed by CHR(010). Map the
verified selected COA's configured/displayed segments to their actual physical
columns first, then serialize all thirty positions with actual LF characters,
including empty unused positions and the final LF. Preserve leading zeroes and
case. A display delimiter or only the configured segment count is not the FSM
wire representation. Use a CSV writer that quotes this multiline cell; parse
with a CSV reader, never by splitting file lines. The serialized field length is checked by ora_input_validation.md.

For native CSV input, decode and validate that same physical-position vector
against the selected COA and the verified existing combination. Do not reinterpret
literal backslash-n text as actual newlines or substitute a combination ID.
The display account stays business-facing; this wire value stays internal.

Resolve StructureInstanceCode1 from the one enabled chartOfAccountsLOV row whose
StructureInstanceNumber matches the selected ledger COA; do not substitute its
StructureInstanceId. Resolve the GL KeyFlexfieldCode and ApplicationShortName
from current exact-matching account/GL structure evidence. The source view joins
KEY_FLEXFIELD_CODE=GL# and the structure application to ApplicationPEO. A current
same-task export may corroborate this structural mapping only for the exact
resolved accounting structure; it must not supply unrelated account/default
values. If a required package mapping is unavailable,
report an internal artifact-contract gap. Do not mark the validated business
combination invalid or ask the customer for physical columns, internal IDs or
a different account to resolve an encoding issue.

## Existing State and Operation Classification

Index headers by exact Name globally; BookTypeCode is an immutable attribute,
not part of DistributionSetNameAltKey. Join every child using the exact qualified
parent Name. Reconstruct each line identity from account/COA, location/structure
and employee identity with null employee distinct from a value. The source
AltKey_PercentCcidEmployeeLocation actually contains DeprnExpenseCcid, EmployeeId,
LocationId and DistSetId, not UnitPercentage. Reject duplicate semantic line keys.

| Situation | What Happens |
|---|---|
| Create; Name absent in complete task scope | New candidate; continue line checks and design |
| Create; same Name and complete requested effect matches | Verified no change; no package/import |
| Create; Name exists with different book/header/lines | Conflict; report differences and require an explicit supported update; never upsert silently |
| Update; exact Name exists and book unchanged | Header Description/date or percentage changes to existing exact-key lines may be proposed from the complete current owned state; preserve omitted rows/fields |
| Update; Name absent | Block; never convert Update to Create |
| Rename, book move, deleting/replacing/rekeying lines or clear-all | Outside the verified maintenance contract; require a separately supported plan, not an inferred create or delete |
| Validate/compare | Return comparison results without package creation; completed comparison does not imply equality or a mutation |

The importer resolves header AltKey_Name, resolves location from Location plus
StructureInstanceCode, derives the account COA from ApplicationShortName,
KeyFlexfieldCode and StructureInstanceCode1, resolves account segments, updates
line alternate keys, then calls MigratorHelper.readXML. Do not confuse the two
similarly named structure fields or expose numeric IDs as user inputs.

## Observed FSM Contract

Verified from a completed same-task template export on 2026-12-02; target release
11.13.27.01.0. These generic schema facts do not establish target records.

| CSV member | Exact ordered header |
|---|---|
| FA_DISTRIBUTION_SET.csv | Name, BookTypeCode, BeginDpis, EndDpis, Description |
| ORA_FA_DISTRIBUTION_SET_DEFAULT.csv | FA_DISTRIBUTION_SET.Name, EmailAddress, StructureInstanceCode, Location, ListName, PersonNumber, EffectiveStartDate1, EffectiveEndDate1, KeyFlexfieldCode, DeprnCcidSegments, UnitPercentage, StructureInstanceCode1, SysEffectiveDate, EffectiveStartDate, EffectiveEndDate, ApplicationShortName |

Both CSVs are UTF-8 without BOM. Retain both plus unchanged
ASM_SETUP_CSV_METADATA.xml. Map XML attribute types by name, not XML-list position:
header BeginDpis/EndDpis and detail effective-date fields/SysEffectiveDate are
dates; UnitPercentage is decimal; other business attributes are strings. The
qualified child Name is the parent reference. StructureInstanceCode is the
Assets location structure; StructureInstanceCode1 is the GL accounting structure.
KeyFlexfieldCode and ApplicationShortName belong to the account context and must
come from the resolved GL structure/application metadata. Blank employee columns
are not a request to create people. Service-view joined-field IsNotNull flags
must not make optional employees mandatory. No Distribution Sets DFF or translation
member exists in this contract; the LocationVVO AttributeCategoryCode projection
is not a Distribution Sets DFF registration.

## Parent Read-Back Criteria

After terminal import success, require a fresh complete same-task export with one
exact Name header and the approved book, Description and DPIS range. Compare the
entire approved owned line collection, not just its total: percentages as exact
decimals; account plus COA, location plus structure, and employee identity and
requested disambiguators. Detect missing, extra and duplicate lines and every
field difference. Return results to the parent; accepted submission is not
verified completion.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DS.RESOLVE_CONTEXT | decision | 20 | reference_lookup | resolved->DS.CHECK_BOOK;missing_input->DS.REQUEST_CONTEXT;unverified->DS.HANDLE_ISSUES | DS.VALIDATE_INPUT | stop | Run resolve_ds_book, resolve_ds_ledger and resolve_ds_existing in that order. |
| DS.RESOLVE_LINES | decision | 40 | reference_lookup | resolved->DS.CHECK_LINES;missing_input->DS.REQUEST_LINE_INPUT;unverified->DS.HANDLE_ISSUES | DS.CHECK_BOOK | stop | Run applicable account, location and explicit-person resolvers; reuse complete unchanged-batch evidence by exact context tuple. |
| DS.CLASSIFY_OPERATION | decision | 60 | evaluate_result | change->DS.APPLY_DEFAULTS;unchanged->DS.MATCHED;comparison_complete->DS.MATCHED;conflict->DS.HANDLE_ISSUES | DS.CHECK_LINES | stop | Apply Existing State and Operation Classification using complete header and owned-line evidence. |
| DS.CHECK_ARTIFACT | decision | 90 | reference_lookup | verified->DS.FINAL_READINESS;unavailable_or_invalid->DS.HANDLE_ISSUES | DS.ENFORCE_DESIGN | stop | Run resolve_ds_package on the parent-prepared native artifact under the parent design-approval workflow. |
