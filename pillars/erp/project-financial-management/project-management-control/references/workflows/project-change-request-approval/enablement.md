# Project Change Request Approval enablement

Confirm project change-request approval is available for the target project and change-management setup. Resolve project unit, business unit, project organization, classifications, manager and resource roles. Use the Projects Manage User-Defined Rules task for rule configuration; maintain the project prerequisites in their owning tasks.

1. Confirm the target feature and `ORA_PJF_MANAGE_USER_DEFINED_RULES` entry are available for the intended scope.
2. Retrieve the current product template and verify its workflow identity, sheets and version against the intended environment.
3. Complete and validate prerequisite setup before activating rules. Record the task, setup scope, resolved identifier and validation result for each dependency.
4. Validate rule upload and product activation separately; retain the workbook version, upload identifier, ESS request and errors, where applicable.
5. Run the separate [end-to-end tests](test-cases/acceptance-cases.md) against controlled transactions.

Do not mark the workflow ready while enablement, target template compatibility or a required setup value remains unresolved.
