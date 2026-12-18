# Raw-cost threshold routing

Status: FSCR test input aligned with the threshold rules in the supplied Custom Role Multilevel sample. Execution has not been validated.

Workflow: Project Change Request Approval.

For change requests evaluated by this workflow:

- If Raw Cost Change in Project Currency is less than `<Sample Threshold>`, obtain approval from the project resource whose Project Role matches `<Sample Role Below Threshold>`.
- If Raw Cost Change in Project Currency is greater than or equal to `<Sample Threshold>`, obtain approval from the project resource whose Project Role matches `<Sample Role At or Above Threshold>`.

The workbook uses 5,000 as the example value for `<Sample Threshold>`. This is an illustrative amount, not a required business threshold. Choose the threshold required by the intended policy and update both workbook conditions and the policy together, preserving the below-threshold and at-or-above-threshold branches.

Route approval using the matching project resource's User Name. The amount is in project currency; this policy does not impose a USD restriction or use burdened cost.

The workbook uses `Steerco` for the below-threshold role and `Chief Budget Manager` for the at-or-above-threshold role. Both are illustrative values, not required or assumed seeded roles. Substitute valid target-environment roles when adapting the policy and workbook together.

The two conditions select alternative routes. They do not require approval from both roles in sequence. No missing-approver, duplicate-role or null-amount fallback is added.

Sample workbook: [Custom Role Multilevel](../sample-templates/ProjectChangeRequestApprovalRulesTemplate_Custom_Role_Multilevel.xlsm).
