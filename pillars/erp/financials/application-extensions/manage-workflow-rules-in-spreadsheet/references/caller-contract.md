# Calling the workflow rules task

Invoke `erp.financials.application-extensions.manage-workflow-rules-in-spreadsheet`
through the active project route. This task owns SRC mechanics; product-specific
tasks retain their catalog identity, policy semantics and prerequisites.

## Inputs

| Input | Contract |
| --- | --- |
| Workflow | Exact registered workflow code and workflow directory; common profile defaults |
| Originating FSM task | Registered caller's real catalog task, carried as `fsmTaskCode` in selection and run evidence |
| Product knowledge | Profile reference navigation, output contract, template and capability evidence |
| Preparation | Policy/SOP for assisted preparation, or a user-supplied native ZIP |
| Workspace | Initialized project, fresh artifact paths and project `exports/` paths |
| Target and approvals | Selected environment and the existing content-review and deployment gates |

Use `policy_workflow.py select-workflow --workflow-code <code> --task-code <task>`
to resolve the registered profile. Pass that profile and the selected
`--task-code <task>` explicitly to `copy-template`, `intake`, `prepare`,
`upload-handoff`, or `prepared-zip-handoff` as applicable. Omitting the task code
retains the profile default (the shared owner for Invoice Approval). Native
stages reuse the task recorded in prepared validation evidence.
Selection must be unique; unknown or ambiguous workflows
block. Do not change a profile during a run: its hash and task identity are bound
to evidence. The task's manifest identity remains the owner of the implementation;
run `fsmTaskCode` records the originating task in preparation/handoff context.
Upload/ESS operation plans bind the registered originating task from ZIP validation
before approval hashing; attachment and upload evidence must match that task.

## Adding a product-specific caller

1. Generate the real product task using `pillar-skill-gen` and its actual catalog
   context. Do not invent a task code for a future example.
2. Add a dependency/reference to this task and keep product knowledge under that
   product. Register its supported task code and verify the template contract.
3. Register the workflow/profile in `workflow-directory.json`. For a task other
   than this owner, include its exact catalog code in that entry's `allowedOriginatingTaskCodes` list.
   Set `defaultOriginatingTaskCode` if that task should be selected when no
   originating task is supplied; otherwise the common SRC task remains the default.
   A separately registered workflow directory may reuse the same implementation; callers
   must select by both workflow and task when otherwise ambiguous.
4. Follow [product onboarding](product-onboarding.md), including template mapping,
   native verification and target contract evidence. Registration is not runtime
   certification or authorization. Unsupported template features remain blockers.
5. Call this task's procedures; consume its workbook, review evidence, ZIP,
   upload/attachment identifiers and ESS outcome. Preserve partial failures and
   resume the same recorded operation. Never weaken the review or retry gates.

Invoice Approval registers `ORA_MANAGE_PAYABLES_WORKFLOW_RULES` as an alternative
Payables caller while retaining the common task default. The three non-approval
Payables packages default to `ORA_MANAGE_PAYABLES_QUEUE_DEFINITIONS` (**Manage
User-Defined Rules for Payables**); they do not accept the invoice-approval task.
Projects packages default to `ORA_PJF_MANAGE_USER_DEFINED_RULES` (**Manage
User-Defined Rules for Project Management**). The common SRC task remains an
explicit reusable entry point, but its selection still loads the selected product
task's configuration security. A task serving several workflows does not select one.

The deployment planner checks the caller's saved Run Book skill path against the
registered product task. It uses the shared SRC task-rule registry and preserves
the caller's task code, name, skill path and sequence. Deployment still requires
the selected workflow to allow the caller's task code.

Every directory entry declares `securityTask`, a safe repository path to its
security-owning task's `references/security-requirements.json`. That contract
contains the exact task identity, seeded role name/code and configuration privilege
names/codes. It is separate from a workflow profile. The common loader consumes
it, returns it at selection and includes its current digest in profile integrity.
The requirements resolver loads it from registered workflow/caller identity,
never from caller-supplied privilege lists. Display the seeded role and the
associated privileges for an approved custom role; either role option still needs
the required BOSS policies.
The common deployment approval asks the operator to confirm the required access.
The requirements resolver supplies declarations for that prompt.

Do not infer an SRC caller from a similar task name or use prerequisite enablement
tasks as upload identities. See each directory entry for its explicit caller list;
registration does not certify template or target support.

## Migration of existing runs

The former common SRC package moved here; there is no second implementation.
Historical project evidence stays immutable. Old plans containing the former
script paths or adapter hashes must be reconciled and regenerated through the
new path before execution. Do not rewrite hashes or move reviewed workbooks to
make a historical approval appear valid. Retain existing external request IDs
and use read-only reconciliation rather than resubmitting accepted operations.

Profile resolution and Markdown exception tables follow the [common profile contract](workflow-profile.md).
