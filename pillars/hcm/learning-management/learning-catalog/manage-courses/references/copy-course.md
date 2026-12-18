# Copy a Course

Use `course_copy_workflow.py` in the Learning Catalog scripts directory for **copy**. Creation, updates and activation keep their Core Data
Loader sessions. Do not route Copy to `course_session_runner.py`, encode it as
a parent create, or reattach the source's Event/SPL activities.

## Intake and source-backed behavior

Resolve one exact Course number and its current title, CAP and visibility through
the declared Course reads. Retain the source CAP unless another destination is
requested. Propose `<source title> - Copy` when no title was provided; disclose
that exact title in the approval preview. Require a distinct, unused title. A
title conflict is also a recovery signal, not permission to overwrite or retry.
Do not impose an Active-only source condition: the reviewed method resolves the
source by number without that restriction. Fusion's create/business rules still
apply to the resulting copy.

The reviewed action has three string parameters:
`learningItemNumber` (the source), `learningItemTitle` (the new title), and
`learningItemCatalogProfileNumber` (the destination CAP). It generates the new
number and ID and explicitly initializes **Draft**. Although Describe marks the
parameters optional, the method requires source/title; this workflow resolves
and sends all three explicitly. Its title-null server message incorrectly names
the CAP parameter; report missing title as an input error.

Copy scope is fixed by the server, with no per-section switches:

- Eligible persistent definition, capacity/waitlist, access-permission and
  assignment-rule settings are copied. New system identities and audit/effective
  dates are initialized. Descriptions, supported languages, effort, instructors
  and certificate configuration are initialized from the source.
- Related materials, assets/artwork, translated descriptions and talent-profile
  items are copied. Translated names are excluded by the translation row's copy
  hook; do not promise preservation of translated titles.
- Private source visibility invokes the copy of `ORA_WLF_ACCESS` audience
  configuration. This is a server side effect of Copy, not an authorization for
  a separate audience write or membership-processing job. Destination CAP
  administration is a separate selection.
- **Activities are not copied**: the Course row's descendant list contains only
  related materials, assets and translation rows. Source Event/SPL activities,
  where-used memberships, learner assignments and completion history remain with
  the source. Copying assignment *rules* is distinct from copying learners.

These conclusions come from the October 29 source review, not from a portable
public API promise or a live mutation test. Current target Describe, loader
registration, identity and scope are required for each preview. The internal
source register retains revisions and the commit boundary.

## Declared workflow

1. Select the active project, Run Book and canonical `CUSTOM_COURSES` task.
   Use Core authentication if the existing session is unavailable. The copy
   adapter does not log in or refresh during a mutation.
2. Build a request with `task=manage-courses`, `operation=copy`,
   `execution_route=direct_rest`, the selected environment/HTTPS host/Run Book,
   `row_id`, `object_key` (source number), `cap_number` (destination), `scope={}`
   and `inputs` containing exactly the three parameters above. `object_id` may
   be supplied as an additional source identity check. Do not put extra edits,
   dates, new activities or audiences into this action.
3. `catalog_foundations.collect` and `catalog_preflight.assess` collect and
   validate the copy snapshot: signed-in identity and complete SCIM roles,
   source/destination scope, exact usable CAP, current source and complete
   membership/metrics/defaults/usage/change requests, copied child metadata,
   Private audience configuration and exact-title baseline. Nonzero source
   learner usage is disclosed, not an instruction to reconcile or migrate it.
4. Qualify the **declared Direct REST exception**: exact current three-parameter
   Copy POST and same-origin action link, plus exact loader registration with
   explicit root `MERGE_DELETE` and no Copy action. Unknown operation flags or
   a newly supported loader Copy operation stop this adapter for route review.
5. Start the live workflow with a new project output directory:

   ```sh
   python3 pillars/hcm/learning-management/learning-catalog/scripts/course_copy_workflow.py \
     --request project/<project-id>/artifacts/<copy-request>.json \
     --project-root project/<project-id> \
     --output project/<project-id>/artifacts/<new-copy-run>
   ```

   `--dry-run --request <file>` validates local intent and prints the action
   without external calls. It does not certify live readiness.
6. Present the returned exact environment, action body, title, destination CAP,
   fixed copy effects and partial-commit warning. Obtain explicit user approval
   **immediately before execution**. Only the same retained process accepts
   `{"command":"approve","previewId":"<current-id>","user_authorized":true}`.
   It also accepts `status` or `cancel`. EOF closes authorization. Saved
   proposals and prior creation approvals never authorize this Copy.
7. On approval, compare fresh source, title, CAP, identity, metadata and task
   bindings to the preview. Changed or expired evidence requires a new preview
   and approval. Reserve a durable source/title attempt before the one POST,
   using Core's origin-bound REST transport and existing private token cache.
   Never retry that POST, including on 401/403, 5xx or timeout.
8. Parse the action-result `result` string `learningItemNumber : <new-number>`.
   Independently resolve that number and follow returned item/child links.
   Verify different ID/number, exact title/CAP, Draft, copied visible fields and
   child metadata, Private audience configuration, empty activities, explicit
   zero learner metrics and preserved source. Missing metrics are not zero.
   Report binary bytes, hidden talent-profile data and materialized audience
   membership as outside the independent REST verification scope.

The result is `VERIFIED` only when all declared visible readback checks pass;
otherwise report the new identity with `ISSUES`/`UNVERIFIED` and retain the receipt.
Do not claim that offline tests or source inspection constitute live acceptance.

## Failure and recovery

The server commits the new Course **before** copying talent-profile items in a
separate application module. An action error can therefore follow a successful
Course commit. A timeout, malformed result or failed readback must preserve the
attempt as uncertain. No automatic compensation, deletion, rollback or replay
is available.

Retain `readiness.json`, `snapshot.json`, `proposal.json`, `submission.json`, `verification.json`
and `state/manage-courses/copy-attempts/<source-title-hash>.json`. A persistence
failure before dispatch prevents the write. A persistence failure afterward
leaves the attempt reserved. Use the returned number if available and the exact
new-title baseline to reconcile; title-only discovery is a **candidate**, not an
accepted receipt or permission to resubmit. Readback can be resumed with the
`verify(request, fact, submission, reads, read_evidence=current_identity_evidence)` API using the exact saved receipt,
current independently verified read access and matching target/Run Book. Do not
construct a successful receipt from a title match. A genuinely new copy/retry
needs explicit user intent, reconciled prior effects, a new title and a fresh
preview/approval; never silently remove the attempt record.

Classify failures as input validation, catalog mismatch, auth/authz,
transport/environment, Fusion API, process timeout, artifact persistence or
approval blocker. Persist safe stage, environment, source/new IDs, artifact
references and next action; omit tokens, exception bodies and signed URLs.
Register the run and artifacts and append estimated token usage in the selected
project through the existing project owners.
