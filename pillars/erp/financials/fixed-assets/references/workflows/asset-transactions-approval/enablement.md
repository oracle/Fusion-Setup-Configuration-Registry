# Asset Transactions Approval enablement

Resolve the asset book, enabled transaction approval options, asset category, asset location and asset key. Use Manage Asset Books, Manage Asset Categories, Manage Asset Locations and Manage Asset Keys as prerequisite setup tasks. Confirm the selected transaction class can be submitted for approval in the target release.

1. Confirm the target feature and `ORA_MANAGE_WORKFLOW_RULES_IN_SPREADSHEET` entry are available for the intended scope.
2. Retrieve the current product template and verify its workflow identity, sheets and version against the intended environment.
3. Complete and validate prerequisite setup before activating rules. Record the task, setup scope, resolved identifier and validation result for each dependency.
4. Validate rule upload and product activation separately; retain the workbook version, upload identifier, ESS request and errors, where applicable.
5. Run the separate [end-to-end tests](test-cases/acceptance-cases.md) against controlled transactions.

Do not mark the workflow ready while enablement, target template compatibility or a required setup value remains unresolved.
