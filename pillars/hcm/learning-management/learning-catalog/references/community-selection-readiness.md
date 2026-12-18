# Native membership selection readiness

Use this route when assessing Community membership from CSV, existing filtered
lists, an analysis report, a manager's hierarchy or direct reports. Existing
individual and User Group sessions retain their current routes.

## Input and identity

`community_selection_contract.normalize` accepts one method, typed reference,
Required or Voluntary role, evaluation and withdrawal choice. Omitted evaluation
defaults to Continuous; omitted Continuous withdrawal defaults to Yes, matching
the shared UI intake. Preserve explicit Once/Continuous and Yes/No choices. Hierarchy manager selects an audience anchor; it
does not grant the Community Manager role.

| Method | Reference | Native field |
|---|---|---|
| CSV | Supplied CSV filename | File criterion plus `personAttachment`; backend generates the source ID |
| Worker assignment filtered list | Exact existing name or ListId | `membershipCriteriaTypeId`, scoped to Learning worker assignments |
| Learning assignment filtered list | Exact existing name or ListId | `membershipCriteriaTypeId`, scoped to Learning records |
| Analysis report | Exact report name in the accessible catalog | `reportName`; omit the backend-generated source ID |
| Hierarchy manager | Exact supported person selector | Anchor PersonId in `membershipCriteriaTypeId` |
| Directs | Exact supported person selector | Anchor PersonId in `membershipCriteriaTypeId` |

Do not interpret a file path from a workbook cell as authority to read that path.
Do not create or change filtered lists. A generic “Filtered list” selection needs
the list category resolved before preparation.

## Native CSV session

Community inline attachment preparation and readback reuse Learning Common's
`person_file_content` helper, also used by Learning Assignment Profiles. The
helper encodes and bounds file bytes only. Community retains the supplied email
or person-number bytes and its verified existing criterion; Assignment Profiles
retains its own person-number normalization and new-profile source keys. This
reuse does not qualify copying profile keys, writable fields or creation order,
and does not resolve a server-side attachment constraint failure. Failed or
uncertain accepted attempts still require reconciliation before any new preview.

For an explicitly supplied CSV, use `community_file_membership.prepare_membership`
with the active project, exact Community, native CSV intent, selected absolute file
path and `person_number` or `email` entry type. The filename in a workbook is a
reference, not permission to read an arbitrary path. The supported file contains
one identifier per line without a header. Resolve each entry through Learning
Audience before preparation; ambiguous emails require correction.

This route checks current direct `membershipCriteria` and nested `personAttachment`
registration. It uses two approved stages: create the criterion while omitting
generated IDs, verify its generated identity, then attach the CSV using that
returned identity. Preflight the full route before stage one: the existing-criterion
PATCH must support the registered `effectiveOf` header with `RangeMode=UPDATE`.
If that mapping is missing, report the registration gap before creating a partial
criterion. An already verified criterion is retained for continuation after the
mapping is corrected. Do not inject an unregistered header or invent a source key.
A LOCAL key in metadata is a real server identity, not permission
to invent a temporary numeric key. Do not substitute person rows or send a
fabricated criterion, destination or attachment ID. Current intake
defaults apply to omitted evaluation and withdrawal; retain explicit choices.

Stage the returned sections through `catalog_intake_source`, then start the existing
membership host with `--file-membership`. The `start` command carries `intent`,
`file_path` and `person_kind`. The first stage captures only the criterion row and
does not submit ESS or claim completed memberships. After its generated-ID
readback, pass its absolute project attempt path as `criterion_checkpoint` to
prepare and start the attachment stage. This second DAT contains the existing
criterion PATCH context with `effectiveOf=RangeMode=UPDATE`, and the attachment
POST. It does not change the criterion settings or put the update header on the
attachment POST. Preparation requires an empty attachment collection and the unchanged
CSV, target, people and intent. A lost or failed stage is reconciled, never replayed
automatically.

The file adapter compares each stage's captured sections against current evidence
and obtains Core's separate exact preview approval. Only the attachment stage can
use the shared conditional Expansion follow-up after saved-byte verification.
Resume only an accepted receipt with the same route flag. Stage completion is
reported separately from end-to-end membership completion.

After a successful load, read the newly generated criterion, its returned
`personAttachment` child and exact FileContents enclosure through the existing
Core-backed attachment transport. Require the saved bytes, settings, expected
active roles and prior role/criterion preservation before claiming completion.
An empty Community attachment collection is not proof that the upload failed.
`community_file_profile_readback` reuses the native membership profile reader:
it resolves the exact Community and role, generated criterion and destination,
and matching evaluation/withdrawal settings, then follows that profile criterion's
returned `personAttachment` link. Only a unique matching profile may supply the
file. The same filename, generated attachment identity, enclosure binding and
downloaded-byte checks still apply. This is a read-only route; it never creates
an Assignment Profile or changes the Data Loader payload. Prefer a nonempty
Community attachment collection and fail on ambiguity or mismatched profile data.
Multiple CSV criteria of the same role can be added sequentially to one Community.
Complete and verify the first criterion and attachment before preparing the next.
Pass `existing_file_checkpoints` to `prepare_membership` and in the file-session
`start` command: a list of absolute completed **attachment-stage** checkpoint paths
covering every existing same-role file criterion. These retained receipts establish
the exact target, generated identity, settings, bytes and audience; they do not
restore load approval. The adapter freshly verifies saved attachment bytes and
active members, blocks repeated bytes or an identical audience (even with a renamed
file), and retains the reconciliation in the next criterion's private binding.
The attachment continuation uses only its `criterion_checkpoint`; it carries the
prior-file evidence forward and verifies it again before approval and on readback.
Do not create a second Community, change the membership role, merge the CSVs,
replay a prior load, or route CSVs through the non-file mixed adapter to work around
a missing or incomplete prior-file checkpoint. Unrelated or legacy file criteria
without completed native-file evidence still require reconciliation.
A matching filename or existing member alone is not proof of a duplicate.
Live acceptance of this adapter remains separate from metadata and local tests.

### Accepted CSV load diagnostics

Use `community_file_load_diagnostics.py` for read-only investigation of an accepted
Official Community native CSV attempt. Supply `--project`, `--checkpoint`,
`--community-number` and a new `--output` JSON path under `project/state/runs`.
Run `--dry-run` first with a separate output path; it validates local bindings
without network calls. The live invocation selects Core Data Loader's complete
status/error reader and its paginating GET helper for `dataLoaderDataSets` and the
receipt-correlated `/child/dataSetObjects` collection. Check current environment,
active Run Book/task, retained receipt and private manifest digest before reads.
Reject deferred-transfer receipts, foreign datasets and duplicate logical keys.

The report retains only identifiers, counts, bounded component labels and hashes;
it never stores raw error payloads, CSV content, people or recovered approval.
Keep physical line totals separate from logical-object counts. These GETs do not
expose the staged physical mapping or emitted REST request. A successful report
does not prove a saved attachment, authorize a retry or submit Expansion. Preserve
the original attempt unchanged and obtain server request/constraint diagnostics
when these read-only results cannot establish the cause.

## Existing filtered-list sessions

Use `community_native_membership.prepare_membership` for one existing active
worker-assignment or learning-assignment list and an existing Community. The list stays one native
`membershipCriteria` row. Current exact identity, manager access, loader mapping,
evaluation and withdrawal checks are required before Core's preview.

`community_worker_list` uses Core REST for a bounded read-only search POST to
`/hcmRestApi/redwood/11.13.18.05/workerListSearches` with the selected numeric
`listId`, then GETs its returned opaque cursor until an explicit HTTP 204.
This source-confirmed search reads assignment membership; it does not author a
list or Community. Cursor expiry, failed/partial reads and ambiguous empty initial
results do not establish a complete population. The qualification limit is 100
people and 500 assignments. Keep IDs and cursors in private runtime state.
Multiple assignments for the same person are deduplicated by PersonId.

`community_learning_list` uses the source-confirmed read-only search POST to
`/hcmRestApi/indexSearch/learningRecordListSearches` with the selected numeric
`listId`, followed by opaque cursor GETs to terminal HTTP 204. Its response uses
`assignedToId` as the person identity; worker-assignment fields cannot substitute
for it. Keep the Learning subscriber/object scope from source selection. Multiple
learning records per person are deduplicated, with the same 100-person and
500-record qualification bounds. Partial, repeated or failed pages block. This
search creates no list or learning assignment and grants no membership.

Stage the prepared section through `catalog_intake_source`, and use the shared
membership host with `--native-membership`. Its `start` command contains `intent`.
Core still owns the single preview approval and upload. At approval the native
source and population are refreshed; a semantic change requires a fresh preview.
After accepted loading, verify the exact criterion settings, initial expected
active roles, protected prior roles/criteria and Community settings. For Required
additions, disclose the preview's `membership_effects`: Fusion automatically
withdraws an existing Voluntary membership for the same selected person when a
new Required membership activates. Report the transition separately. Only the
captured selected person's previously active Voluntary row may disappear, with
one active Required replacement and no active Voluntary row. Managers, unrelated
people, already Required roles, criterion settings and parent settings remain
protected. A missing row alone never proves successful removal.
Conditional Expansion
uses the existing disclosed approval and recovery flow. Resume accepted receipts
with the same route flag; never resubmit an uncertain load automatically.

The completed scope is the initial list snapshot. Future Continuous membership
changes and withdrawal need separate acceptance evidence. Loader success alone
does not mark this route live-verified. Hierarchy uses its own route below;
no reader is substituted for another selection method.

## Directs and hierarchy sessions

Use `community_hierarchy_membership.prepare_membership` and the existing
membership host with `--hierarchy-membership`. The start command contains one
native `intent`: `Directs` or `Hierarchy manager`, an exact supported person
reference, Required/Voluntary and the evaluation/withdrawal choices. This route
qualifies an active Community even when it has no membership profiles yet.
Use the shared result-route checks below. Keep one `membershipCriteria` POST with the native anchor
PersonId; omit generated IDs. No individual rows or Learning Assignment profiles
are created by this adapter.

Disclose in the Core preview that Fusion determines the audience during
processing and its size is not verified in advance. Directs uses one level;
Hierarchy manager uses the full reporting hierarchy. Fusion can include the
selected manager when the initiating person differs or has no PersonId. This
selects Required/Voluntary membership, not the Community Manager role. Required
activation can supersede Voluntary membership for the same returned person.

After a successful load, match the exact Community criterion to one native
assignment profile through its returned criteria link. Require the source type,
anchor, parent, role and processing settings to agree. Fully read its returned
assignment records, compare the nonzero server audience count and verify each
active role through Community `userAccess`. An empty result, count mismatch,
processing error, incomplete pages or duplicate identities remains unverified.
This verifies Fusion's returned initial audience, not an independent workforce
hierarchy roster. Future Continuous changes remain a separate acceptance check.

Preserve prior settings, criteria and roles, allowing only the source-confirmed
selected Voluntary-to-Required transition. The approved hierarchy preview also
allows inclusion of the exact selected manager. If that person's role is absent
from the returned profile audience, reconcile it separately against Community
roles: require one active Required replacement and no remaining active Voluntary
role before accepting the earlier Voluntary role's disappearance. Keep profile
counts unchanged, preserve all other roles including Managers and pre-existing
Required roles, and leave unreturned profile linkage unverified. This exception
does not apply to list, Analysis, CSV or User Group selection.

Conditional Expansion uses the same
receipt-bound approval and shared processing journal. Do not submit it for a
missing criterion or known assignment errors. Resume the accepted receipt using
the same route flag; never recreate the criterion to recover processing.

## Analysis report sessions

Use `community_analysis_membership.prepare_membership` and the membership host
with `--analysis-membership` for a user-selected existing report. The start command
contains its exact name in a native Analysis intent, Required/Voluntary role and
evaluation/withdrawal settings. Resolve the report through the catalog query
below and qualify the Community's result route using the checks below. Keep
one native criterion POST with `reportName`; omit both generated criterion and
source IDs. Do not replace the report with individual rows.

Fusion validates the report's Person ID column and supported prompted filters,
then evaluates the report during processing. Catalog presence alone cannot
establish report validity, audience size or active memberships. Disclose these
limits before Core approval. Required membership may replace a selected person's
Voluntary membership; Manager roles remain protected. A changed selected report
revision, name, folder, mapping or protected Community state requires a new
preview. Changes to unrelated catalog reports do not change the selected intent.

After loading, match the exact report name, native type, role and saved settings,
then the generated source/criterion IDs to the Community's exact assignment
profile. Read all returned profile records and independently verify every active
Community role. Require a nonzero complete profile audience, no errors and
preservation of previous records before reporting completion. Fusion's displayed
Analysis source count can include other destinations using the same report; keep
that count as diagnostic information, not this Community's expected population.
Use the fully paged exact profile records for the returned audience. Empty results,
invalid reports and incomplete or failed processing remain unverified. The
qualification readback limit is 100 returned records. This verifies Fusion's
initial result, not independent execution of the BI report or future Continuous
membership changes and withdrawal.

Core owns preview, approval and upload. Conditional Expansion follows the existing
receipt-bound authorization and processing journal, only after a saved pending
criterion and zero known assignment errors. Known errors remain reconciliation
items; track an already accepted job without submitting another one. Resume accepted receipts with the
same route flag; never recreate a criterion to recover processing. Keep the CSV,
list, hierarchy, User Group and individual session routes unchanged.

## Native selection readiness: declared read-only workflow

1. Select the project, active Run Book, Community task and configured environment.
   Use Core authentication when the session is unavailable.
2. Run the existing membership metadata discovery. Its `selection_capabilities`
   matrix checks the direct criterion registration, fields and writability per
   method. The CSV assessment also inspects the nested attachment component.
3. For an existing list or hierarchy anchor, use
   `community_selection_resolution.inspect(project, task, intent)`. This uses
   the Community source-confirmed versioned `hcmLists` resource through Core GET,
   the Audience complete-list pagination helper, or the shared person lookup.
   Require one active list in the exact subscriber/object scope or one accessible
   anchor person. Retain identities in private host state.
4. For Analysis catalog qualification, use
   `community_analysis_report.inspect_catalog(project, task, report_name=...)`.
   Omitting `report_name` lists available candidates without selecting one.
   The source-declared Core query is POST
   `/hcmRestApi/redwood/11.13.18.05/analysisReportList` with
   `searchTerm`, `offset` and `limit`. It only lists the configured BI folder;
   it does not create criteria or execute an analysis. Retain the returned
   `analysisReportPath` and exact `analysisReportName`; never invent a report ID.
   Advance by actual returned rows until a terminal empty response, retaining
   bounded paging and rejecting duplicate entries or changing folders. An initial
   empty response can also mean BI connection/access failure and remains
   unqualified. Catalog presence does not verify report columns, prompted filters,
   resulting people, provider health or eligibility for a membership load.
5. Keep source identity, criterion configuration and expanded membership as
   separate verification results. Complete list lookup or anchor resolution does
   not prove the resulting audience.
6. Report remaining qualification dependencies. This readiness route has no
   Core load adapter, upload, document-transfer or ESS submission authority.
   Continue the existing individual/group route only when it matches the user's
   selected business intent; do not silently flatten a native criterion.

## Qualification limits

### Analysis and hierarchy result-route qualification

Use `community_hierarchy_membership.result_metadata` for pre-campaign read-only
readiness and `qualify_result_route` during exact-target preparation. Through
Core GET on `learningAssignmentProfiles/describe`, require collection GET and
the identity, settings, count and status fields used by the profile and both
result children. Confirm queryable `learningItemId` and `assignmentType`, then
fully read the bounded profiles for the exact Community and requested role.
An empty profile collection is a valid pre-load baseline. Retain that complete
empty baseline and the metadata fingerprint in the captured binding; do not
invent a profile ID, child URL or claim that child authorization was exercised.
For existing profiles, require successful reads of both returned children.

After loading, follow only returned same-origin `learningAssignmentProfileCriteria`
and `assignmentProfileRecords` links. Match the exact generated criterion ID, native
source type and anchor ID before using any record. The source view links profile
records by EventAssignmentId; Community membershipCriteriaId is instead an
AssignmentDestinationId, so these keys must never be interchanged.

The source snapshot `FUSIONAPPS_PT.V2MIBHCMBRONZE_LINUX.X64.rdd/261111.2130.S`
shows `UserAccessGroupVO.xml` owning Event, EventAssignment, AssignmentRule and
AssignmentDestination entities. In
`hcmLearn/common/model/src/oracle/apps/hcm/learn/common/model/items/communities/view/`,
`UserAccessGroupVORowImpl.create` initializes the EventAssignment parent and links
the destination to it during direct criterion insertion. The profile is created
with the criterion; `UserAccessGroupVOImpl.afterCommit` invokes Process User
Access for expansion. This source snapshot is not proof of deployed equivalence.
Each direct POST is expected to own one criterion/profile; enforce that shape in
live readback. Shared profiles or multiple matches require reconciliation, not
attributing the same union of people independently to each source.

This read-only qualification does not authorize creating a Learning Assignment
profile. When an accepted, successful load has an exact saved criterion but its
profile is not visible yet, the qualified session returns `awaiting_profile`.
The existing bounded monitor polls the same receipt and target; the audience
remains unknown and no new ESS or load may be dispatched because of absence.
Retained ESS receipts remain trackable. Timeout retains the checkpoint, elapsed
wait, target, load receipt and resume action. Missing criteria, denied reads,
unsafe links, ambiguous matches or incomplete pages still require reconciliation.
Actual child authorization is checked after the profile appears, before success.
A server-calculated audience count is separate from an independently
verified workforce roster. Do not borrow another list's population or infer a
successful hierarchy expansion from aggregate Community members.

- CSV requires a qualified Data Loader document and generated-criterion linkage.
  An advertised `FileContents` field alone is insufficient.
- Report lookup must establish the catalog location and result identity semantics
  before a report criterion can be prepared.
- List readback must preserve the worker-versus-learning scope. The backend stores
  a common list destination and derives the displayed type from the list itself.
- Hierarchy testing must distinguish direct reports, indirect reports and the
  selected anchor. Resolving the anchor does not establish those memberships.
- Once acceptance does not establish future Continuous changes or withdrawal.

All metadata readiness results remain `write_eligible: false` and
`execution_ready: false`. Live acceptance is reported separately.
