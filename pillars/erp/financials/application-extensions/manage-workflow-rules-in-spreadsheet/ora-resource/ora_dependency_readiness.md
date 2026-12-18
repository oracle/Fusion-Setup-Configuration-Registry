# SRC dependency readiness

Sources: [product onboarding](../references/product-onboarding.md), [workbook automation](../references/workbook-automation.md), [upload contract](../references/src-upload-contract.md), and [caller contract](../references/caller-contract.md). This is task-local readiness, not cross-task orchestration. Lookups are owned solely by ora_reference_lookups.md.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Product contract | Resolve registered profile and product-owned policy/template semantics |
| 2 | Native capability | Confirm selected template/platform supports the needed constructs and independent readback |
| 3 | Content review | Complete the business review gate before deployment preparation |
| 4 | Live route | Bind selected environment, caller and exact plans to the bundled execution contract. Perform adapter response and readback checks at their owning stages. Obtain customer confirmation of the role or configuration privileges and BOSS policies with exact ZIP deployment approval. |
| 5 | Existing operation evidence | Reconcile upload, attachment and ESS evidence before resuming |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| SRC.PROFILE | Registered product semantics | Yes | All entries | Lookup | Registered repository profile | resolve_workflow_profile | Avoid another product's policy mappings | Onboard missing workflow knowledge | profile identity and product references |
| SRC.WORKFLOW | Deployed workflow identity | Conditional | Authorized upload stage | Verify | Selected target BOSS response | resolve_workflow_identity | Bind upload to the intended workflow | Resolve missing or ambiguous target evidence | workflowId |
| SRC.UPLOAD | Existing upload/job binding | Conditional | Authorized ESS stage | Verify | Saved registration identity and current target readback | verify_upload_job_binding | Avoid stale versions and duplicate submissions | Reconcile conflicting or existing request | Verified upload snapshot |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Current stage has verified compatible evidence | Only the next declared and authorized operation |
| Blocked | Actually missing product capability, platform support or required execution adapter; conflicting configured input, contract-violating response or actual authorization denial | Stop the dependent stage without an alternate route; absence of a separate verifier for a bundled contract is not a blocker |
| Verify | Existing target identity or concurrency evidence needs a fresh read | Only its selected read-only resolver after the task's gates |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SRC.DEPENDENCIES | step | 40 | resolve_dependency | satisfied->SRC.DESIGN;blocked->SRC.ERROR | SRC.DEFAULTS | stop | Evaluate dependencies required for the current stage; do not demand live evidence for local preparation |
