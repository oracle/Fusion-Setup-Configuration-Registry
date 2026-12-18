# Community association workflow

Use `scripts/community_association_workflow.py` for association add/remove/feature
requests on Official, Topic and Category communities. This task-owned route
reuses core authentication, GET/HTTP transport, Data Loader serialization,
preflight and Task Hook. It does not implement membership, parent mutations,
arbitrary endpoints or learner enrollment. Featured-date setting uses the Data Loader-only extension below.

## Input and commands

Each request has task, parent (exact number or ID), and 1–100 rows. A row has a
stable row_id, operation add/remove, target_task, target (exact number or ID),
and optional disposition include/defer/exclude. Resolve titles using the owning
read workflow first. Duplicate or contradictory targets block even when number
and ID selectors converge only after resolution.

```json
{"task":"manage-categories","parent":{"number":"CATEGORY_NUMBER"},"rows":[{"row_id":"topic-1","operation":"add","target_task":"manage-topics","target":{"number":"TOPIC_NUMBER"}}]}
```

Official/Topic learning targets use manage-courses, manage-self-paced-learning or
manage-learning-paths. Topic also accepts existing manage-official-communities and
the target-only owner self-service-community. Category targets use manage-topics
or manage-official-communities. Specializations use
the existing Learning Paths owner (`learningPaths`, `ORA_SPECIALIZATION`) and
must be selected by exact learning item number. The adapter checks owner read
access, exact identity, Active status and independent readback; existing
association capability, loader, approval and verification gates still apply.
Specialization number-based additions to an Official Community and a Topic passed
separately approved current-session loads and independent the qualification environment readback on
2026-10-20. No general permission or other lifecycle acceptance is inferred.

Events remain unsupported: the inspected Redwood selector offers ORA_EVENT, but
CommunitiesUtil.validateCommunityCatalogItemMandatoryAttributes in the inspected
ADE source omits Event from its accepted child types. The same source separately
rejects children linked through ORA_COURSE_EVENT or ORA_COURSE_SELFPACED. Resolve
that server contract discrepancy before adding an Event adapter; UI selection
alone is not execution evidence. See the [source review](association-target-source-review.md).

Commands all require --project-root, --input and a fresh --output under the
selected project. plan is offline. resolve runs declared reads and produces
independent row results. prepare additionally requires --row-id and creates a
new output directory containing association-preview.json. It refreshes that row
and invokes the appropriate core preparation path. submit-rest requires the
exact --approved-preview digest after an explicit immediate user approval.
verify performs independent state checks; it does not certify a loader outcome.
Use --owner-evidence for attributable, current request-bound evidence.

The active Run Book must belong to the configured target. Canonical task-context
must select the exact task name/code/skill. The shared business object never
selects a community type. New previews expire after five minutes for REST
submission; Data Loader uses its own immutable artifact approval workflow.

## Target format and hierarchy contract

`community_learning_target.py` supplies the shared compatibility and identity
mapping for resolution, batches and independent readback. Self-paced Learning
uses the exact format returned by `learningSelfPacedItems`, including Document/PDF,
Video and other existing formats. Its catalog representation is `ORA_ELEARNING`
plus the returned format as subtype. An Online Course-only limit does not apply.
Do not invent a format or interpret a catalog type as the owner's format.

Categories accept exact Topic or Official Community targets. Preserve the child
Community and its existing content when adding, featuring or removing the edge.
Direct learning items, Categories and Self-service Communities are not Category
children. Topics additionally accept existing Official and Self-service Communities;
another Topic or Category cannot be their child. Official parent Community-child
and legacy Video/Tutorial adapters remain outside this executable route.
Source support and local tests do not establish live acceptance for a new family.

The self-service-community owner selects ORA_SELF_SERVICE_COMMUNITY on the existing
learningCommunities resource; it is not a setup task. Its read authorization uses
the same resource/action contract as Official Community reads, then verifies the
exact returned subtype, identity and Active state. This does not authorize creating
or updating Self-service parents. Parent write authorization remains bound to
Manage Topics. Returned item/child links, including their security context, are
preserved. Fusion enforces child visibility and creator restrictions; a readable
child is not permission to modify the parent. Number or ID selection is exact;
title selection must uniquely resolve within the requested child subtype.

For these Topic links, capture and verify the child's existing catalog content,
reject self-links and a returned child-to-parent cycle, and retain duplicate
no-op handling. These existing-parent additions can share one Data Loader session.
New Topic creation with either Community child uses parent-first staging.

Title discovery delegates to the qualified Self-paced Learning owner search.
Use its current request-bound search evidence through
`Provider.evidence['self_paced_title_search']` (the foundation envelope containing
`title_search_qualification`). Failed/unqualified searches are inconclusive;
request an exact number/ID, never scan the full catalog or claim absence.
Generic Learning Item title selection is incomplete if any owner cannot be
searched. Every candidate is reread through the exact owner and checked for
matching identity, title and format.

## Declared read and capability stage

Use existing community exact parent/subtype reads, active manager reads and
returned association collection links with complete pagination. Target reads
reuse the Course, Self-paced Learning, Learning Path and Community owner identity routes from
association-removal-verification.md. Preserve original IDs and numbers and
require usable Active state. Snapshot existing links, parent/target identity,
manager state, source files, metadata and environment before preparation.

Current canonical learningCommunities Describe and the existing core loader
schema resolver establish child ancestry and method support. Exact loader child
mapping takes priority. Missing component/operation/template permits the named
REST exception only after current Describe validates its method. For additions, the [registered parent-key assessment](association-loader-mapping.md)
resolves the known child-only mapping directly from current attribute metadata.
No separate owner certificate is required for that shape. Other unverified
transport shapes remain blocked until exact mapping evidence is available. A failed
metadata read is never loader-unavailable evidence.

Supported registrations include the older PARENT-key add shape and the reviewed shared LOCAL-key shape. In the latter, ParentCommunityNumber selects the existing parent, learningItemNumber selects the child to remove, and effectiveOf carries RangeMode=DELETE_CHANGES. Add uses learningItemId for its target. Require the complete current shape described in association-loader-mapping.md; do not infer semantics from column labels alone.

## Owner evidence contracts

### Explicit number-based additions

For an existing parent, an add row may specify `"add_by":"number"`.
The adapter still resolves the target to an exact ID and number for eligibility,
duplicate detection and readback. This selects a child-only POST with
`ParentCommunityNumber` carrying the parent and `learningItemNumber` carrying
the target. No `learningItemId` or `effectiveOf` is emitted in this mode.
Require current writable-on-create number metadata and the reviewed shared
LOCAL-key mapping; the legacy PARENT-number shape cannot represent both numbers.
This mode does not select a REST write fallback. Omitted `add_by` retains the
existing ID-based path; combined parent creation does not accept this option.

The 2026-10-13 user Postman example supplies a number-only payload with
Effective-Of disabled. Backend `CommunityAssociatedLearningItemsVORowImpl.create`
supports resolving the number when the child ID is absent. Public metadata still
labels learningItemId required on create; this known alternate-input behavior
does not permit ignoring mandatory metadata for other fields or objects.
Number-based Data Loader additions passed approved-load and exact target-ID/number
readback in the qualification environment for Official-to-Course, Topic-to-Course and Category-to-Topic
on 2026-10-13. Subsequent child featuring PATCH loads also passed date and
association-ID/number preservation checks for all three. This evidence covers
the explicitly selected number mode. Workbook continuation now selects that
mode for newly generated Add stages after parent verification; full resumed
workbook live acceptance remains separate. Do not assume that a different returned number identifies
the requested child without correlation.

Owner evidence is a dictionary keyed by row_id. Each value is the existing
catalog evidence envelope (binding, checked_at, expires_at, identity/access
facts), bound to the exact relationship request. Its operation is
catalog_relationship for Official/Topic or topic_relationship for Category;
association_operation separately binds add/remove and target_key binds the
resolved target. Source reports are inspected evidence, never caller-declared
permission shortcuts. Invalid supplied evidence is blocking.

Require existing functional-access and object-scope checks. The [verified active-manager association path](association-access-source-evidence.md) accepts fresh exact Learning Specialist role plus current session worker/active-manager evidence for the selected parent, bound to the target. It does not require a separate security-owner audit. Supplied audit denials remain decisive. For cases outside that manager path,
association_access must carry provider hcm-security, source, report_reference,
decision allow, operation add/remove, exact parent_id and target_id, and the
same valid envelope. Parent-update permission alone does not authorize these operations; the add path requires the separately traced child action and active-manager contract. Explicit denials remain decisive.

The known add shape uses current metadata assessment without supplied evidence.
For other shapes, optional association_loader_mapping uses provider core.data-loader, source,
metadata_fingerprint, operation, child_only true, parent_unchanged true,
parent_key learningItemNumber, target_key learningItemId for add or
learningItemNumber for remove. columns maps parent, target, action and (remove
only) effective to distinct current child template columns; action must be
RestAction. Removal additionally requires effective_mode
RangeMode=DELETE_CHANGES and effective_header_only true. This asserts a reviewed
backend mapping; the runtime checks it against current template/registration.

Alternatively association_loader_unavailable requires provider core.data-loader,
source, matching metadata_fingerprint, operation, unavailable true and reason,
plus the exact evidence envelope. It is required for REST when the child is
registered but parent/date transport is unestablished. It must reflect owner
assessment, not be fabricated from HAR success. Both mapping and unavailability
claims together are contradictory and must not be supplied.

## Execution routes

Data Loader: generate only the child DAT section through the core serializer;
never synthesize parent POST/PATCH/DELETE. Core preflight validates current
mapping and immutable archive. Task Hook validates the selected child artifact.
After the user's exact approval, use unchanged approve-data-load-preview,
verify-approved-data-load-archive and upload_and_initiate with the saved
preflight, task envelope and run.properties. Never rebuild after approval.
Then follow Learning's automatic loader monitoring and this workflow's verify.

REST exception: current canonical Describe advertises a standard child POST and
item DELETE. The adapter therefore uses that canonical method through core
request_bytes, preserving the HAR business payload without depending on browser
runtime revision URLs or a batch wrapper. Add sends learningItemId, REST framework
9, JSON content type and Effective-Of RangeMode=UPDATE. Remove follows the exact
returned association item link, sends no body and uses
Effective-Of RangeMode=DELETE_CHANGES. The observed association item key must match
the target number. The task must present this exact request for immediate
approval, then submit-rest revalidates unchanged state, permission and route.

Core owns token acquisition and HTTP. The adapter calls the single-request core
primitive, avoiding the generic CLI's authentication retry loop for mutations.
It never repeats POST/DELETE. Pre-dispatch attempt records and a per-pair pending
lock prevent replay, including after crashes or timeouts. Unknown outcomes
require verify; no automatic rollback, re-add or lock removal occurs.

## Completion and limits

A transport response is not completion. Null/malformed payloads and unexpected
identities remain unknown; single-part batch parsing handles null correlation
IDs without guessing successful target identity. Verification separately checks
original parent/target, exact edge presence or absence, and every unrelated
baseline association. Correct state releases only the matching pending lock;
attempt history remains immutable. A changed or recreated edge before removal
invalidates the preview. Featuring dates are retained in that snapshot and do not prevent removal.
Delete the exact association using the existing child-only Data Loader mapping
and `effectiveOf=RangeMode=DELETE_CHANGES`; do not clear dates first.

Live acceptance of featured removal remains unresolved; no atomic concurrency
guarantee is asserted. Request/response failures remain row-local during resolve.
Keep blocked rows visible and prepare only explicitly selected, independently
ready rows. Each prepared artifact has its own approval and result.

## Combined new parent with existing targets

Use [combined-community-create-contract.md](combined-community-create-contract.md) for the separate one-archive creation adapter. Do not route a nonexistent parent through existing-parent association resolution.

## Feature an existing association (2026-10-09)

A row may use `operation: feature` with `featured_start` and/or `featured_end`
in YYYY-MM-DD format. Both are optional individually; at least one is required.
Only non-null dates are supported. Validate the combined proposed and retained
range: end needs start, and start cannot follow end. The association must exist;
this operation never creates a missing association. Unchanged values are no-ops.

Use only the reviewed shared LOCAL key and ParentCommunityNumber registration,
current MERGE support, child PATCH Describe and uniquely registered writable
date fields. Serialize a child-only MERGE with ParentCommunityNumber, target
learningItemNumber, RestAction=PATCH, effectiveOf=RangeMode=UPDATE and only the
requested featuredStartDate/featuredEndDate. No REST fallback is permitted.

The reviewed Learning Specialist + exact active-manager assessment includes
feature. Explicit denials remain decisive. Preserve the relationship ID/number,
underlying target, retained date and all unrelated baseline associations at
readback; unchanged dates do not count as success. Removing the association uses the separate removal operation even when dates
are present. Clearing dates while retaining the association is outside this operation.

## Verified featuring behavior

On the qualification environment, Data Loader set and updated featuring dates for Official, Topic and
Category communities and their existing Course/Topic associations. Repeated date
updates and restoring child dates after a user cleared them in the UI passed
readback. Parent fields are `learningItemFeatureStartDate` and
`learningItemFeatureEndDate`; child fields are `featuredStartDate` and
`featuredEndDate`. Both routes use PATCH with `RangeMode=UPDATE` and exact-artifact
approval. UI clearing does not establish Data Loader clearing support.

The initial Official and Category child tests returned changed association
numbers with stable association IDs. Later updates and clear/restore tests did
not reproduce this discrepancy. Its cause remains unresolved; retain the
ID/number preservation checks and report any recurrence separately from date
verification. Do not treat a successful loader job alone as full verification.

Data Loader clearing remains unsupported. Blank cells left dates unchanged;
`#NULL` and literal `null` failed date validation. Diagnostic clearing overrides
are not part of the supported workflow. Historical trial evidence remains in
the project workspace.
