# Reference lookups

These contracts apply after creation or bounded Name/Description/Comments/Recommend As/date/processing-rule/matching maintenance and separate audience maintenance selects the task and
its current project, identity and dependency checks pass. Local assessment alone
does not select live requests. All calls use core/fusion-api/rest-api-client/scripts/fusion_rest_client.py,
configured target and REST-Framework-Version 9. No private client is permitted.

## Live lookup contracts

### Workbook download preparation (read-only)

The task's customer workbook request selects
`recommendation_workbook_download.prepare_download` independently of creation.
After initialized project, active Run Book origin and matching Core configuration
checks, this route selects Core selfDetails GET for one current principal and
Apps Common Lookups GET for exactly `ORA_WLF_RECOM_CATEGORY`,
`ORA_WLF_RECOM_ATTR_LOOKUP`, and `ORA_WLF_RECOM_PRIORITY`. GET each
`/fscmRestApi/resources/11.13.18.05/commonLookups/{LookupType}` with
`fields=LookupType` to confirm identity; then GET its `/child/lookupCodes` with
`fields=LookupCode,Meaning,EnabledFlag,StartDateActive,EndDateActive`,
`onlyData=true`, limit 100 and advancing offset. Require complete count/offset/
hasMore evidence, at most 20 pages per type and a shared 180-second budget.
Exclude disabled and date-inactive codes. Reject unknown state, missing date
evidence, empty available lists, duplicate codes or ambiguous meanings. Recheck
principal and target on delivery. All calls use existing Core REST transport and
REST-Framework-Version 9. No fallback lookup view, inferred choices, profile
write, loader, ESS, or deployment is selected. Core authentication and privilege
failures block the download.

### Profile preparation lookups

- Exact profile: GET /hcmRestApi/resources/11.13.18.05/wlfRecommendationProfiles
  with q=recommendationProfileNumber='<escaped number>' and
  expand=profileCriteria,recommenderConfig,resourceConfig. Use read-path to escape
  literals and URL-encode the query. Follow all pages. Zero accessible matches
  is not proof of global absence; ambiguity blocks identity selection.
- Item: GET the same collection plus /<positive decimal profile ID>, with the
  same expansion. Cross-check number when provided. Follow every child page;
  retain @context identity/ETag as read evidence. Recheck baseline before submission
  and stop on drift; the loader offers no claimed atomic If-Match guarantee.
- Lookup codes: GET /fscmRestApi/resources/11.13.18.05/commonLookupsLOV with
  finder=LookupTypeFinder;LookupType=<type>, onlyData=true and fields=LookupCode,Meaning.
  Follow pages; exact code/unique exact meaning match only. Types:
  ORA_WLF_RECOM_TYPE, ORA_WLF_RECOM_PRIORITY, ORA_WLF_RECOM_PROCESS_RULE,
  ORA_WLF_RECOM_ATTR_LOOKUP, ORA_WLF_RECOM_CATEGORY. Reconfirm lookup type names
  against target metadata; an unavailable or mismatched contract blocks that field.
- Registration/template: delegate to Core Data Loader metadata lookup. Use its
  advertised FSCR finder when available; absence alone is not a missing BO.
- Bounded maintenance field editability: GET
  /hcmRestApi/resources/11.13.18.05/wlfRecommendationProfiles/describe through
  the same Core reader. Require the exact `recommendAs` attribute to be
  updatable for attribution updates. Describe access alone is not update
  authorization; use the maintenance contract's attribution applicability
  preflight together with the exact item, lookup and loader checks.

For a create with an explicit number, require zero exact accessible duplicates
and sufficient scope to assess duplication. For Fusion-generated numbering,
there is no pre-create number lookup; preserve the Core submission receipt and
use a correlated returned identity or the guarded-discovery contract below.
An unqualified title lookup or newest-row guess is never sufficient.
Use read-path with recommendationProfileId for the exact expanded item.
If neither recovery method resolves one verified profile, stop as unverified;
do not retry the create. Name/Description/Comments/Recommend As/date/processing-rule/matching maintenance and separate audience maintenance additionally expands
`recommendationObjects` and `profileCriteria.personListAttachment`, following all
pages through the same Core reader. Use exact profile ID and cross-check its number.
Do not infer empty collections when the response omits them. Validate every supplied
lookup code; do not use fuzzy first matches. A SPECIFIC resource additionally
requires a qualified resource owner reader (Catalog for Learning Items; the scoped Job model profile reader below for Career Roles). Missing resource qualification blocks that
operation; supported creation proceeds only through Core Data Loader's captured
validation, immutable preview and exact-load approval.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| REC-LOOKUPS | step | 30 | reference_lookup | passed->REC-DESIGN;failed->REC-ERROR | REC-DEPENDENCIES | stop | Every captured load |

## Existing user-group discovery for creation and audience maintenance

For an explicitly selected creation or audience-maintenance request, this task selects the
following read-only route after its project, environment and administrator checks.
Use it for a supplied group name under [name resolution](../references/name-resolution.md)
before asking the user for a group number/ID. One complete exact match can proceed
to the independent owner read; duplicate or partial matches require a choice.
It is distinct from Learning Audience's retained-evidence title-uniqueness hint
for creating groups and from the historical development-only delivery test.

1. Through the configured Core REST client, GET
   `/hcmRestApi/resources/11.13.18.05/learningOrganizations/describe`.
   Confirm the collection GET and advertised `findByWord` finder with `SearchTerms`.
   The prior development capture establishes a candidate contract, not current
   target support. Missing or incompatible current metadata blocks discovery.
2. For authorized discovery, GET that collection using the advertised finder and
   a nonblank bounded search term. Use structured Core query parameters, never
   concatenate a URL or accept finder delimiters in the search term. Return only
   `learningOrganizationId,learningOrganizationNumber,title,status,participantsCount`
   and pagination metadata. Limit each search to two pages of 100 rows and an
   overall 20-second budget; retain incomplete status when truncated. No unfiltered
   collection scan, index-search fallback or guessed privilege parameter is selected.
   Use a user-supplied term when provided. When the user asks the agent to choose
   a suitable verification group, a test-oriented term such as `FSCR` is permitted;
   disclose the chosen group's identity and scope in the approval preview.
3. Treat search rows only as candidates. For maintenance, retain IDs already in the
   exact profile baseline for no-change/removal assessment; exclude them from a
   delegated new-addition search only. Do not hide requested matches to manufacture
   uniqueness. For the selected candidate, explicitly hand off to Learning
   Audience's `resolve_learning_user_group` in
   [its lookup contract](../../../learning-audience/ora-resource/ora_reference_lookups.md).
   Use its current advertised exact ID/number finder, complete response context,
   and exact identity comparison. Retain the opaque returned `@context.key`;
   never reconstruct it. Map the resolved positive decimal `learningOrganizationId`
   to recommendation `sourceId` with `sourceType=ORA_LEARNING_ORGANIZATION`, never
   ParticipantRelationId or the opaque item key. Cross-check number and title with
   the candidate, current status and any known restrictions before preview.
4. No accessible suitable candidate, ambiguity, denied/incomplete resolution or
   missing support requires a refined term or exact group reference. Partial
   discovery is not proof of absence. Refresh the selected exact group before
   submission and require a new preview if its displayed identity or scope changes.
   Discovery grants neither update authorization nor permission to change group
   participants. Current audience compatibility, immutable Core load approval and
   full post-load preservation checks remain required. Membership, successful
   generation and delivery are separate evidence; this route claims configuration
   resolution only and does not import the historical delivery fixture requirements.

## Guarded-discovery lookup route

For omitted-number identity assessment, use the declared GETs and match rules
in [guarded discovery](../references/guarded-discovery.md). Run
`recommendation_discovery.qualify` and `baseline` before preview; recover with
fresh controls only after exact receipt-bound Core success. Title/type queries
within the bound administrator session select candidates; independent number/ID and expanded field/child reads
verify state. No direct POST, arbitrary query, or unqualified title fallback is
introduced. Preserve creation_correlation=unverified.

## Captured saved-list and withdrawal evidence

For strict/legacy saved-worker-list input, reject definition-only evidence and
qualify the complete already-captured extraction with `recommendation_saved_audiences.py`.
Explicit native input uses `capture_native` at this declared REC-LOOKUPS step,
then `qualify_native` with complete scoped listing, selected-item reread and
Recommendations-specific role/audit observations. See the
[selection-access adapter](../references/saved-list-selection-access.md) for the
exact Core GET route, identity requirements, audit alternative and rule binding. See the
[saved-list assurance contract](../references/saved-list-assurance.md).
Follow the exact scope, cursor, terminal-response and freshness contract in
[additional mappings](../references/variant-mapping.md). This helper does not
select the search POST/GETs as a live route; target transport and security still
require qualification under the task release boundary.

Local provider integration is available through
`recommendation_saved_audiences.capture(audience, definition_snapshot, scope,
target_origin, reader)`, using Learning Audience's
`saved_list_extraction.CoreExtractionReads`. It resolves the complete scoped
definition before starting extraction, captures the bounded POST/cursor-GET
chain through the existing-session Core client, and feeds the result into the
same qualifier used by mapping. It never retries the POST or returns a partial
population as complete. Keep the returned exchanges private.

This is a candidate implementation, not an enabled live route. The inspected
WorkerListSearchesService/WorkerSearchesV2Handler contract still needs target
subscriber/security and terminal-response qualification; independent worker and
assignment checks remain unavailable. REC-DEPENDENCIES therefore continues to
block submission. Do not turn the existence of this adapter into permission to
call it against Fusion or mark its results `liveReady`.

For separate withdrawal design, normalize the already-captured exact item through
`recommendation_withdrawal_guard.capture_snapshot`; do not synthesize an ETag,
item URL or current status. The [local preparation contract](../references/local-preparation.md)
retains manual-reason and protected-execution blockers. Neither these captured
checks nor an ordinary metadata read enables a PATCH.


## Existing learning items for creation and resource maintenance

For a supplied Course title, retain the selected [bounded name-resolution route](../references/name-resolution.md#course-title-candidates)
in creation or maintenance. Resolve a complete unique exact match internally;
duplicates require a choice. Other learning-item kinds retain their owner's
qualified lookup routes and are not silently treated as Courses.

At REC-LOOKUPS, when the user delegates a suitable test-item choice, select a
candidate exact Course number or ID from existing project catalog evidence or the
bounded discovery step below. Historical evidence nominates a candidate only. Delegate current qualification to
Learning Catalog manage-courses resolve_course_identity through its declared Core
GET reader: current findByLearningItemNumber or findByLearningItemId and returned
item link. Require one current accessible identity, matching item type, status and
applicability; exclude items already selected on the target profile. Present the
resolved item title and number in the human preview. No broad title search, first
result guess, item creation or direct mutation fallback is selected. If no exact
candidate or qualified applicable result exists, request an exact item reference.
Resource maintenance additionally reads the complete target baseline and uses the
bounded Resources and recommenders execution contract. Recommender changes use
the current ORA_WLF_RECOM_CATEGORY lookup and applicable SITE evidence; historical
lookup values alone are insufficient.


### Bounded Course discovery when no unused project candidate exists

For an explicit suitable-test-item request, REC-LOOKUPS selects this read-only
step after the existing project, environment, principal and read-access checks.
Use the configured Core REST GET client; this is not an alternate mutation route.

1. Read current `/hcmRestApi/resources/11.13.18.05/learningCourses/describe`.
   Require collection GET support and the requested identity/title/type/status
   fields. If unavailable, stop with the missing metadata or access evidence.
2. Read at most two pages of 100 Courses, with an overall 20-second budget, using
   structured limit/offset parameters and only advertised identity, number, title,
   type and status fields plus pagination metadata. Do not invent title filters,
   finder parameters or privilege flags. Do not expand activities or attachments.
   This bounded sample is candidate discovery only, never a catalog inventory or
   proof that no suitable item exists. Record truncation and the page limits.
3. Exclude current profile resource IDs and unusable statuses. Select a suitable
   test-oriented candidate by its displayed title and current type/status, recording
   that rationale. Never treat list order as identity or applicability evidence.
   Hand its exact number/ID to manage-courses `resolve_course_identity`, as above;
   require one matching current item and applicable recommendation-resource checks.
4. Show the resolved item and exact resource addition in the human approval
   preview. Missing suitable candidates, denial, ambiguous identity or unsupported
   applicability stops the operation and requests an exact item reference. Do not
   create an item or loosen applicability to obtain a candidate. Refresh the exact
   item and full profile baseline before the approved load; drift requires a new
   proposal/preview. No discovery result authorizes a mutation.

## Routed multi-kind title discovery for creation

After REC-DEPENDENCIES and owner identity/access prerequisites pass, REC-LOOKUPS
selects `recommendation_item_discovery.prepare_and_capture_resources` for new typed Event,
Path, Self-Paced or unspecified-kind specific Learning Items title inputs under [scoped Catalog title federation](../references/name-resolution.md#scoped-catalog-title-federation).
Explicit Course titles and exact IDs/numbers retain their existing qualified
owner routes and do not enter this staged path.
The named host entry delegates to the actual Catalog FoundationReads adapters;
it is not selected by local proposal preparation. Known Event/Path/Self-Paced
kinds use their own read resource. Unknown kinds require complete Course, Event,
Path and Self-Paced coverage before uniqueness/absence can be asserted. Follow the
binding, Describe, page, deadline and independent exact recheck rules there.
Owner identity metadata/SCIM collection uses Catalog's existing Core-auth-backed
identity service and existing session; resource GETs use the declared Core REST
reader (including the existing Event wrapper). No new authentication route.

The returned identity is explicitly **not recommendation eligibility**. Use the stage-specific [profile resource contract](../references/resource-selection.md)
and sealed `mapping_resources` handoff; never use an arbitrary status predicate
or discard discovery evidence to map its ID directly. No new create/update/loader/ESS operation is selected by discovery.
The host keeps answerable `questions` separate from `blockers`; empty questions
never mean readiness. `identityResolutionComplete` is identity-only. Retain the
same-session sealed review and full provider map for explicit choice, and use
`resolve_selected` with its displayed fingerprint. Changed/expired coverage or
provider bindings require rediscovery; see the [host result contract](../references/name-resolution.md#federation-review-and-host-result-contract).



### Shared Analysis catalog selection (local integration)

`recommendation_analysis.select` uses Learning Common `analysis_catalog`, extracted
from Assignment with compatibility wrappers. The selected workflow supplies its
Core query callback and verified identity. Two exact configured-folder reads must
agree on report name, owner and modification identity. Recommendations evidence
uses its own owner and input fingerprint; it never borrows Assignment's learning
item or selection privilege. The mapper retains this observation, and proposal
building rechecks its age, target and principal. Empty, denied, changed and stale
reads cannot establish selection. Existing name-only local mapping remains
compatible and does not acquire a catalog-access claim. Neither path establishes
report execution, Evaluate As security parity or complete audience membership.


For the Self-Paced child of Recommendations title federation, use Catalog's bounded
specialist-search adapter; never use the known false-empty public title q as a
completeness check. Active/Draft fixture controls are optional diagnostics.
Confirm provisional eLearning hits through the public Self-Paced number finder
before assigning kind, then independently recheck the selected record. See
[name resolution](../references/name-resolution.md#self-paced-search-qualification).
These read-only checks do not select profile creation or ESS. Ordinary title
preparation collects current access evidence without requiring fixture configuration.


## Specific Career Role name discovery for creation

At REC-LOOKUPS after REC-DEPENDENCIES and current administrator/creation checks,
select `recommendation_career_roles.prepare_and_capture_resources` for a specific
Career Roles profile. Follow [Career Role name resolution](../references/career-role-name-resolution.md)
for exact Core GETs, current Describe, Job model scope, two-page/20-second bounds,
explicit choices, independent ID reread and sealed resource mapping. Do not send
Career Role names to Catalog federation or require a worker JobId. Consumer,
lookup/template and Core approval checks remain separate from identity resolution.

## Qualified work-ticket input acquisition (40336477)

For ticket creation only, the internal owner-qualified workflow uses
`recommendation_external_inputs.Readiness.lookup_rule(existing_lookup_result)`
at the end of this node, after current audience and category resolution. Follow
[the staged private-reader contract](../references/work-ticket-input-readiness.md).
Missing private support, person/talent-profile mapping or authoritative scope
remains verification_incomplete/unknown; no source report or caller boolean
substitutes. Combine all existing task findings. Other work-system choices are
not released by this adapter, and a successful input check is not delivery.


## Directs manager discovery for profile preparation

At REC-LOOKUPS, the [Directs name route](../references/name-resolution.md#directs-manager-names)
selects `recommendation_directs.prepare_and_capture_audiences` for supported
Directs profiles. Reuse Learning Audience's existing `person_lookup` full-name
workersLov finder and fresh `q=PersonId` validation through Core REST Framework 9.
The adapter pins current selfDetails principal, configured environment/host and
active project Run Book; no separate HTTP client or token handling is introduced.
Unique exact names produce existing ManagerPersonId/ORA_DIRECTS mapper evidence.
Ambiguous exact matches require an explicit version-bound labeled choice and ID
reread; unmatched names request correction. Technical failures remain blockers.
No unfiltered worker scan, fuzzy automatic selection, member expansion, profile
write or ESS submission is part of this lookup. Exact identifier and other
audience/resource routes retain their existing contracts.
