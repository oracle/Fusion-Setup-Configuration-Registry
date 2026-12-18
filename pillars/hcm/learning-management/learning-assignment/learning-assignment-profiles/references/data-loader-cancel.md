# Cancel a Learning Assignment Profile with Data Loader

For ordinary cancellation select `core-data-loader-profile-cancel` before
preparation. Use `scripts/profile_edit_loader.py:open_session` with
`operation="cancel"`; the existing `EditSession` class supports both edits and
cancellation. Core owns private capture, rule validation, immutable preview,
approval, serialization, upload and initiation. No task-local REST write is
performed. Explicit direct REST requests can still select the separate
[lifecycle workflow](../ora-resource/ora_lifecycle_execution.md) before preparation;
an unavailable loader mapping or failed load never selects it automatically.

## Intake and current checks

Enter through the implementation router and reuse the selected project,
environment, active Run Book and ready `CUSTOM_LEARNING_ASSIGNMENT_PROFILES`
task. A new project retains the prevalidation run-or-skip checkpoint. Retain
the supplied exact profile reference and prior business answers. Cancellation
does not use the edit-area or audience questionnaire.

Use the lifecycle's existing identity, access, dated exact-number profile,
catalog-owner and complete criteria/record readers. Only Active administrator
profiles qualify. Both Once and Continuous processing remain supported under
the existing operation rules. Do not apply creation-only publication checks,
require Continuous processing for cancellation, or interpret response rows as
distinct profiles without the existing identity comparison.

Before lookup-backed questions, call `client.cancellation_options(identity,
today=product_date)` and pass its current private observation to
`lifecycle_intake.questions`. Present the full current menus for learner outcome
and cancellation reason. Enabled/effective reason eligibility is verified through
the advertised LOV and exact Common Lookup setup owner. Never guess a code or
switch lookup views on denial. Reuse explicit answers while still eligible;
retain pending asynchronous question keys until answered.

`lifecycle_intake.request` resolves the choices into native intent. Preserve
history by default (`excludeEnrollmentFromHistory=N`). An explicit Y requests
logical Deleted outcomes instead of the chosen Withdrawn/Incomplete outcome;
disclose that effect before approval. Comments are optional unless current
metadata requires them. Keep choices, business answers and learner rows private.

## Prepare and approve one cancellation capture

1. Load the current `learningAssignmentProfiles` schema through Core metadata
   with `allow_aliases=False`, `allow_attribute_schema_fallback=False`,
   `sample_attribute_lookup=False`, and `fscr_business_object_lookup=False`.
   Require the actual ADF_REST UCM template and registered cancellation fields.
   Use the existing deployed-registration reader for the root only. Do not
   require an unused criteria enclosure, repair registration, or substitute a
   saved sample for unavailable current metadata. Follow the existing
   [published URL defaults](published-registration-defaults.md) and exact
   returned-item addressing contract for both number-key and explicit import-key
   registrations.
2. Call `profile_edit_loader.open_session(client, request, identity=identity,
   owners=owners, time_zone=product_time_zone, schema=schema, args=core_args,
   journal=Journal(active_project))`. `core_args` is the existing Core upload
   parser namespace with the selected project task and no readiness override.
   Use `verification_scope="full"` (the default); cancellation rejects a
   configuration-only scope before capture. A workflow-selected registration
   observer retains the edit adapter's existing prerequisites and fresh reads.
3. The adapter privately prepares `LifecycleSession` to reuse cancellation
   business rules and current metadata. It does **not** call that session's
   `approve` or `submit`. Its compiled workbook has one populated root row:
   `RestAction=PATCH`, `effectiveOf=RangeMode=UPDATE`, the verified existing
   profile key, the exact returned-address import key, `assignmentProfileStatus=
   ORA_ASSIGN_INACTIVE`, the chosen `targetAssignmentStatus` and
   `statusChangeReasonCode`, explicit history N/Y, and any supplied comment.
   No root DELETE, POST, audience row, renewal field or ordinary edit is allowed.
   Current registration must include every selected field without excluding it
   from the payload. `capture_requests` returns exactly this one request.
4. Show `session.summary()` in business language: target and exact profile,
   Active to Inactive, chosen learner outcome, reason, optional comment, history
   effect and Data Loader route. Report current eligible Active counts from the
   complete baseline separately from historical records. A queued load cannot
   enforce the REST If-Match version, even though baseline, access, current
   choices, schema, registration and exact captured rows are checked again.
5. Render `session.preview()`'s Core Markdown verbatim. After explicit approval
   of that Core preview, call `session.approve(preview_id,
   user_authorized=True)`. This is the one execution approval. Do not collect a
   second REST approval or transfer a previous REST preview/approval to the loader.
   Preparation and pre-dispatch reads retain their five-minute freshness and
   same-product-date checks; drift requires a fresh capture and Core preview.

## Monitor and reconcile

Return Core's initiation report, then follow the existing
[Learning Data Loader monitoring](../../../learning-management-common/references/data-loader-monitoring.md)
contract for the original request. Bound polling through Core's processing limits.
Track import status and diagnostics independently of product state. Never claim
cancellation from upload, initiation or an Inactive profile alone.

After terminal import call `session.check()`. It independently reads the exact
profile and all criteria/assignment records, verifies saved cancellation fields,
Inactive state, preserved unrelated settings and criteria, and the selected
outcome for every baseline Active record. Completed and other historical
assignment states must remain unchanged. Missing records do not prove logical
deletion. New assignment rows absent from the approved baseline require review.
Pending or failed learner processing, altered history and inconsistent
readback retain a nonzero result; they cannot be waived with configuration-only
verification. The result's `load_status: check_core_receipt` explicitly leaves
import verification with Core. Report success only when both layers pass.

The existing journal reserves the loader attempt before upload and retains only
safe target/profile identifiers, operation/route, timestamps, hashes and actual
load/content IDs. Failed or uncertain submissions must be reconciled from their
original receipt without replay. Polling timeout reports target, cancellation,
task/profile, request ID, last status, elapsed time and read-only continuation.
Persist redacted diagnostics and token estimates in the active project. Do not
submit Process, a replacement ESS request, or a search ingestion job from this
cancellation route.

## Evidence boundary

Current target schema, mapping, permissions and exact approval remain required for each execution.



Latest HCM readiness checked 17 November 2026: [26D](https://docs.oracle.com/en/cloud/saas/readiness/hcm.html).
The cumulative [Profiles PATCH contract](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-learningassignmentprofiles-learningassignmentprofilesuniqid-patch.html)
documents profile update fields, returned resource keys and Effective-Of. The
existing Core loader adapter and current deployed metadata qualify loader
serialization; that public REST contract alone does not prove a tenant load.
