# Learning Resources workflow

Use the selected task's current capability and readiness contract. The packaged
owners cover Training Suppliers, Classrooms and Instructors; operation support
and required evidence differ by task.

1. Resolve the active project, environment, task and requested operation. Follow
   [capability boundaries](capability-boundaries.md); a missing contract blocks
   that operation.
2. Collect the requested business values using [intake and templates](intake-and-templates.md).
   Preserve existing values and source-row identity; do not silently default an
   explicit input.
3. Check [mandatory prerequisites](mandatory-prerequisites.md), identity,
   privileges, resource visibility, references and current state through the
   declared owners. A successful read does not establish write authorization.
4. For creation, follow [Supplier creation](supplier-creation.md),
   [Classroom workflow](resumable-classroom-workflow.md), or the Instructor task.
   For maintenance use the separate [Supplier](supplier-maintenance.md),
   [Classroom](classroom-maintenance.md) or [Instructor](instructor-maintenance.md)
   contract. Do not reuse a creation approval for maintenance.
5. Core Data Loader owns immutable source capture, task-rule validation, the
   exact preview, contextual approval and submission. Conditional ESS follow-ups
   must be disclosed in that preview under the Learning approval policy.
6. Retain accepted request identities, check terminal processing and perform
   independent readback. Separate accepted submission, loader success and
   verified business outcome. Preserve partial success and never retry an
   uncertain write automatically.

Persist sanitized diagnostics in the active project: stage, failure class,
operation, environment, artifact references, returned request IDs and next action.
Redact credentials, tokens and sensitive person or business payloads. After a
timeout report the last status and resume path; do not submit a replacement job.

Manage Training Suppliers and Manage Classrooms always use `core.data-loader`
for setup creation. Read-only verification remains separate from submission.

## Run Book task-extension diagnostics

Extending a Run Book belongs to core.runbook; it is not classroom creation.
For HTTP 400, retain the failed extension stage, sanitized target/task identity,
response status and correlation ID. If extension failed before resource setup,
report that neither write was reached. Preserve the prepared inputs and resume stage.
Do not
retry the mutation automatically. Read the Run Book back and confirm that the new
tasks are absent before proposing a corrected extension through its owning workflow.
An existing accepted request must be reconciled before any new submission.
