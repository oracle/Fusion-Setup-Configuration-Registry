# Automatic Approvals for Touchless Expenses enablement

Use Manage Expenses System Options for the relevant touchless-expense enablement. Confirm that the target environment exposes the Automatic Approvals for Touchless Expenses template and its evaluation flow. T6 is an enablement task, not proof of a universal SRC upload entry point. Resolve expense types, policy settings, currencies, receipt requirements and eligible item status.

1. Confirm the target feature and `EXM_MANAGE_EXPENSES_SYSTEM_OPTIONS` entry are available for the intended scope.
2. Retrieve the current product template and verify its workflow identity, sheets and version against the intended environment.
3. Complete and validate prerequisite setup before activating rules. Record the task, setup scope, resolved identifier and validation result for each dependency.
4. Validate rule upload and product activation separately; retain the workbook version, upload identifier, ESS request and errors, where applicable.
5. Run the separate [end-to-end tests](test-cases/acceptance-cases.md) against controlled transactions.

Do not mark the workflow ready while enablement, target template compatibility or a required setup value remains unresolved.
