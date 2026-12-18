# Goal Management business-completion evidence

This is a local postcondition for both Goal Library variants, Review Periods
and Goal Plans setup tasks. The
existing approved workflow and Core Run Book own the task instance, ordering,
approvals and pause/resume. This contract neither introduces a workflow engine
nor changes Fusion's observed status. Core Data Loader may report a task as
Completed before all requested business operations have finished. Present that
status unchanged in Core dashboards and explain any outstanding owner outcomes
separately. Never report the business task complete solely from `COM` or a
successful load.

## Inputs and output

Use `scripts/goal_task_completion.py:assess_completion(task, plan_fingerprint)`.
It is a pure validation function: no network, polling, mutation, scheduling or
artifact writes. It consumes the exact task selected by the existing workflow
and returns machine-readable `status`, `complete`, `reason` and, when relevant,
`outstanding_operations`. Status is `pending`, `failed`, `ready_for_review` or
`passed`. These are validation outcomes, not replacement Run Book statuses.

The task retains its existing exact sequence, task code, offering, functional
area and skill path. `operations` contains the approved nested operations,
each with a unique positive integer `sequence` and nonblank `activity`. Preserve
the approved activity text and plan fingerprint. Resolve all requested business
outcomes during DESIGN; a create-only list cannot represent a request that also
includes identity finalization, goal associations, eligibility or activation.
Do not infer new scope from free text during completion checking.

For both Library Goal variants, call
`library_goal_lifecycle_handoff.prepare_create_operations` during DESIGN,
before the first create preview. Use the resolved source lifecycle intent,
selected provider's verified create status and staged identity-finalization
requirement, and any explicit active downstream dependency. Include its nested
`operations` in the task plan presented for review; do not reduce them to create
alone. An identity-finalization operation may pass by fresh verification without
an update when the approved identity is already present. Explicit inactive intent
adds no activation. An omitted status without an active dependency leaves
activation optional; retain that choice for the existing lifecycle handoff,
without approving an activation mutation. If the user later selects activation,
use normal plan review to include it before its separate Core preview. A lifecycle
conflict requires clarification before preview. Never replace an approved plan
or rewrite its evidence with newly generated operations.

After each verified stage, continue preparing the next required operation under
the same task, using its existing approval gates. Present the business summary
for each mutation. Do not advance to the next task on create success alone.

The owning workflow supplies `owner_verification` with:

- `task`: the exact five identity fields above plus the Core-bound
  `worker_journey_task_id`, preventing evidence reuse across Run Book instances;
- `plan_fingerprint`: the current approved configuration plan;
- `status`: `pending`, `failed` or `passed`, and `evidence_ref`;
- `operation_results`: exactly one result for every approved operation, retaining
  its `sequence` and `activity`, with `status` and `evidence_ref`; and
- `completion_decision_ref`: the project decision reference for final task
  confirmation, present only after final verification and contextual user
  confirmation, or satisfaction of an explicitly approved conditional completion.

Operation result statuses are `pending`, `submitted`, `unknown`, `failed` and
`passed`. A pending result must reference evidence that this exact operation has
not been dispatched, or a reconciled outcome proving a separately approved new
attempt is safe. Absence of a result or a missing request ID does not prove that.
Passed evidence comes from the owning object's fresh field, identity, lifecycle,
association or assignment checks. A loader success flag alone is insufficient.
This is trusted workflow evidence, not consultant-authored assertions to accept
without performing those checks. Do not persist or replay Core approval objects.

For Library Goal creation, run `library_goal_lifecycle_handoff.py` and require
`lifecycle_ready: true` before marking the final lifecycle outcome passed.
Require verified External ID equality (or the approved supplied ID) for each
created goal. For Goal Plans, verify every requested child/eligibility association
and requested final status; requested assignment also needs the existing ESS
terminal-success and assignee-reconciliation evidence. Retaining an explicitly
inactive goal requires no activation or activation approval.

For Review Periods, verify exact identity, dates, requested status and any
requested change through fresh owner reads and applicable usage checks before
final review. A prior successful create or Core COM cannot close an amended
update. Use the same operation-result and final-decision record above.

## Existing workflow integration

`resolve_controlled_next_task` consumes this validation for all three task codes
covering the four object types before advancing past a remote Completed row.
It permits the exact current
owner to reconcile missing evidence and blocks later tasks. Its
`CURRENT_TASK_VERIFICATION_REQUIRED` result is not write authorization. The
existing loader and REST guards additionally call `validate_pending_operation`
when that result applies or owner operation evidence is already present, even
if the remote status later changes. Their `preconditions.taskOperation` contains only the
selected approved operation's `sequence` and `activity`. Submitted, unknown,
failed and passed operations cannot be submitted again through this condition.
An outstanding submission, unknown outcome or failure anywhere in this task
requires reconciliation before a further write, even if that write is pending.
All existing provider selection, source validation, approval, exact target,
duplicate, concurrency and dispatch guards still apply.

Before native External ID finalization, the existing workflow binds each exact
task to `worker_journey_task_id` using Core Run Book's returned identity. Supply
`--sequence` and `--operation-sequence` to `native_identity_repair_session.py`.
Its fresh Core list is joined by WorkerJourneyTaskId and ParentWorkerJourneyId;
task names and shared task codes are insufficient. Missing or ambiguous bindings
stop for read-only Core reconciliation. Never guess an ID or use array position.

Use “External ID finalization” for the expected omitted-ID create follow-up.
The existing native stage names such as `repair_prepared` remain compatible.
An unrelated existing broken goal still follows its separate repair contract.

Apply the [project monitoring choice](loader-validation.md#project-monitoring-choice)
before the first load preview unless the same bound project already has an
explicit instruction or recorded choice. Retain that instruction/choice and its
scope in the existing project decision record across all applicable tasks,
child loads, lifecycle stages and resumed sessions. An affirmative project-wide
choice is an explicit request to monitor the bound submissions and prepare the
next permitted step after verified success; do not ask for that permission
again per load. Declined/unanswered choices do not authorize Data Loader
monitoring, and ESS retains its existing approval-and-monitoring contract.
Invoke only Core's status helpers within the authorized scope. Load approval
alone never grants monitoring permission; Core's user-triggered monitoring,
timeout and failure-recovery rules prevail. Monitoring consent is not final
business-completion confirmation or authorization for a Run Book PATCH.
An expired load preview always requires a fresh Core preview and approval.

Once the required business outcomes pass, present one final task review. The
business confirmation is separate from each Data Loader approval. Any actual
Run Book status PATCH remains a Core Run Book operation with its own declared
authorization. If Fusion already reports COM, do not reopen/recomplete it to
simulate the local business review. State the observed remote status accurately.

## Persistence, failures and compatibility

The caller uses existing Core project artifact/version/registry services and
the owning skill's declared validation-result and skill-run outputs. Store
sanitized owner outcomes, decision references and known external IDs under the
active project, never reusable skill source or chat alone. Do not store payload
copies, Core previews, source hashes, tokens or credentials in this evidence.

Missing, malformed, stale-plan or cross-task evidence returns pending and blocks
completion. It does not prove business configuration failed. Malformed mutation
preconditions raise ValueError before dispatch. Classify these as input_validation
or approval_blocker at the owning workflow boundary. Retain successful outcomes
on partial failures and unknown dispatches; use existing Core diagnostics and
timeout rules. This validator has no retry policy because it performs no I/O.

Legacy aggregate `owner_verification` and remote COM are insufficient for final
completion. Reconcile the existing approved operations and fresh business state
without replaying creates. If the old plan omitted a required business outcome,
use the existing plan-review process before any additional mutation. Do not
silently fabricate a passed operation or a completion decision reference.
