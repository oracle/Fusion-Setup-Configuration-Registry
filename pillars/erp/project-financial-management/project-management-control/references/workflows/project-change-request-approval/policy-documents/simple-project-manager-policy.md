# Simple project-manager routing

Status: FSCR test input aligned with the supplied Simple Routing sample. Execution has not been validated.

Workflow: Project Change Request Approval.

For change requests evaluated by this workflow:

- If Submitter differs from the primary project manager, obtain approval from the primary project manager.
- If Submitter matches the primary project manager, automatically approve the change request.

This policy preserves the sample's Submitter comparison. It does not introduce project filters, additional approvers or fallback behavior absent from the sample.

Sample workbook: [Simple Routing](../sample-templates/ProjectChangeRequestApprovalRulesTemplate_Simple_Routing.xlsm).
