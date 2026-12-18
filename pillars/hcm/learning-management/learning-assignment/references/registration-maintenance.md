# Learning Assignment registration maintenance

Select only for an explicit request to change the Data Loader registration whose
exact root discriminator is `learningAssignmentProfiles`. This is separate from
assignment creation and the read-only capture/preparation route. Reuse the
existing project, active Run Book, configured target, authenticated principal and
diagnosed failure. It does not authorize an assignment load or processing action.

## Operations and approval

Record the user's request, selected operation, exact source object and target,
expected effects and approval basis before external work. Existing approval for
inspection alone cannot authorize a source save. A request to make a reviewed
registration correction may select its necessary baseline generation when that
save side effect was explicitly disclosed to the user; do not infer this from a
request merely to inspect, export or compare. Retain a separate exact-candidate
approval immediately before source staging and before target publication under
repository AGENTS.md. These are distinct operations. They may be approved in one
review only when both exact targets, operations and immutable artifacts are
presented, approval explicitly names both, and staging is followed solely by its
required verification and publication of the unchanged approved artifact. Stop
if any fingerprint or payload changes; approval of source staging alone never
authorizes publication. Do not reinterpret a general request as approval of an
unseen complete publication artifact.

Supported selected operations:

- `generate-unchanged-baseline`: obtain a complete generated source from the
  existing editor without changing any configuration. This can save the loaded
  source and generated JSON, but never publishes to Fusion.
- `stage-source`: apply only the exact approved semantic delta in the existing
  editor, then save/generate once and verify the complete result.
- `publish-registration`: publish one complete immutable registration to the
  selected Fusion origin using the existing Core REST client, then verify the
  hierarchy, operation mappings and fresh template.

Follow the capture/preparation reference for complete-source provenance and
source-to-target binding. Missing or ambiguous identity, source drift, unsafe
paths, unavailable rights or incomplete source blocks dependent operations.
Never use SQL, a partial registration, task-local HTTP, browser publication as
a substitute for the selected Core action, or an automatically retried write.

## Baseline generation

Prefer a complete current read-only export. If none exists, require the selected
save-and-generate scope described above and a fresh unchanged configuration
view in the authenticated registration application. Verify the exact root
identity/discriminator and visible complete hierarchy against current Core
metadata. No field may have been edited, no pending unsaved work may belong to
another person, and no environment publication may occur in this operation.
Present the exact source object and unchanged save/generation effect before
execution. If prior authorization does not cover that disclosed operation,
obtain it before clicking.

In the observed application, **Generate JSON Script** performs the source save
and generation together. Click it once; do not first click **Save**. Stop on
changed app behavior, an unexpected dialog, incomplete output or an uncertain
result. Reconcile read-only rather than retrying. Capture the complete generated
JSON through its exposed generation result (dialog, download, or the current
generation's console output through the installed browser API). A console result
must be complete, attributable to that single action and free of truncation;
do not infer it from application globals or issue a hidden application request.
Keep exact numeric identifier tokens;
do not round them through JavaScript numeric parsing.

Store complete non-secret generated exports under the current project's
`exports/` directory and a curated rollback baseline under `baselines/` when
appropriate. Never retain app session URLs, credentials, tokens, person lists or
attachment bytes. A source containing secrets cannot be persisted or substituted
by a redacted publication artifact. A screenshot or template is not complete
registration source.

## Candidate and compatibility

Read `core.fusion-api.rest-api-client` and its standard Fusion REST reference.
Use its Core authentication and transport unchanged. Through the strict targeted
Core registration reader, verify current target identities, ancestry, attributes
and UCM template. Disable metadata regeneration for these read-only inspections.
Use Framework 9 and bounded same-origin reads.

For publication preflight, GET the selected target's
`/hcmRestApi/resources/11.13.18.05/dataLoaderBusinessObjects/describe` through
Core and verify that the deployed `registerBusinessObject` action accepts
`jsonPayload` with `application/vnd.oracle.adf.action+json`. Advertisement and
read access do not prove publication privilege or deployed remapping behavior.

Require every source component, attribute mapping, translation, REST context,
version, action, override, key definition, URL and exclusion. Preserve the full
graph. Match source and target by exact discriminator, including flex sections;
never copy target-specific IDs into canonical source. If source IDs differ from
target IDs, require proved deployed remapping or a separately reviewed complete
environment-bound candidate. Do not assume indexed source is the deployed build.

Before publication, qualify every `hrc_dl_ui_bus_objects_b.ui_business_object_guid`.
The registration application's generated `SYS_GUID()` text is a placeholder,
not an actual GUID. The indexed publisher reads it as a JSON string and writes
that string into the GUID column, including on matched rows. The column is
NOT NULL and its GUID/seed-set index is unique. Repeated placeholders therefore
make a full multi-component payload unsafe, even when IDs, parents, template
and action signature all match. Reject SQL-function placeholders and duplicate
GUIDs before the first write. For existing objects, preserve authoritative
current target GUIDs; do not invent replacements or rotate identities merely
to make publication pass. The public BO projection may not expose those GUIDs.
When they cannot be established through the selected reader, hold publication
for a compatible publisher that preserves existing GUIDs and generates a real
GUID only for a newly inserted UI row. Do not remove UI rows, use SQL, omit a
NOT NULL value, or retry the failed payload as a workaround. A previously
approved payload containing these placeholders is not publish-ready.

Evidence: the 12 November 2026 attempt failed once with ORA-00001 on
HRC_DL_UI_BUS_OBJECTS_B_U11. Indexed HCM Bronze
TemplatesBusinessObjectVOImpl.java lines 338-428 reads/updates the input GUID
literally; lines 883-911 perform the three merges before template generation;
hrc_dl_ui_bus_objects_b.table lines 69-73 and 523-538 establish NOT NULL and
the GUID/ORA_SEED_SET2 unique index. Code Search's index update was 10 November 2026;
exact target/source build equivalence remains unverified. Retain source staging
separately from failed target publication and reconcile without replay.

For the criterion-ID collision repair, the proposed scope is payload exclusion
for `learningAssignmentProfileCriteria.assignmentProfileCriteriaId` LOCAL and
`personAttachment.assignmentProfileCriteriaId` PARENT only. Keep their staging
relationship, root import-key linkage and all unrelated settings. Keep the
`AttachedDocumentId` registration unchanged; the create helper leaves its value
blank. Check compatibility with advertised PATCH/DELETE URL routing before
applying a global exclusion. User Groups directly demonstrates exclusion of
the criterion's LOCAL field, not exclusion of its attachment PARENT field;
qualify the complete proposed Learning contract independently.

Produce the complete immutable candidate, exact semantic diff, SHA-256,
current complete rollback source, source/target bindings, expected template
effects and any unresolved compatibility. A changed source or target invalidates
the candidate and approval. Missing compatibility remains an explicit blocker;
do not silently broaden the proposed correction.

## Source staging

After presenting the complete candidate and exact delta and obtaining its
immediate approval, recheck the source baseline and use the authenticated
registration editor. Change only the approved fields, then click **Generate JSON
Script** once. Do not also click **Save**. Verify the resulting complete generated
source equals the candidate semantically, retaining all IDs, attributes, graph
relationships, URLs, operations and unrelated settings. Persist the exact
generated bytes and their hash. Saving the source is not Fusion publication.

## Target publication and verification

After a separate immediate approval of the exact complete target-bound payload,
environment and endpoint, recheck all fingerprints and use one Core REST POST:

`/hcmRestApi/resources/11.13.18.05/dataLoaderBusinessObjects/action/registerBusinessObject`

Use `Content-Type: application/vnd.oracle.adf.action+json`, Framework 9 and
`{"jsonPayload": <complete registration>}`. Pin the Core-bound access token in
memory so a POST cannot be replayed automatically after an authentication error.
Never print it or place it in arguments or artifacts. Do not use the editor's
Publish button as an alternative route. On an uncertain result, reconcile through
read-only inspection and stop; do not retry or auto-rollback.

Re-read the exact root and complete hierarchy, every relevant mapping and a fresh
UCM template. Use bounded read-only polling, at most 300 seconds with interruptible
10-second intervals. Require all baseline components/parents/sections, stable
identities, unchanged unrelated fields and the exact approved payload flags.
Capture the source application's raw mapping export if the public API omits
these flags; a screenshot or hand-authored flag dictionary is not target proof.
If target flags cannot be independently established, report that limitation and
hold the FILE load. A publication response or template-generation request alone
is not verification.

Only after complete maintenance verification may ordinary assignment creation
resume under its own Core capture, validation and fresh approval. Preserve the
original file audience and business choices, reconcile earlier attempts and do
not replay a failed request. A rollback is a separately approved complete
publication, never an automatic reaction.

Persist status, stage, failure class, safe diagnostics, source/candidate hashes,
external IDs, remaining limitations, artifact index, run records and token usage
under the existing project. Classify input, catalog/metadata, auth/authz,
transport, Fusion API, timeout, process, persistence and approval failures using
the repository error-handling rules.
