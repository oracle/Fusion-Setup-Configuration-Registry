# Library Goal identity and completion

This contract applies to both Library Goal owners and supersedes any statement
that REST default-expression flags prove a generated identity relationship.

## Provider preparation

Preserve an explicitly supplied GoalExternalId. Native ContentItem HDL maps it
to ItemText12 through the existing VO crosswalk and checks the current full
template, writability, datatype and length. For omitted IDs, the native resolver emits `identityFinalization` only when the
full template confirms the native update key, field, length and update operation.
Persist that record before Core capture and follow the staged procedure below.
Explicit blank IDs remain invalid. Do not invent IDs, substitute ContentItemCode,
or assume REST defaults run in HDL. A local validation failure is not evidence
that native HDL is unsupported and must not select FSCR automatically.

REST default-expression flags permit the existing REST omission path, subject
to exact-name/type duplicate controls. They do not reveal the expression or
prove GoalExternalId equals GoalId. FSCR REST-backed loading must verify its
actual registration and defaulting contract before using that path. Show the
expected identity behavior in the owning business review. Every omitted-ID
create must verify a non-null GoalExternalId equal to returned GoalId as an
owning-workflow requirement, even when REST metadata is absent. A supplied ID
must instead match the approved supplied value. Failed verification blocks
activation and completion; it never authorizes another create.

For native or FSCR HDL omitted-ID creates, a successful create with a blank
External ID enters a narrow update subtask under the same owning Goal Library
Run Book task. Confirm the Core load result and fresh exact inactive goal first;
preserve every nonblank External ID. Prepare an update setting External ID to
the string form of the returned GoalId using the provider's current update
contract. Run Core's normal capture, validation, preview and separate approval,
then re-read the goal and require equality before task completion. The create
approval never authorizes the update. REST creates retain their own verified
default-expression contract and do not enter this HDL follow-up path.

## Repair of existing missing IDs

A missing ID on an inactive goal may be repaired only with fresh exact identity,
current writable metadata and supported provider/key/concurrency evidence.
The repair sets GoalExternalId to the string form of the freshly read GoalId,
within the current length limit. Preserve any existing nonblank external ID.
Use the existing provider selection and exact mutation preview/approval gates.
Verify the repair before separately previewing activation. Do not delete or
recreate records to repair an absent ID. The create resolver is not an update
adapter; use the owning update workflow.

## Completion evidence

Fusion loader success and dashboard Completed do not establish owner completion.
Apply [business-completion evidence](task-completion-evidence.md). The owning
workflow must provide exact task/plan-bound results for every approved nested
operation, followed by its final completion decision reference. An aggregate
passed flag cannot stand in for missing identity or lifecycle checks. Do not
copy evidence between Performance and Development tasks sharing a TaskCode.
Expected post-create omitted-ID work is External ID finalization under the same
still-unverified business task; the native helper's persisted repair stage names
remain unchanged for compatibility.

## Loader display

Review the resolved business rows and identity/lifecycle intent during owning
DESIGN, before Core capture. Core's validation/approval response remains unchanged;
the Goal Management wrapper forwards it unchanged. Do not add a second loader
approval, custom renderer, or duplicate approval prompt.

## Native staged identity finalization

The owner uses `scripts/library_goal_native_identity.py` with the normal native
loader; this helper performs no external writes and grants no approval.

1. Run the normal native resolver. Persist its `identityFinalization` under the
   task's current project artifacts before creating a Core session. The binding
   includes environment, type, exact normalized business rows and native update
   capability. Keep it across resume; do not regenerate a plan after submission.
   Show business rows plus inactive-create, identity-finalization and desired
   lifecycle intent in DESIGN before Core's unchanged approval preview.
   If an older or interrupted run submitted a create without the persisted
   record, do not regenerate or replay that create stage. The owner may use
   `library_goal_native_identity.adopt_successful_create` only with confirmed
   Core success and exact request/content IDs, zero failed rows, complete
   successful-goal correlation, original approved business values, fresh exact
   inactive read and current native update capability. Persist its adoption
   record before any repair preview. Ambiguous evidence blocks adoption.
2. At every staged Core session supply `nativeIdentityStage` in the existing
   loader guard's preconditions: `recordPath`, current `record`, `operation`
   (`create`, `repair`, `activate`), Core `sourceFingerprint`, and either
   `capturedSemanticRows` (create) or `capturedNativeRows` (updates). Derive these
   from Core's captured source; never reread mutable source files. The create
   semantic rows must equal the original normalized intent, before technical
   enrichment. Updates must equal the helper's exact `next_rows`. Include current
   native schema, exact-key, scope and concurrency validation in the usual nodes.
3. The guard persists `mark_dispatch` before sending approval to Core. Bind the
   returned request ID using `bind_request` and persist it. On an uncertain
   outcome leave the dispatch marker and reconcile; never rerun create or a
   submitted update. Respect Core's user-triggered monitoring contract.
4. After load monitoring, correlate successful records to this create request
   using source keys and exact name/type reads.
   Correlation is an evidence requirement, not a requirement for a separate
   correlation API: reconcile the preserved approved source keys/business rows,
   confirmed Core request/content and successful-load results, duplicate checks,
   and fresh exact name/type read-back. A name match alone is insufficient;
   ambiguous or partial correlation must still stop. Use only the selected
   workflow's declared reads; do not invent an additional API prerequisite.
   Complete all owner field checks
   excluding only the pending omitted external ID; pass `business_verification:
   passed` only for those rows. Call `reconcile` with fresh environment/read
   evidence, successful-create IDs, current external-ID length and desired active
   outcome. Persist its returned record. Partial success blocks completion and
   automatic replay; reconcile remaining scope explicitly.
5. `repair_prepared` supplies only missing IDs on inactive goals as
   `ContentItemId, ContextName=GOAL, ItemText12=GoalId`. A nonblank mismatched ID
   blocks and is preserved. Run the native update preflight and the
   `scripts/native_identity_repair_session.py` guarded Core session. This
   session requires the exact task `--sequence`, `--operation-sequence` and
   owner-bound `worker_journey_task_id` values. It captures the single DAT, obtains
   fresh Run Book and exact-goal reads
   before preview and again before approval, persists the dispatch marker,
   then binds the accepted request. Its Core preview requires a separate user
   approval; no load is sent by starting the session.
   Read back and reconcile again. Identity must pass before activation rows are
   returned. A supplied external ID must match its approved value.
6. `activation_prepared` supplies only verified inactive goals as
   `ContentItemId, ContextName=GOAL, ItemText1=A`. Use normal activation preflight
   and Core approval, then fresh verification. An explicit inactive outcome
   completes after identity verification; omitted lifecycle intent still follows
   the existing choice contract.
7. Include the final record as `native_identity_finalization` in lifecycle
   handoff, along with each GoalId, GoalExternalId and `approved_external_id`
   when explicitly supplied. Only `verified_complete` with matching goal scope
   passes handoff. Required lifecycle verification remains mandatory.

## FSCR HDL omitted-ID follow-up

After a confirmed FSCR create, use
`scripts/library_goal_fscr_identity.py:prepare_fscr_repair` when fresh exact
read-back finds a blank External ID. Require the live registered `libraryGoals`
ADF_REST update contract, the successful create's GoalId correlation, inactive
state and full business-field equality. Its only proposed row is a PATCH of
that GoalId's External ID to the same ID. Send that row through Core Data
Loader's normal FSCR capture, Task Hook, preview, approval and load; do not
reuse the create session or approval. A nonblank mismatched ID, unavailable
registered update route, partial load or ambiguous identity stops the subtask.
Verify the updated External ID and all original fields before owner completion.

## Recovery after a terminal repair upload failure

Use `record_repair_terminal` at the existing Goal Management guard/session handoff
for a single native `ContentItem.dat` repair. Supply `coreSourceNames` in
`nativeIdentityStage`, derived from Core's captured `nativeSources`, not a reopened
file. The guard binds the actual returned terminal event to its current dispatch,
environment and preview reference, and persists only sanitized outcome facts.

The supported Core contract is `_upload_and_initiate_prepared`: an upload must
return a valid Content ID before `_initiate_data_load` runs. For this single DAT
route, a terminal `failure` at `ucm-upload`, `confirmedUploads=[]` and
`submissionStarted=true` establishes `initiation_not_reached`. This does not prove
UCM stored nothing: retain `upload_acceptance=unknown`. The broad submission flag
alone is not evidence. Do not parse Markdown to authorize recovery.

Core's terminal upload failure (including a terminal uploader error) differs from
loss of the host/session channel without a terminal event. Missing/unbound terminal
events, cancellation, multiple sources, ZIP routes, confirmed uploads, known
requests and initiation/session-stage errors do not qualify. Do not manufacture
Core outcome fields. Historical recovery requires preserved tool-event provenance
and correlation to the exact original single-DAT session, operation and attempt;
otherwise remain blocked. A diagnostic summary or absent data set alone is insufficient.

After a user requests recovery, pass the recorded `repair_outcome` and fresh
complete exact-goal reads to `prepare_repair_recovery`. It preserves the original
binding and dispatch and returns only still-missing IDs on verified inactive goals.
At the next guarded dispatch the prior attempt and outcome move into
`dispatch_history` before recording the new attempt. Never delete history,
regenerate the original identity plan, replay creation or overwrite nonblank IDs.

Establish authentication using Core's supported workflow and start a fresh Core
session. Repeat current metadata, exact-key, concurrency, task and captured-source
checks. Use the unchanged Core preview and fresh contextual approval; recovery
intent alone is not execution approval. No automatic POST retry, second approval
prompt, provider fallback, or token injection is introduced. Potential orphan UCM
content is unresolved; do not delete, reuse or search it through undeclared routes.
Monitoring remains user-triggered and activation remains a separate stage.

Persist the returned owner record before the new session. Store only redacted
outcomes, references and external IDs, not Core previews, approval JSON, payload
copies, source hashes or authentication material. On persistence failure retain
the uncertain dispatch and stop. The helper grants no approval and performs no
external operations. Classify auth separately from privilege failures and report
unsupported recovery paths explicitly.

Compatibility checks must exercise actual Core terminal events with mocked
transport, prove upload failure does not call initiation, and test the owner guard,
result persistence, lost events, initiation failure, multiple sources, fresh
approval and history preservation. Recheck this contract when Core changes.
