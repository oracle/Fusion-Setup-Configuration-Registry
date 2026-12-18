# Manager replacement and removal

Use this workflow for explicit manager replacement/removal on an existing User
Group. The invariant is at least one distinct remaining manager, not two managers.
Adding a manager uses the existing declared create route. Never remove participant
criteria or materialized managerPersonList rows as a substitute.

1. Resolve the exact parent via resolve_learning_user_group, retain its opaque
   @context.key, and read all managerCriteria pages via the declared child GET.
   Resolve new people using the existing person adapter and duplicate checks.
   Build a snapshot with target, group_key, complete=true, source_ref, checked_at,
   and items (criteriaId, sourceType, sourceId). Never treat incomplete reads as zero.
2. Call scripts/user_group_managers.py plan_manager_update with resolved addition
   PersonIds and exact removal criteriaIds. The helper supports direct ORA_PERSON
   managers; non-person rules require verified population semantics and remain
   blocked for this workflow. Count distinct people, preserving participant roles.
   Existing additions are no-ops; missing removals or contradictory requests need
   correction. A zero-manager final state is blocked before any write.
3. Preview the target, current/final manager set, exact addition operations and
   exact removal criteria in order. Retain the proposal_sha256 for integrity.
   Revalidate the baseline before starting; a changed manager set needs review.
   Use the live Data Loader approval for additions and removals; do not add a
   duplicate task approval. No direct REST mutation fallback is permitted.
4. Add all replacements first and read back the persisted relationships. If adding
   or verifying any replacement fails, stop: keep the old manager; report any
   successful additions and only propose remaining work. Never roll back by
   deleting the original manager. An in-place sourceId PATCH is not used because
   its atomic replacement semantics have not been verified.
5. Removal route: core.data-loader only. Before EACH removal load's final preview,
   read all manager criteria again and call removal_request. The helper returns
   a candidate managerCriteria row, not execution authorization. Validate its
   exact learningOrganizationItemKey, criteriaId and RestAction=DELETE against
   current registered fields, parent mapping, supported deletion and item URL.
   Run scripts/user_group_registration.py validate_criteria_registration with
   fresh Core metadata and saved registration evidence as described in
   manage-user-groups.md, Existing-Parent Criteria Loads.
   Keep the composite key literal; the loader owns URL encoding. Missing fields
   or unsupported mapping block the load; do not substitute numeric parent IDs.
   Add date-effective controls only when the live registration requires and
   supports them. Generate a minimal workbook through Core, validate the captured
   row against the guarded candidate, and use the same live session's preview
   and approval. Never include a root deletion or a materialized manager row.
   Submit one removal at a time, monitor to terminal status and verify before
   preparing the next. already_absent means reconcile, not submit again.
   A changed manager set invalidates affected preparation. No direct REST DELETE.
6. Continue automatically after accepted initiation through the
   [post-save workflow](user-group-decisions-and-processing.md#post-save-execution);
   do not wait for a separate status request. Bind removal follow-up approval to
   `CRITERIA_DELETE`, with child rows still using `RestAction=DELETE`.
   Read back after each removal. Call verify_manager_update at the end and report
   mismatches separately. Preserve successful changes if later work fails; offer
   continuation for missing work only. After verified completion, use the approved
   automatic reconciliation workflow when any criteria remain associated.

This manager-maintenance route does not authorize root or participant deletes,
new roles, or unapproved operations. Generic preparation
rejects manager membership-changing PATCH and DELETE rows and directs them here. Title/linkage-only PATCH rows remain allowed; they do not replace a manager.

Fresh readback detects observed concurrent changes but is not an atomic server lock.
Do not claim it prevents every concurrent last-manager race; use server-enforced
constraints/concurrency controls when documented by the target contract and report
any server rejection without unsafe retry. No manager mutation is executed by the
local planning helper itself; the active skill delegates approved operations to
Core Data Loader. A safety-ready candidate is not a claim of live registration
support or successful deletion.
