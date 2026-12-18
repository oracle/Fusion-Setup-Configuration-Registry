# Custom-role threshold example

Status: FSCR test input describing the supplied Custom Role Multilevel sample. Execution has not been validated.

Workflow: Project Change Request Approval.

Use the following illustrative role assignments for change requests evaluated by this workflow:

- `<Sample Role Below Threshold>`: `Steerco` in the sample workbook.
- `<Sample Role At or Above Threshold>`: `Chief Budget Manager` in the sample workbook.

Use `<Sample Threshold>` for the routing threshold. The workbook uses 5,000 only as an illustrative value; it is not a required business threshold.

If Raw Cost Change in Project Currency is less than `<Sample Threshold>` and Project Role matches the below-threshold role, route approval to the matching project resource's User Name.

If Raw Cost Change in Project Currency is greater than or equal to `<Sample Threshold>` and Project Role matches the at-or-above-threshold role, route approval to the matching project resource's User Name.

When adapting this example, choose the intended threshold and update it consistently in both policy and workbook conditions.

The sample role names are examples only. Replace them with valid target-environment project roles when adapting this example, updating the policy and workbook together. Do not assume these roles exist in a target environment.

Despite the workbook filename, its populated rules specify alternative routes, not two serial approval stages. This policy does not add a sequence, a currency restriction, a project filter or fallback behavior absent from those rules.

Sample workbook: [Custom Role Multilevel](../sample-templates/ProjectChangeRequestApprovalRulesTemplate_Custom_Role_Multilevel.xlsm).
