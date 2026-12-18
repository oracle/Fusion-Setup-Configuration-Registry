# Ordinary native saved-list creation integration

This is the existing Recommendations task route, not a new transport or execution
permission. Begin with the implementation router, current project/Run Book,
target and verified subject. Reuse Core registration/template/authentication,
Learning resource/reference readers and the single Core Data Loader approval.
No static success flag qualifies a live check. The adapter is a library for the
selected workflow host; it does not select or bootstrap that workflow itself.

## Acceptance and compatibility

New mapped proposals derive `nativeCreationContract` version 2 only for explicit
native saved-list creation with nonempty, exclusively Learning Item resources.
`savedListPolicy` remains version 1 and retains strict/native semantics. Pass both
into `recommendation_dependencies.evaluate(request, savedListPolicy,
creation=nativeCreationContract)`. No observation produced at a later node is a
precondition for reaching that node. Metadata, exact references and access are
observed at REC-LOOKUPS; expired, unavailable, denied or incomplete required reads
still block preview. Strict extraction, native files (including 40321292),
maintenance and other resource scenarios retain their gates.

The contract is fingerprinted outside the Fusion request. Prior proposals without
it retain their original obligations and remain readable; they cannot use this
host. Rebuilding invalidates the old preview and requires Core's fresh approval.
Routine creation requires load/configuration/normal processing and any explicitly
selected supported result assertions. Full effective processing audience,
originating-profile lineage and learner UI are distinct diagnostics. They remain
unavailable/unobserved; if requested as mandatory, overall acceptance cannot pass.
A saved profile or successful job never establishes them.

## Ordered host integration

1. Complete REC-INPUT and structural REC-DEPENDENCIES in the selected workflow.
   At its REC-LOOKUPS step acquire the exact native selection with
   `recommendation_saved_audiences.capture_native` and the existing resource,
   code, schedule and administrator/loader observations. Build the immutable local
   proposal. A legacy bare allow flag cannot satisfy access.
2. Create the ordinary Core `LoadSession` through its existing route, using the
   registered template and exact proposal rows. Retain it only in memory. Create
   `recommendation_native_flow.NativeCreation(proposal, scope)`; scope binds
   environment, host, principal, runbook and task. The host accepts one selected
   omitted-number create. Existing batch operations continue using
   `recommendation_batch`; this helper does not weaken batch checks.
3. Call `prepare_preview(session, evaluate_rule=..., reads=..., controls=...)`.
   `evaluate_rule(resource)` is the owning workflow's real evaluator for **all**
   non-native checks in that resource, not a caller-supplied pass dictionary.
   The adapter checks the real five-resource task graph and Core target/Run Book,
   compares exact captured sections through `captured_matches`, evaluates each
   resource in sequence, and ANDs native subchecks into its result. No later
   reads run after an earlier failure. Use the existing profile `CoreReads` for
   current Describe, two distinct positive number/title/ID controls, negative
   control and empty exact-title baseline. Missing/ambiguous/partial reads stop.
4. REC-GATE rechecks proposal, access age and discovery qualification. The adapter
   checks the earliest local `validUntil` before the rules command and again before
   requesting preview. Only Core's existing `source`, `status`, `issues` and
   `changes` fields are sent. Existing Core session expiry applies during approval
   and submission; absolute evidence expiry is not enforced after preview.
   The findings disclose this boundary without another approval prompt. Present its returned
   immutable preview unchanged. The adapter sends no approve command. Actual
   consent and submission remain in the Core session's owning UI/host; never
   manufacture consent, persist approval internals or add a second warning prompt.
5. After Core accepts, `record_submission(receipt)` binds its exact RequestId,
   ContentId and dataSetName to original rows, scope and baseline. If the receipt
   or response is lost, reconcile the original attempt; never call create again.
   This callback is trusted Core output, not an approval reconstructed from JSON.
6. Follow shared Learning automatic monitoring (30-second interruptible checks,
   maximum 30 minutes), using the same request and complete Core data-load
   diagnostics. Do not submit extra ESS or retry a write. Use
   `recover_configuration(reads, load, qualification)` with refreshed guarded
   controls. It checks all dataset errors/counts and exact profile children/ListId.
   Changed metadata, duplicate candidates or partial children cannot pass.
   Guarded discovery expressly retains unverified creation correlation and
   concurrent-creation risk; it never masquerades as a loader-returned identity.
7. Observe existing automatic processing via the declared Core status/log route,
   with exact profile/job correlation. Reuse `recommendation_processing.processing`
   for unchanged Core envelopes. Missing correlation, not-due/pending work,
   warnings, child errors or timeout remain unresolved; the configuration helper
   deliberately returns processing/outcomes as unverified until separately read.

Failures use the existing repository taxonomy: input/contract errors, catalog
mismatch, auth/authz, transport/environment, Fusion API, process timeout/failed,
artifact persistence or approval blocker. Preserve the originating provider's
classification; do not relabel every failed read as a permission denial.

## Declared bounded outcome read

For independently selected learner/item assertions, the workflow may call
`recommendation_outcome.capture(expected, scope, core_get=..., utcnow=...)` at
REC-LOOKUPS for the before-state, and after processing for the after-state.
Here scope additionally binds inputFingerprint; expected contains exact personId,
learningItemId and learningItemNumber from reviewed intent/resource evidence.
No expected membership is derived from returned recommendation rows.

The target-bound Core callback signature is
`core_get(url, query, timeout=..., headers=...)`. It must use the existing Core REST
client and enforce verified subject/target before and after the call. The only
selected paths are `/hcmRestApi/resources/11.13.18.05/wlfLearningRecommendations/describe`
and its collection GET. Current metadata must expose all existing outcome fields,
collection GET, `findByRecommendedToId` with recommendedToId, and queryable
objectNumber. REST Framework 9, recipient finder, escaped item-number predicate,
fields, onlyData, limit 100 and advancing offsets are fixed by the adapter.

Maximum acquisition is 20 pages/2,000 rows/60 seconds. Repeated identities,
nonadvancing/partial pages, wrong recipient/item/category, unavailable metadata,
denial and timeout fail without fallback or retry. Before/after captures bind
context, intent, metadata, observation times and content fingerprints. Use
`verify_captures` to compare them. Keep `profileLineageSupported=false`; a new
learner/item delta may be observed without proving this profile caused it.
No new public projection for effective audience or originating profile is assumed.

## Genuine remaining provider gap

A public complete-audience reader remains unqualified. Deferred native-list
expansion and destination mapping do not establish complete processing membership:
the native handler can return accumulated members after errors.

Before using any recipient/object/originating-profile projection, its service
owner must qualify status, version, security and completeness semantics. Follow
the [processing and outcome evidence contract](processing-evidence.md) for those
claims. Do not guess endpoints, expose hidden fields, use private SQL or equate
native extraction with the processing audience.
