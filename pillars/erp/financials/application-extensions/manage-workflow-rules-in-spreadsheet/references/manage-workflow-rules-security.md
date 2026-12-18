# Manage Workflow Rules Security

## Confirm access at deployment approval

At workflow selection, show the seeded role or the privileges needed in an
approved custom role, together with the BOSS policies below.

In the [exact ZIP approval](src-upload-contract.md#preview-and-execute), ask the
user to confirm that the selected operator has the listed role or configuration
privileges and required BOSS policies in the target environment. Stop before
dispatch if deployment approval or security confirmation is missing.

## Product-task configuration access

Read the selected registration's `securityTask` in the
[workflow directory](workflow-directory.json) to locate the owning
`security-requirements.json`. Display the role and privilege names and codes
from the resolved `securityRequirements`. Use either the seeded role or an
approved custom role with all listed configuration privileges. Use the
configuration privilege for the selected product family, Financials or Projects.

## BOSS policies

The selected operator needs these groups in `oraErpCoreWorkflows`, each with the **All Rows
and All Fields** (`AllRowsAllFields`) security view.

| Operation | Permission groups |
| --- | --- |
| Read | `read:ErpWorkflow`, `read:ErpWorkflowRuleUpload`, `read:Document`, `read:ErpWorkflowRuleUploadAttachment` |
| Create | `create:ErpWorkflowRuleUpload`, `create:Document`, `create:ErpWorkflowRuleUploadAttachment` |
| Update | `update:ErpWorkflowRuleUpload`, `update:Document` |

No Delete policy is required.

## Downstream troubleshooting

Preserve the original error and recorded IDs. Present the listed requirements
as possible checks for the operator and security administrator. Reconcile partial
progress before a separately approved retry.
