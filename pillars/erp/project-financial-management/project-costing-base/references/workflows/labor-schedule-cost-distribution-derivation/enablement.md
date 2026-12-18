# Labor Schedule Cost Distribution Derivation enablement

Resolve labor schedule, person assignment, payroll cost data and valid expenditure types. Confirm the target release supports the workflow and display-value-to-ID translation. Resolve expenditure type names to IDs in the target environment after migration; do not reuse source-environment IDs.

Expenditure type override rules are optional. Labor cost distribution processing does not require these rules. Configure them only when expenditure type overrides are needed; if no rule is defined or no rule matches, the line's existing expenditure type is retained.

Rule creation and upload are setup tasks. During labor cost distribution creation, the system evaluates the active rules against the distribution line and its associated Person Assignment attributes to determine whether to override the expenditure type.

1. Confirm the target feature and `ORA_PJF_MANAGE_USER_DEFINED_RULES` entry are available for the intended scope.
2. Retrieve the current product template and verify its workflow identity, sheets and version against the intended environment.
3. Complete and validate prerequisite setup before activating rules. Record the task, setup scope, resolved identifier and validation result for each dependency.
4. Validate rule upload and product activation separately; retain the workbook version, upload identifier, ESS request and errors, where applicable.
5. Run the separate [end-to-end tests](test-cases/acceptance-cases.md) against controlled transactions.

Do not mark the workflow ready while enablement, target template compatibility or a required setup value remains unresolved.
