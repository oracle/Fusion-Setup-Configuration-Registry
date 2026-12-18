# Approval by project role

Status: FSCR test input aligned with the supplied By Project Role sample. Execution has not been validated.

Workflow: Project Change Request Approval.

For change requests evaluated by this workflow:

- When Project Role matches `<Sample Project Role>`, route approval to the User Name of the matching project resource.
- When Project Role does not match `<Sample Project Role>`, automatically approve the change request.

The workbook uses `Project Administrator` as the example value for `<Sample Project Role>`. It is an illustrative project role, not a required or assumed seeded role. Replace it with a valid target-environment project role when adapting the example, and update the matching policy and workbook conditions together.

The second condition means a nonmatching Project Role value; it is not a definition of what happens when the project has no resource rows. Missing or multiple matching resources have no explicit fallback in the sample and are not assigned a new outcome by this policy.

Sample workbook: [By Project Role](../sample-templates/ProjectChangeRequestApprovalRulesTemplate_By_Project_Role.xlsm).
