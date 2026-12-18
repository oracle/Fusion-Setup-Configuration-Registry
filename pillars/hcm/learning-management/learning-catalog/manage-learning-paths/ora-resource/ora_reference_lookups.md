# Learning Paths Reference Lookups

All calls in this file are read-only and target-scoped.

## Packaged reference contract

Manage Learning Paths belongs to Learning Catalog and uses `learningPaths`.
This routing identity does not establish a live Data Loader registration.
Through the declared Core client, inspect the selected target's
`/hcmRestApi/resources/11.13.18.05/learningPaths/describe`, then resolve current
loader metadata, enabled lookup values and exact existing-item identities.
The rules below are the packaged lookup contract. Validate advertised finders,
queryable fields and selected methods before use; mismatches block the affected
operation rather than triggering a private documentation lookup.

The fresh root finders are PrimaryKey, findByLearningItemId, and
findByLearningItemNumber. The earlier RowFinder instruction is superseded.
The root learningItemTitle is queryable. The bounded exact-title GET contract
also supports existing-parent update discovery through learning_path_identity.resolve
under the Title Search Policy below; unsupported literal escaping remains blocked.
Collection metadata advertises get, create and upsert; item metadata advertises
get, update and delete for the parent, activitySections and nested activities.
This observation does not expand the supported operation policy or certify
loader registration, child eligibility, reconciliation or mutation privileges.


## Required new-path duplicate-title resolver

`learning_path_duplicate_check.collect_observation` reads current-target Describe
and then GET `/hcmRestApi/resources/11.13.18.05/learningPaths` through the core
REST client with one `q` parameter `learningItemTitle='{exact title}'`,
`fields=learningItemId,learningItemNumber,learningItemTitle,learningItemStatus`,
`onlyData=true`, `limit=100`, and `offset=0` (advance by returned count).
Describe must advertise collection GET and queryable learningItemTitle.
No status filter applies. Require exact returned titles, valid distinct IDs and
numbers, consistent count/offset/limit/hasMore, and a final `hasMore=false`.
The task caps collection at 20 pages and 30 seconds. An in-flight request uses
core transport timeout; if it exceeds the overall budget, its result cannot pass.

Preserve title case, punctuation and Unicode. Apostrophe/backslash escaping is
not verified: stop these titles rather than inventing literals. A query error,
non-exact returned title, unavailable/denied read or incomplete pagination leaves
the check unverified. Zero complete matches means no *accessible exact-title*
path found at that time. It does not establish case-insensitive/near-title
uniqueness, hidden records, or atomic duplicate prevention.

Present every existing match before final load approval. A match blocks creation
unless the user selects another title or explicitly requests a new same-title
path against the complete current match set. Keep that decision in the bound
request and approval preview. Do not select or mutate an existing match by title.
The final creation check consumes the current core Data Loader session's
captured records through `learning_path_duplicate_check.validate_records` and
compares the selected root POST title with the checked intent. For bulk loads,
use per-path import keys and complete batch capture coverage as described in
[interactive final validation](../references/interactive-final-validation.md).
Keep all other loader gates; no saved preflight envelope or ZIP is required.

## Executable activity-title resolver

For a new path with existing-item activities, the foundation collector selects
`../scripts/learning_path_activity_resolver.py`. It resolves each spreadsheet
row's exact `title` and `type`, retaining both existing learningItemId and
learningItemNumber. A Course first uses the declared learningCourses
exact-title GET. Both types then use findItemsToAddToLearningPath, matching
exact title/type across a complete bounded selector result. Resolve the
existing item into elearnId; never put its number into activityNumber.

For title resolution, the packaged selector body permits `query` containing
the typed learning-item title. Preserve its fixed Course/Self-Paced/Event and
Active/Draft filters. Use the original body for an unfiltered candidate list;
do not invent additional filters, limits or finders. Reject learning-item IDs
already chosen elsewhere in the path. Validate the target response and require
one exact title/type match across complete bounded results. Invalid or
incomplete responses block resolution; no local UI checkout is required.

The collector uses the existing core REST client with framework version 9.
At most 20 pages and 30 seconds per selector search are local bounds. Complete
paging and one exact typed match are required; missing/partial results never
prove absence or uniqueness. Owner/selector identities must agree for Courses.
Evidence is bound to the request, principal, target and Run Book and expires
under the existing foundation policy. Only selection is satisfied by this
resolver; component mapping, temporary-key correlation, graph validation,
Task Hook and the one exact load approval remain separate.

## Executable create-value resolver

Use `scripts/learning_path_lookup_resolver.py` from the Learning Catalog directory,
as invoked in [the lookup guidance](../references/source-review.md). It delegates
GETs to the existing core REST client. Status and visibility ResourceLOV
declarations select `FscmRestApi`, even when the parent uses `hcmRestApi`.
Compact Describe may omit that connection; the reviewed mapping covers only
these two exact fields. Conflicting metadata blocks rather than probing bases.

Require exact lookup-type/code membership across all LOV pages, then GET
`/fscmRestApi/resources/{version}/commonLookups/{LookupType}/child/lookupCodes/{LookupCode}`
for `EnabledFlag`, `StartDateActive`, and `EndDateActive`. The LOV response need
not expose these fields. Missing detail evidence blocks; explicit null dates
are open-ended and non-null boundaries are inclusive. Preserve explicit Draft
status and separate role, privilege and lifecycle-transition checks.

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| read_learning_path_describe | Before target contract validation; refresh after environment or release changes | Selected environment and REST version | GET /hcmRestApi/resources/{version}/learningPaths/describe through core.fusion-api.rest-api-client | Resources.learningPaths attributes, collection/item actions and finders, children, LOV declarations, links and DFF contexts | Require the selected target and exact resource; resolve every requested field at its canonical parent or child path; retain method, type, mandatory, allowChanges, updatable, maxLength and default metadata | Current target schema, supported read/write methods, exact finder parameter names, field constraints, child hierarchy and evidence fingerprint | Block affected mapping on missing resource, incompatible contract or unreadable metadata; do not probe another target or invent a route |
| resolve_learning_path_publisher | Create or explicit Publisher selection | Supplied Publisher code or meaning and selected target | Core Apps Common Lookups; follow Publisher resolution below and references/publisher.md | Enabled current codes and meanings | Resolve uniquely; preserve valid explicit choices; default omitted or invalid selection as documented | Validated Publisher code and warning for invalid explicit selection | Block failed or incomplete lookup evidence |
| resolve_learning_path_activity_title | A section activity is added or replaced using an existing learning-item title, including spreadsheet intake | Exact supplied activity learning-item title and requested item type when known; selected environment and signed-in principal | For a Course, GET /hcmRestApi/resources/{version}/learningCourses with one core REST query parameter q=learningItemTitle='{title}'; for Self-Paced, Event or untyped intake, only the separately declared selector-title route below; use core.fusion-api.rest-api-client | items[].learningItemId, learningItemNumber, learningItemTitle, learningItemType and learningItemStatus; returned collection paging and item links | Compare returned titles exactly; require one distinct usable ID/number with complete consistent filtered results before unique title resolution; Course existence is separate from availability to add to a Learning Path | Selected item ID, number, title, type and status, observed match count, target, owner resource and completeness evidence; bind the resolution to its parent path and section | Zero exact matches in complete Course results means no accessible Course with that exact title, not no learning item of any type; multiple matches need explicit ID/number selection; partial or failed reads leave absence/uniqueness unverified |
| verify_learning_path_activity_selection | A resolved existing learning item is proposed for addition or replacement as a section activity | Exact resolved learningItemId and learningItemNumber; selected target and authenticated specialist | Fixed read-only POST /hcmRestApi/indexSearch/learningItemSearches through core.fusion-api.rest-api-client using the Activity selection request below | items[].learningItemId, learningItemNumber, learningItemTitle, learningItemType and learningItemStatus; count, limit, offset, hasMore and totalResults | Require one returned record matching both resolved ID and number with consistent type/status; a positive exact-identity match establishes selector availability without requiring title uniqueness across the entire catalog | Target-bound availability evidence for the resolved identity; retain section and row binding separately from write readiness | A Course owner match alone does not pass this check; no selector match in complete results means not available under these filters, with exclusion reason unknown; absent matches in partial pages remain unverified |
| resolve_learning_path_audience | Private User Group or Person selection | Request-bound path number, group/person selections and current schema | learning_path_audience.collect and plan(schema=audience_schema); read-only foundation routes | Exact Private specialization, active processed groups or one accessible publicWorkers PersonId resolved by PersonNumber/DisplayName/WorkEmail, current permission and standalone loader metadata | Follow references/catalog-visibility-and-audience.md; skip existing links and reject duplicates | Missing association rows for Core Data Loader; independent readback after success | Block ambiguous groups/people, stale evidence, denied access or unsupported registration; no direct REST writes |
| resolve_learning_path_section_status | New section creation | Proposed section status and current target | Core REST commonLookupsLOV with LookupTypeFinder;LookupType=ORA_WLF_LI_STATUS and current code detail | Exact ORA_ACTIVE lookup code, EnabledFlag and active dates; current Describe and loader fields | Follow references/section-status-source.md; keep parent status independent | Validated ORA_ACTIVE for the new section only | Block missing, disabled, expired or unsupported values |
| resolve_learning_path_preflight | Task, operation and target known; repeat final checks before loader approval only when evidence or scope changes | Active Run Book, signed-in principal, operation, selected rows, parent/child scope and final artifact | Catalog-local scripts/catalog_preflight.py --request with --execute-read --project-root for supported reads; references/preflight-contract.md; existing foundational routes only | Identity and exact roles/audit, CAP/object scope, loader permission, conditional profiles/references and deployed DFF metadata | Assess task-owned contracts; no GET, Describe, role name guess, caller verified flag or compiled registry proves write access | satisfied, missing, unverified, not_applicable, unsupported or loader-access-only assessed with source/time/scope/next action; assessed never verifies grants | Preserve proposals and independent rows; block exact execution approval for required unresolved checks |
| resolve_learning_path_duplicate_title | Every new Learning Path creation | Exact proposed title, current target and signed-in principal | learning_path_duplicate_check.collect_observation through catalog_foundations.collect; Describe then filtered learningPaths GET | learningItemId, learningItemNumber, learningItemTitle, learningItemStatus and complete paging | Exact title, all accessible statuses, complete bounded pages; final captured root POST title must match | Request-bound duplicate matches or verified accessible absence; explicit create-another decision when matches exist | No export fallback; incomplete or unverified reads block the affected create before approval; never convert create to update |
| resolve_learning_path_identity | Duplicate checking, non-create planning, or readback | Exact learningItemNumber preferred; learningItemId or inputs.current_title when available | For title-only update discovery use learning_path_identity.resolve under Title Search Policy; otherwise GET /hcmRestApi/resources/{version}/learningPaths with finder=findByLearningItemNumber;learningItemNumber={number}, finder=PrimaryKey;learningItemId={id}, or finder=findByLearningItemId;pLearningItemId={id}; pass finder as one core REST --query value and follow the returned item link | learningItemId, learningItemNumber, learningItemTitle, learningItemType, learningItemFormat, learningItemStatus, learningItemVisibility, learningItemLastModifiedDate, learningItemDeepLink, learningItemSelfEnrollmentURL, publication, validity, renewal, due, reassignment, and assignment status fields; links | Require exactly one number or ID match for an existing path; create stops on an exact-number duplicate; title discovery requires complete exact matches and number/self-link reverification | Exact identity, parent state, item link, and normalized fingerprint | Stop the affected row on zero or multiple required matches; report duplicate create evidence |
| resolve_learning_path_existing_graph | Existing path validation, update, activation, deletion, or reconciliation | Returned item link from resolve_learning_path_identity | Follow the returned item link and request activitySections, nested activities, metrics, userActionHints, and whereUsed | Section IDs, numbers, statuses, order, completion rules, predecessor fields and activities-required; nested activity IDs, numbers, order, predecessor fields, elearn identity/status/type/format and activity status; metrics; hints; whereUsed | Require one complete snapshot; every predecessor must resolve inside the grouped path; fingerprint normalized order, membership, edges, usage, metrics, and last-modified evidence | Current manifest, graph, statuses, usage, learner-impact evidence, and fingerprint | Stop on missing children, duplicates, dangling edges, self-reference, cycles, or changed evidence |
| resolve_learning_path_change_request | A returned asynchronous change request is reconciled | Returned item link and exact changeRequestId | Follow the returned learningPaths item link to changeRequests | changeRequestId, status, processingStatus, processingStatusMeaning, reconcileLastRunProcessId, reconcileLastRunProcessDate, reconcileStartDate, reconcileEndDate, reasonCode, and reasonCodeMeaning | Require one exact change request; poll only while its documented processing status is nonterminal | Processing status, sanitized process identifier, dates, and reconciliation outcome | Stop on zero or multiple matches, undocumented status, failure, or timeout |
| resolve_learning_path_lifecycle_values | Create, activate or retire | Current and requested learningItemStatus | GET fscmRestApi/resources/{version}/commonLookupsLOV?finder=LookupTypeFinder;LookupType=ORA_WLF_ELEARNING_STATUS; then GET commonLookups code detail as described above | LookupCode, Meaning, enabled status, validity, and lookup type | Require one exact current enabled target value and an supported transition; the executable helper covers create values only | Validated target status and enabled/date evidence; role and transition checks remain separate | Stop on a missing, disabled, expired, ambiguous, or transition-ineligible value |
| resolve_learning_path_visibility_values | Create or visibility validation | Exact approved learningItemVisibility | GET fscmRestApi/resources/{version}/commonLookupsLOV?finder=LookupTypeFinder;LookupType=ORA_WLF_SS_LI_VISIBILITY; then GET commonLookups code detail | LookupCode, LookupType, EnabledFlag, StartDateActive, EndDateActive | Require exact membership and enabled/date evidence; retain CAP, security and audience checks | Validated visibility without changing the proposed code | Stop on missing, disabled, expired or ambiguous evidence |
| resolve_learning_path_loader_registration | Any create or update mutation is proposed | Exact business object learningPaths, target environment, and selected create or update operation | Resolve current business-object registration and paginated template, component, attribute, and supported-operation metadata through core.data-loader | Registration discriminator, exact business object, template, components, writable attributes, supported operation, and metadata fingerprint | Require exactly one current learningPaths registration and a template/component/attribute contract that supports the selected operation; assess each selected scalar payload with scripts/catalog_component_contract.py using the full canonical Describe and core-resolved schema; resolve full component ancestry, exclude unverified Community content tabs, preserve Path section nesting and never drop unmapped requested fields | Registration discriminator, template, components, writable attributes, operation, and fingerprint | Block the mutation on no or multiple registrations, missing metadata, or unsupported operation; Direct REST is allowed only for a separately named exception whose loader operation is proven unsupported |
| resolve_learning_path_cap | A CAP reference, private access, default CAP, or unified listing prerequisite applies | Exact profile number or name; selected target; intended administrator | hcm.learning-management.learning-catalog.manage-catalog-administration-profiles read workflow via cap_workflow.execute; its shared REST preflight, exact lookup and profile inspection only | Profile number, name, description, status, visibility, system-default and processing status where supported; completeness and target evidence | Require one exact accessible profile from the same target with usable active/processing state; a default requires the verified system-default flag; incomplete pagination or missing status never proves readiness | Exact CAP identity, verified status/visibility/default facts, timestamp and read outcome; contributor authorization and learner audience remain separate evidence | Block the affected dependency on missing, ambiguous, incomplete, stale or unusable CAP evidence; delegate explicit CAP changes to the CAP owner without broadening its supported operations |
| read_learning_path_profile_options | Before proposal or execution when a profile trigger in Design Rules applies; after each approved profile change | Exact triggered code from ORA_WLF_SINGLE_CATALOG_LISTING_REDWOOD, ORA_WLF_ENABLE_REDWOOD_LEARNING_PATHS, ORA_WLF_SS_CATALOG_SEARCH_MODE; target, intended user and configured scope | Through core.fusion-api.apps-common.profile-options: GET /fscmRestApi/resources/{version}/profileValues; GET profileOptions/{ProfileOptionName} and its documented value child when configured scope or a change must be verified | ProfileOptionName, ProfileOptionValue, enabled/updatable level flags, configured scope and value, current-session effective value, returned links and timestamp | Require one complete exact-code result in the correct target and scope; absent or ambiguous required values block; never substitute a similar code. Effective current-session values alone do not prove Site configuration or another administrator access | Applicable code, scope, configured/effective values, satisfied/change-needed state, timestamp, and readback; source prerequisite evidence remains separately required | Block only the dependent operation on unreadable, missing, ambiguous, wrong-scope or stale evidence; do not default a missing value to Y |
| resolve_learning_path_activity_access_values | A creation workbook needs access dropdown choices, or an activity access rule is supplied or changed | Selected target, UI locale/revision, lookup type ORA_WLF_ACT_SEQUENCE_TYPE and requested label/code when selected | GET the source-observed learningLookupsLOV browser route below with finder=findByLookupTypeAndContext;lookupType=ORA_WLF_ACT_SEQUENCE_TYPE, onlyData=true, fields=lookupCode,meaning, limit=25 and offset=0; use the shared core REST client; attempt the documented relative route as part of preflight when fresh evidence is absent | lookupCode and meaning plus any returned collection paging/links | Build the dropdown from complete returned code/meaning pairs; resolve each selected label to one exact code; labels are locale-specific and are not write values | Workbook access dropdown meanings with retained lookupCode mapping; selected activityCompletionAccessRequirement code, target/locale, evidence time and completeness; access predecessor intent remains separate | First attempt the declared GET; a failed read, incomplete pages, duplicate codes/meanings or missing selected option leave the mapping unverified; never invent a code or probe a replacement route |

## Lookup Execution Rules

### Publisher resolution

`resolve_learning_path_publisher` uses Core Apps Common Lookups and complete
`commonLookups/ORA_WLF_PUBLISHER/child/lookupCodes` results from the logged-in
target. Apply [Publisher policy](../references/publisher.md): default
`ORA_LEARNING_DEPT`, map valid explicit meanings/codes to enabled current codes,
or warn and continue with the default for an invalid explicit selection. A failed
read is not an invalid user selection. Never write a display meaning as the code.

For resolve_learning_path_loader_registration, also inspect exact template
headers and component attributes for AttributeMapKeyReferenceType,
ReferenceIntObjName and UserKeyAttrNames. Reconfirm the registered foreign-key
columns linking section to path and activity to section, including any declared
user-key alternative. Read the current component ParentBusObjFileDiscriminator
chain and writable Describe constraints; a header alone is not a parent-key
mapping. Record same-load generated section-ID propagation as unresolved until
an authoritative registration/adapter contract or accepted loader/readback
evidence establishes it. Do not infer it from the browser's nested JSON or
from the mere presence of activitySectionNumber in the activity template.
new path, section and activity
numbers are server generated. Validate omission and generated-key propagation
through the selected loader contract; missing caller numbers are not an input
error. Resolve existing Course/Self-Paced/Event Item identity separately for elearnId.

### Observed parent-key mapping

Current owner-collected registration/template metadata
confirmed the full learningPaths/activitySections/activities ancestry and the
following mappings. These are dated target observations to revalidate through
the registration resolver, not fixed tenant registration IDs or live approval.

| Child component | Parent component | Parent ID column | Declared parent user key | Key metadata |
|---|---|---|---|---|
| activitySections | learningPaths | learningItemId | learningItemNumber | ID: ORA_PARENT_SURROGATE_KEY, PARENT, UserKeyAttrNames=learningItemNumber; number: ORA_FOREIGN_KEY, FOREIGN_USER_KEY_EXCLUDE |
| activities | activitySections | activitySectionId | activitySectionNumber | ID: ORA_PARENT_SURROGATE_KEY, PARENT, UserKeyAttrNames=activitySectionNumber; number: ORA_FOREIGN_KEY, FOREIGN_USER_KEY_EXCLUDE |

The current template includes both columns for each relationship. This
supersedes the earlier observation that a section-number parent-key alternative
was not declared. Neither these mappings nor the browser's nested arrays
establish same-load grouping when all new parent IDs/numbers are omitted.
Require target-scoped runtime evidence for generated-key handling.

The October 8, 2026 published-template readback exposes PathImportKey on
learningPaths; PathImportKey and PathSectionImportKey on activitySections;
and PathSectionImportKey on activities. These custom Object/ParentUserKey
fields supersede the older finding that this registration had no temporary
correlation alternative. Do not add generic SourceSystemId/SourceSystemOwner
columns. The saved registration excludes each own temporary key from the
resource payload; borrowed parent keys are relationship metadata. Actual
payload exclusion and generated identity correlation are separate runtime checks.
The approved October 8 submission created one path, two sections and two
activities in one load with all new IDs/numbers omitted. Complete exact-ID
readback and returned parent links verified five distinct generated identities,
both section-to-path links, both activity-to-section links and existing-item
references. This confirms correlation for that published target registration;
it is not a readiness override for another target or registration. The outbound
Learning REST payload was not exposed, so temporary-key transport exclusion
remains unverified. Absence of these keys from readback does not prove it.
IntKeySupported=No describes generic integration-key support, not the absence
of these custom registered user keys. Fresh attribute MandatoryStatus may
still report Yes for the six generated identities despite saved
MandatoryOnCreate=N; do not infer caller requirements from that flag alone.

| Situation | What Happens |
|---|---|
| A create or update mutation is requested | Run resolve_learning_path_loader_registration before preview and execute the supported mutation through core.data-loader; do not substitute Direct REST automatically |
| Read-only validation or an explicitly empty Draft is requested | Use the confirmed target contract without requiring an unrelated new-activity provider |
| A row supplies a Course title for a section activity | Run resolve_learning_path_activity_title through the Course owner GET first; retain the exact resolved identity; do not scan the broad selector just to establish Course existence |
| A row supplies a Self-Paced, Event or untyped activity title | Use only the declared selector-title route or a separately source-confirmed owner title query; a Course result cannot establish uniqueness across learning-item types |
| A resolved item is proposed for addition or replacement | Run verify_learning_path_activity_selection as its own declared availability step; do not substitute it for a failed Course owner lookup. Stop only that row while required relationship, eligibility, component or privilege evidence remains unavailable |
| A creation workbook offers access choices or an activity access option is selected | Run resolve_learning_path_activity_access_values through the declared read step; use its returned meanings as the workbook dropdown and retain the exact code/meaning evidence for selection mapping. The documented core GET is selected automatically when evidence is missing; validated success confirms the target route, but does not establish portability, write permission or enabled/date fields |
| A grouped graph is supplied | Resolve the current graph when applicable, then reject duplicate, dangling, self-referential, direct-cycle, and indirect-cycle edges |
| A change request is returned | Poll only the documented changeRequests child and do not generalize it to unrelated writes |
| A collection returns an item | Follow its returned item link; never construct the opaque item hash |
| Lookup evidence changes after preview | Invalidate the manifest and approval and rebuild both |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LPT.RESOLVE_REFERENCE | decision | 3 | reference_lookup | resolved->LPT.APPLY_DEFAULTS;not_required->LPT.APPLY_DEFAULTS;blocked->LPT.HANDLE_ERROR | LPT.CHECK_DEPENDENCIES | stop | An applicable documented Describe, identity, activity-title resolution or selection availability, graph, lifecycle, usage, or change-request lookup is required |

## Course title existence and identity

Prefer the exact-title owner query
when the existing activity learning item is a Course:

```text
GET /hcmRestApi/resources/11.13.18.05/learningCourses
query parameter: q=learningItemTitle='Example Course'
```

Pass `q` as one query argument to the selected core REST client so that it
encodes spaces and other URL characters. Use the active target and supported
REST version. Do not embed a title in a shell command or concatenate an
unencoded URL. On first use,
confirm that the target accepts the query and returns the expected Course
identity/title fields and collection paging; a query error, malformed response
or nonmatching returned title is unverified, not a zero-match result.

The supplied title example contains no quote or escape characters. Do not
invent literal escaping for titles containing apostrophes, backslashes or
control characters; use an exact item ID/number until that syntax is confirmed
from an approved source. URL encoding alone is not REST query-literal escaping.

Check returned `learningItemTitle` for exact equality. Preserve title case,
punctuation and Unicode. Zero exact results from a complete filtered collection
means no matching Course accessible to this principal in this environment;
one distinct result supplies the Course's ID/number; multiple distinct Courses
with the same title need explicit selection. Follow returned paging until
hasMore is false before claiming absence or uniqueness, within the workflow's
read budget. Do not require the index-search-only totalResults field from a
Course response or invent undocumented pagination. A positive exact result
can establish existence even when uniqueness remains unverified.

This query has no status predicate: a matching Course can exist without being
Active or Draft or available to add to a path. Preserve its returned status
and run verify_learning_path_activity_selection when an addition/replacement
is proposed. Do not silently append a status filter to the existence query or
turn an existing but unavailable Course into an absent one.

The endpoint covers Courses only. Do not replace learningCourses with
learningSelfPacedItems or learningPaths and assume the same title query is
supported. When the activity type is unspecified, ask the user to select the
type or use the declared selector-title route. The separately declared new-path
duplicate check above has its own Describe and paging checks; a Course match alone cannot
disambiguate a title shared with a Self-Paced item.

## Activity selection request

Resolve existing learning items
available to add under a Learning Path section. The exact finder is
`findItemsToAddToLearningPath`; this is a read-only search POST, not an activity
create. Use the selected Fusion origin with the relative endpoint above; never
hardcode a host or send its token to another environment.
Complete the task's existing identity/access and target checks before the
lookup. Delegate transport and authentication to the selected core REST client.

Use this body for the distinct selector-availability step after owner identity
resolution, or the previously supplied selector-title route for Self-Paced or
untyped intake. Never use it as a fallback for an owner-query error. Preserve
the supplied body for the initial request:

```json
{
  "securityFilters": {"type": "SPECIALIST"},
  "finder": {"name": "findItemsToAddToLearningPath"},
  "displayFields": [
    "learningItemId", "learningItemNumber", "learningItemType",
    "learningItemTypeMeaning", "learningItemTypev2", "learningItemTitle",
    "learningItemTypeMeaningv2", "learningFormatMeaning", "eventTimezone",
    "offeringEventStartDate", "offeringEventEndDate", "eventTimezoneId",
    "liShortDescription", "learningItemStatus", "learningItemCoverArtLocation",
    "learningItemTrailerLocation"
  ],
  "filters": [
    {"name": "learningItemType", "terms": ["ORA_COURSE", "ORA_ELEARNING", "ORA_EVENT"]},
    {"name": "learningItemStatus", "terms": ["ORA_ACTIVE", "ORA_DRAFT"]}
  ],
  "offset": 0
}
```

The supplied request lists available candidates; it does not specify a title
query. Do not add an invented title filter, `q`, `searchFields`, limit,
or different finder. The source-confirmed title-resolution mode above may
add `query` exactly as the Learning Path dropdown does. Compare the supplied title to returned `learningItemTitle`
values exactly, preserving case, punctuation and Unicode. A blank title needs
correction; similar or partial text is not an exact match.

### Response contract and completeness

The JSON response contains an `items`
array and integer `count`, `limit`, `offset`, and `totalResults` values, plus
boolean `hasMore`. The first page has offset 0, count/limit 25 and hasMore true;
it does not prove a complete result set. Each candidate supplies numeric
`learningItemId` and string `learningItemNumber`, `learningItemTitle`,
`learningItemType`, and `learningItemStatus`. These identity fields are common
to the returned records; descriptive, media and event fields vary or may be
absent. Match using the identity fields, not a display-type alias or UI link.
Do not copy real item records, deep links or the full response into reusable
skill files, diagnostics or project artifacts.

For each page, require an object with an `items` array of objects; nonnegative
integer offset/count/totalResults, a positive integer limit, and boolean
hasMore. Reject missing or malformed metadata, count differing from the array
length, count exceeding limit, or offset plus count exceeding totalResults.
Validate returned candidate identities and the supplied type/status filters.
Keep limit and totalResults consistent within a collection run; reject repeated
or conflicting identities, an unexpected offset, a changing total, or an empty
page with hasMore true.

While hasMore is true, issue the next page of the same fixed search with
`offset = returned offset + returned count`. Retain the finder,
security/type/status filters and display fields. Do not add an invented limit. Only the source-confirmed title query
mode above may add the query field. A terminal page requires hasMore false and offset plus count
equal to totalResults, with the number of distinct collected records equal to
that total. Treat any inconsistency as incomplete, not a verified absence or
unique title.

Keep collection bounded by the active workflow's read budget; if no tighter
budget is declared, use at most 20 pages and 30 seconds overall as local
orchestration limits, not Oracle API limits. Do not scan the full tenant after
that bound. Budget exhaustion, failed reads or partial paging leave title
absence and uniqueness `unverified`. A positive exact candidate may still be
reported as found in the observed pages, explicitly without a unique title
resolution. Ask for an exact item number/ID or a separately source-confirmed
efficient title-search contract when the full set cannot be collected. No
automatic search POST replay is added; retain the transport/retry rules.

For selector-title intake, interpret the evidence as follows:

- Zero exact matches: report that the title was not found among candidates
  available to the signed-in specialist with the supplied type/status filters.
  Request a corrected title or an exact item number/ID; do not create a missing
  learning item or claim it does not exist elsewhere in the catalog.
- One distinct match with complete paging: retain its `learningItemId`, `learningItemNumber`,
  `learningItemTitle`, `learningItemType` and `learningItemStatus`. Reject missing
  identity fields or conflicting returned identity/type/status evidence. Keep
  these values in the current workflow's protected runtime context.
- Multiple distinct matches: present permitted title, number, type and status
  for explicit selection; never take the first match. Repeated records or
  conflicting data for one identity indicate incomplete collection evidence.
- One exact match in partial results: report that a candidate exists, but keep
  title-based selection unresolved until completeness is established or the
  user selects an exact identity through its supported validation route. Zero
  observed matches in partial results means not yet found, not absent.

For selector availability of an already resolved item, match its exact ID and
number, not just its title. Stop successfully when that identity is returned
with consistent type/status evidence; further pages are not needed to prove
that this known identity appears in the selector. If it is not yet found,
continue within the bound: complete absence means unavailable under the
selector filters, while budget exhaustion or partial collection is unverified.
Neither outcome supplies an exclusion reason or authorizes an association
write. Never report a Course as nonexistent just because the selector omits it.

This lookup resolves an existing activity candidate, not the parent Learning
Path by title. Bind the selection to the requested path and section, preserving
`learningPaths -> activitySections -> activities`. Resolve the selected item
through its supported exact owner read when required by the activity eligibility
contract; do not construct an opaque item URL from search results. Use the
selected technical identity only in a target-confirmed writable activity
reference/component field. Do not serialize the input title, display meanings,
or `learningItemTypev2` as an activity identity or assume they alias REST fields.

For spreadsheet intake, resolve every requested existing-item title before
preparing the immutable loader artifact. Preserve row and section grouping and
show the matched title, number and type in the preview. Use only registered
workbook headers; lookup-only title input belongs in the intake/companion plan
when the generated template has no supported title-reference column. Search
visibility alone does not establish association exclusivity, learner access,
write privileges, child component support or execution authorization. Existing
new-activity and exact-artifact approval gates remain required.

## Activity access-rule lookup source

### New section lifecycle status

Resolve `activitySectionStatus=ORA_ACTIVE` independently through the declared
Core REST FSCM common lookup route: `commonLookupsLOV` with
`finder=LookupTypeFinder;LookupType=ORA_WLF_LI_STATUS`, followed by
`commonLookups/ORA_WLF_LI_STATUS/child/lookupCodes/ORA_ACTIVE`. Require complete
bounded pagination, exactly one matching type/code, EnabledFlag and current
active dates. The [source trace](../references/section-status-source.md) establishes
this new-section default; the parent status resolver alone does not validate it.
Do not substitute the assignment-status or activity-access lookup. Failed target
validation remains blocking; do not weaken metadata or silently omit the field.

### Activity access choices

Activity access choices include After completing specific activity, After
completing prior activity and Anytime. Resolve
ORA_WLF_ACT_SEQUENCE_TYPE through learningLookupsLOV and request lookupCode
and meaning. This finder returns the required
dropdown options: ORA_WLF_ACT_SEQUENCE_TYPE is the lookupType, not an option
code. At workbook creation, obtain the actual response through the declared
read workflow and build the dropdown from its returned meanings; retain each
meaning's lookupCode for later mapping. Do not require the user to type enum
codes or supply the response manually when the authorized read route is ready.
The earlier create body contains
ORA_ACTIVITY_ANYTIME as an activityCompletionAccessRequirement example;
revalidate that value against this lookup before use on the selected target.

The observed relative browser route is
/hcmRestApi/rest/rv:6af61dfc-702f-433c-869e-33ebd1f42b2e/en/11.13.18.05:9/learningLookupsLOV.
Its origin comes from the selected environment's configured restBaseUrl; never
copy an environment hostname into the skill. Its revision, locale and UI
resource-version segments are source-specific, not a reusable stable public
REST path. The exact route above is an authorized read-only attempt during
this task's creation/preflight workflow. After the normal target, session and
access checks, call it through
core/fusion-api/rest-api-client/scripts/fusion_rest_client.py with method GET,
REST-Framework-Version=9 and the query parameters below. A successful,
validated response confirms this route for the selected target and locale;
separate prior live-route confirmation is not a prerequisite to this attempt.
Reuse matching fresh complete evidence when available. Otherwise perform this
read before reporting missing access options, without asking the user to query
the lookup or provide its values. Do not silently replace the route with a
resources/{version} URL or probe alternative revisions, locales or services.

Pass finder as one structured query value:
findByLookupTypeAndContext;lookupType=ORA_WLF_ACT_SEQUENCE_TYPE.
Pass onlyData=true, fields=lookupCode,meaning, limit=25 and offset=0 separately
through the selected core adapter. Let the adapter URL-encode the query values.
Follow confirmed returned pagination/links when needed; limit=25 does not prove
the complete lookup fits one page. Require valid nonempty code/meaning pairs
and an unambiguous mapping for each selected label. If paging metadata or a
next-page contract is absent, completeness remains unverified. Do not infer
EnabledFlag, active dates or write permission from these two returned fields.

Bound collection to 20 pages and 30 seconds, retaining valid count, offset,
limit and hasMore evidence through a terminal hasMore=false. Stop on failed or
inconsistent paging, empty results, duplicate codes/meanings, or a missing
requested option. Bind the response to the selected target, locale, principal
and request under the existing preflight freshness policy. On success, map the
requested meaning to its returned code and resume workbook/artifact preparation.
An Anytime selection retains no completion-access predecessor; display order
does not add one. Lookup success does not authorize upload or waive other checks.

Resolve current access codes from the declared lookup; do not use historical
responses as fallback values or assume a browser revision works on every target.
If the declared request fails, retain the actual HTTP/transport/authentication
diagnostic and affected rule. Use the existing core authentication/transport
recovery policy; a missing or rejected revision requires a source-confirmed
replacement route or a current target-bound response before continuing.

See [activity UI mapping](ora_input_validation.md#new-activity-ui-to-dat-mapping)
for section selection, positioning and the separate access predecessor rules.

## Title Search Policy

### Generated identity discovery after an accepted create

For an accepted server-numbered create whose loader receipt does not expose the
generated identity, the terminal-results workflow may GET the collection self
link advertised by the current target Describe and follow complete pagination
through the catalog FoundationReads/core REST adapter. This is a read-only
discovery step: do not add an unconfirmed title query or finder. Compare the
returned title and creation timestamp locally against the immutable submitted
manifest and the submission time window. Require exactly one candidate and
nonempty generated ID and number, then resolve that candidate again with the
documented PrimaryKey finder and follow its returned graph links. Ambiguous,
incomplete, or out-of-window results leave verification blocked; never mutate
the discovered candidate or repeat the create. The October 8 target Describe
advertises collection GET at learningPaths and learningItemCreationDate.

For an existing-parent update, use scripts/learning_path_identity.py (relative to
Learning Catalog) through resolve_learning_path_identity. Retain the exact old
title in inputs.current_title separately from the new title in
inputs.learning_path.learningItemTitle. The resolver reuses the source-backed
exact-title query and pagination checks of learning_path_duplicate_check.py;
it does not apply create collision policy to an update.

Before collection, verify the selected project/Run Book/target, current signed-in
operation access and object scope. Read current Describe and require queryable
learningItemTitle, collection GET, and findByLearningItemNumber with its exact
learningItemNumber parameter. Use the core-backed FoundationReads GET adapter.
Search with q=learningItemTitle='<exact old title>', without a status filter,
in pages of 100, at most 20 pages and 30 seconds including identity readback.
Reject apostrophes, backslashes, control characters and unverified escaping.
Require consistent complete pages and exact returned titles with valid IDs/numbers.
Zero matches reports no accessible exact-title result; multiple matches require
explicit item number/ID selection. Never select the first match or infer uniqueness
from partial results. A unique match is resolved again using the documented number
finder, then its returned same-target item self link. Require unchanged title,
number and numeric ID at both reads. Unsupported finder-key escaping stops.

Only this verified numeric identity/number may feed update preparation. Recollect
request-bound readiness after binding object_key to the resolved number; validate
current graph, registration, fields and immutable artifact through the existing
Task Hook/Data Loader workflow. Lookup success never grants write approval.
Transport errors, timeouts or identity/title changes stop before artifact approval;
never fall back to broad collection scans or direct REST writes. Raw item evidence
stays owner-private; persist only sanitized project diagnostics.

For an existing
learning item to use as a section activity, apply the separate
resolve_learning_path_activity_title contract above: prefer the Course owner
query for Course existence, then use verify_learning_path_activity_selection
for add availability. Neither route is a parent Learning Path identity search.
This existing-path search policy does not require a number for creation of a
new server-numbered path. Retain its source-row identity until loader results
and readback supply the generated Fusion identity.

## Verified item navigation

After verified single-path creation or update, show the verified current title
followed by these two separately labeled Markdown links:

- Admin details
- Self-enrollment

For bulk creation, determine scope from the approved submitted path count,
not the number of successful readbacks. When more than one path was submitted,
show one **Learning Catalog items** link instead of per-path Admin details or
Self-enrollment links. Do not require enrollment URLs for bulk completion.
Preserve each path's verified, incomplete or failed outcome; a partial result
must not be reported as complete bulk success.

Use the Learning Administration catalog listing route:

```text
{fusion_origin}/fscmUI/redwood/learning-catalog/main/manage-learning-catalog-items
```

Build it from the same validated target origin below, without item IDs, numbers,
session values or invented filters. Link formatting does not prove user access
or publication/indexing. If the origin is unavailable or invalid, label the
items link Unavailable without replaying the successful load.

Admin details uses the user-supplied Learning Catalog details route,
including the assignments tab from the supplied admin URL:

```text
{fusion_origin}/fscmUI/redwood/learning-catalog/main/learning-path-details?learningItemNumber={encoded_learning_item_number}&selectedTab=assignments
```

Resolve fusion_origin at runtime from the selected core OAuth configuration's
restBaseUrl: use its HTTPS scheme and authority, preserving a configured port.
Require that origin to match the target used for the operation and readback.
Reject embedded credentials, malformed origins and control characters. Never
copy an example environment hostname, item number, numeric ID or session value
into the skill, a reusable fixture or a default configuration.

Obtain learningItemNumber and learningItemSelfEnrollmentURL from the exact parent
verified by resolve_learning_path_identity in the post-load results/readback
workflow. For creation, resolve the server-generated identity first; for update,
verify the approved existing identity and changed values. For Admin details,
require a nonempty number and URL-encode it as a query parameter (for example
with urllib.parse.urlencode), together with selectedTab=assignments. Build only
the documented relative route above against the validated origin.

For Self-enrollment, use learningItemSelfEnrollmentURL returned for that same
verified item. Require a nonempty HTTPS URL whose hostname and effective port
match the selected Fusion target, without embedded credentials or control
characters. Preserve the returned path and query; do not synthesize an enrollment
URL from an ID. The reviewed parent response exposes this dedicated field.
learningItemDeepLink is a separate learner landing/redirect link: do not label it
as Admin details or substitute it for the dedicated Self-enrollment field.
Do not use a REST self link as either application link.

Escape Markdown label characters and safely delimit URLs. Presenting links does
not verify the viewer's admin access or eligibility to enroll. No browser
navigation or additional HTTP request is needed to format them; do not open the
links or perform enrollment automatically.

Validate each link independently. If its required value is absent, malformed or
for another target, show that link's label with "Unavailable" while retaining
the other valid link and the verified create/update result. Do not guess an
origin or identity, fail or replay a successful mutation because a link is
unavailable, or claim success from accepted initiation alone. Keep concrete item
URLs in the user-facing result or approved private runtime evidence, never in
reusable skills or tracked project artifacts.

## Private Person and User Group audience lookup

Use [the audience contract](../references/catalog-visibility-and-audience.md) and
`learning_path_audience.collect` through FoundationReads. Query exact current
learningOrganizations names/numbers with advertised fields and complete pages;
require active, successfully processed, unambiguous groups. Parent/CAP access
does not establish learningItemAudiences create permission. Audience reads use
findAudienceByLearningItemId and exclude CAP contributor relations.
For Person selections query the shared `publicWorkers` directory by advertised,
queryable exact PersonNumber, DisplayName or WorkEmail, require one accessible
match and use its PersonId. Retain supplied aliases and verify they agree.
This lookup applies equally to direct requests and template input. No selections
means no audience lookup or dependent load, regardless of Private visibility.

## Post-load specialist search readback

After verified Learning Path setup and approved index processing, use
`learning_path_post_import.search`, which reuses
`self_paced_search.search_page` and the fixed read-only POST
`/hcmRestApi/indexSearch/learningItemSearches` with finder
`manageLearningCatalog`, SPECIALIST security filters, exact supplied title and
bounded pages. This is a search read, not a catalog mutation or a Data Loader
bypass. Match the independently verified Learning Path ID, number, title and
ORA_SPECIALIZATION type. Complete no-match is search_pending; incomplete,
malformed, denied or failed reads remain unverified. Neither authorizes another
ingest, activation or audience write. Index status and learner access are separate.
