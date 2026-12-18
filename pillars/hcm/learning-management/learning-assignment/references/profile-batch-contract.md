# Multiple profile creates, recipient context and item processing

Use [profile_batch.py](../scripts/profile_batch.py) after all selected business
rows and their native populations have passed the ordinary preparation checks.
It preserves every profile, audience method and requested recipient; it does not
deduplicate people across profiles or change their intended learning assignments.

## Source and observed limit

The inspected server
LearningAssignmentProfileCriteriaVOImpl.java
lines 170–202 forms its duplicate key from recipient ID plus criterion type and
retains it in LearnProperties UNIQUE_ASSIGNMENT_PROFILE_CRITERIA. The key does
not contain the parent profile. Lines 91–96 allocate a new destination ID for
FILE criteria before this check. Series: HCM Bronze; exact label/revision and
deployment correspondence remain unverified.

LearnProperties.java
lines 39–55 explicitly retain that object in ADFContext requestScope for one
request. Separate Core loads supply the required independent request contexts;
adding a parent ID to the source does not change the inspected duplicate key.

A controlled live multi-profile create returned Duplicate
assignmentProfileCriteriaTypeId for repeated Person criteria across independent
profiles. All proposed profile numbers were independently absent after failure.
This corroborates the source scope; it does not establish a root-key correction
or permission to retry. In particular, adding fabricated server IDs cannot fix
a duplicate key that excludes the parent.

## Preparation and capture

1. Pass the complete selected rows as `{profile_reference, population, catalog_item}` to
   `plan_creates`, with the current Core schema. Each population comes from the
   existing qualified Person, FILE, hierarchy or mixed-audience builder, with exactly one root
   and complete native parent linkage. Unsupported components/scopes remain
   blocked. `catalog_item` is the actual independently resolved owner result,
   with its positive ID and literal number. It binds ID-only and number-only
   source aliases to the same item; missing/mismatched bindings block. This
   helper introduces no new audience/provider or operation.
2. The planner places repeated `(criterion type, ID)` keys in separate groups.
   Analysis criteria instead use `(ORA_DEST_ANALYSIS, exact reportName)` under
   the [report contract](analysis-report-qualification.md), because Fusion derives
   the destination ID in the configured folder. Do not supply a synthetic ID.
   Distinct FILE destinations do not become Person criteria. Repeated native
   LOCAL source keys also require separate groups; keys are never regenerated
   or relabelled by this helper. Duplicates inside one profile remain input errors.
   Keep each mixed profile atomic; do not split its criteria into profiles or loads.
   Each group also contains at most one profile per resolved learning item.
3. Retain all groups in the same current business proposal. Show how many
   separate loads are required without omitting any requested profile. Every
   group uses a separate normal Core session, registered native mapping,
   actual captured rows, complete task rules and immutable approval preview.
   Do not alter Core batching, write a direct REST fallback or split after approval.
4. On actual Core records run `validate_capture` for the exact planned group,
   plus all existing per-profile configuration/audience checks. The comparator
   checks all populated sections and rows, not merely the advanced scalar fields.
   Wrong/missing/extra/changed rows or duplicate headers block preview.
5. The user can approve several already-frozen concrete previews together.
   Bind that consent to each still-live preview independently. An expired/lost
   session or changed source needs fresh validation and approval. A generic
   plan approval never authorizes unknown future groups.

Submit approved groups sequentially and monitor/reconcile each original receipt
before advancing. Preserve confirmed successes and failed/unverified groups;
never replay an earlier load automatically or reconstruct its approval.
If a long monitor expires another pending preview, prepare a fresh preview for
only the remaining unsubmitted group and obtain its contextual approval.

## Same-item asynchronous processing barrier

### Local preparation and Test

Local source generation, Core capture and task validation may prepare **every**
planned group without loading earlier groups. Call `local_preparation_requirements`
for each group, retain its `execution_prerequisites`, and validate all actual
captured rows, references, configuration, audience and applicable task rules.
In Test, the processing barrier is deferred to execution; record that explicit
scope in the applicable rule results. Do not report the barrier passed, fabricate
processing/readback observations, or drop dependent profiles. A stage is locally
ready only after every group's local checks pass. This is not execution readiness,
a live preview, approval or proof of server outcomes.

The returned local plan is never accepted by `validate_processing_barrier` as
processing evidence. The strict validator has no Test bypass. Before creating
each live preview and before dispatch, refresh execution evidence and enforce
the barrier below. Re-capture and revalidate sources for that execution session;
local Test receipts cannot reconstruct a preview or its approval.

The 3 November live test established a second, independent limit: four profiles
for the selected Course loaded, but three processing jobs finished with warnings
that another job was processing that learning item. Exact profile/item/action
parameters correlated the jobs; the referenced blocker subsequently succeeded.
This is a processing warning, not a failed loader request or permission to retry.

ReconcileWorker.java
lines 149–186 checks both assignment-profile and learning-item incompatibility.
Required and voluntary profiles take the item guard even with distinct learners.
Index observed 3 November 2026 03:57:41 GMT; exact deployed revision is unknown.

`processing_dependencies` and `processing_dependency_items` identify earlier
profiles for the same item across groups. Before a later
same-item group's live preview or dispatch, call `validate_processing_barrier` with the active host's
independently correlated current Core observations. Require successful load
and processing, complete verified successful learner outcomes, the same target
context/item and a fresh complete same-item active-job check with no active
requests. Missing, stale, warning, partial or unverified evidence blocks that
dependent group. Loader success alone never releases it.

The helper is a local guard, not a job reader or execution authorization. Use
only the declared qualified Core readers. A bounded recent-request window alone
does not prove the absence of older active jobs. If complete active-item coverage
or job correlation is unavailable, retain PROFILE_BATCH_WAIT_FOR_ITEM_PROCESSING
and stop that dependent group; do not invent completion flags or a lookup route.
Core's recovery lookup requires an explicit user request to inspect existing jobs.
The new item guard has local regression coverage; corrected same-item execution
still needs live acceptance. It does not repair the already-created profiles.

Group planning and local tests are not live acceptance. Report separate load,
saved-configuration and learner/processing outcomes for every original profile.
Keep all returned populations, source keys and expectations in active memory;
persist sanitized case references/counts/statuses and receipt IDs only.

## One final profile index refresh

Group splitting and the same-item barrier govern creation and learner processing.
They do **not** require an index job per group. Freeze all selected proposal
references before splitting, retain each load receipt and complete profile
readback, then use `profile_indexing.bind_batch` once after all groups complete.
Submit one `fa-hcm-learningassignmentprofile` refresh for the whole request under
[the profile-index continuation](profile-search-indexing.md). Five profiles for
one item may require five sequential creation/processing groups but still have
one final profile-index job. Five profiles for different items likewise have one
final profile-index job. A failed/incomplete group leaves the aggregate pending;
never silently drop it or index the successful subset as a completed workbook.
