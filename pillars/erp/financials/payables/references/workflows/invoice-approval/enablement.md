# Invoice Approval enablement

Owner: Payables SME with SRC and security reviewers. Applies to
`FinApInvoiceApproval`, originating task
`ORA_MANAGE_WORKFLOW_RULES_IN_SPREADSHEET`.

This repository checklist describes prerequisites for the declared SRC route;
it is not a release certification or permission to provision a BPM workflow.
Bind target identity through the selected workflow and handle actual access
denials from its normal operations.
Use the shared [security requirements](../../../../application-extensions/manage-workflow-rules-in-spreadsheet/references/manage-workflow-rules-security.md)
for the product-task configuration access and shared BOSS policies. Invoice Approval
loads [Payables task security](../../../manage-payables-workflow-rules/references/security-requirements.json):
Financial Application Administrator (`ORA_FUN_FINANCIAL_APPLICATION_ADMINISTRATOR_JOB`)
or an approved custom role containing Manage Financial Applications Workflow Rules
(`FUN_MANAGE_FINANCIAL_APPLICATIONS_WORKFLOW_RULES_PRIV`). Completion is the terminal
ESS outcome, as defined by the owning skill; this checklist adds no post-ESS
transaction or BPM acceptance gate.

Present this product's requirements together with the shared
[task requirements checklist](../../../../application-extensions/manage-workflow-rules-in-spreadsheet/references/task-requirements.md)
as soon as Invoice Approval is selected. The SRC execution session coordinates
the technical checks below. Role, application/ESS privilege and BOSS grants
must have current authoritative target- and principal-bound access-review evidence
before live execution under the shared preflight contract. Verify the chosen seeded
or custom role membership and effective configuration privileges; displaying the
requirements does not assess grants. Missing, stale or denied evidence blocks the
dependent live stage. Handle actual denials with specific remediation.
The shared skill's bundled contract defines resources, payloads, attachment
behavior and the ESS binding. It needs no other local project or backend
checkout. Compare plans internally and use adapter response/readback checks at
their owning stages; do not ask the user to verify those configured contracts
or require a separate deployment-verification adapter.
Disclose known non-access adapter gaps at selection. Deployment authorization is recorded at intake; accepting the exact spreadsheet
is the final consumer checkpoint for that unchanged target and scope.

1. Identify the environment, requesting user and execution principal.
   Verify the selected Invoice Approval workflow identity for upload and ESS.
   Provisioning a missing composite is a separate supported onboarding operation.
2. List required `FUN_MANAGE_FINANCIAL_APPLICATIONS_WORKFLOW_RULES_PRIV`
   (Manage Financial Applications Workflow Rules), including the selected
   task and configuration scope. Its inspected UI permission is
   `FUN_MANAGE_FINANCIAL_APPLICATIONS_WORKFLOW_RULES_PERMISSION`, action `view`.
   UI access alone does not authorize a BOSS write or an ESS submission.
3. List required `execute` authorization on
   `oracle.apps.ess.financials.commonModules.workflow.setup.JobDefinition.CreateWorkflowRules`,
   plus request/log visibility and the selected attachment route's permissions.
   Verify applicable data scope and current authoritative permission evidence
   through the shared access-review contract; this checklist does not grant access.
4. Use product metadata to interpret supported routing identities, groups,
   hierarchies and task settings. Resolve policy ambiguities before workbook
   review. Fixture names are never deployment defaults. This flow does not run
   downstream business transactions or runtime-application checks.
5. Require and review the complete user-supplied desired rule configuration,
   including all rules and dependencies to retain. Reject change-only inputs;
   omitted rules are not retrieved or merged before full-workflow replacement.
6. Select the shared skill's verified execution route. The catalog's N/N FSM
   flags remain N/N. Generic UCM upload does not create SRC upload registration;
   a UCM DocumentId cannot substitute for the required uploadId.
7. Record accepted request and terminal ESS outcome separately. If delayed,
   report submitted and continue monitoring the same request. Terminal ESS
   success completes this scope; no BPM artifact or transaction readback is required.

Actual authorization denials, missing interpretation mappings, missing complete-rule-set
review, an actually missing required execution route or a contract-violating response
block the dependent live step. Resolve them with the owning product/core skill;
never bypass them with a direct API or browser operation. Keep redacted run
evidence in the project workspace, without policy contents or recipient data.
