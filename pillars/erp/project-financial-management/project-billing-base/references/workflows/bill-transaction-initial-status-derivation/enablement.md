# Bill Transaction Initial Status Derivation enablement

Resolve project contract, project, billing event or cost transaction, billing controls and the relevant enterprise setup. Confirm the target release supports SRC initial-status derivation and display-value-to-ID migration. The rule controls initial status; it does not directly approve invoices or release previously held bill transactions.

1. Confirm the target feature and `ORA_PJF_MANAGE_USER_DEFINED_RULES` entry are available for the intended scope.
2. Retrieve the current product template and verify its workflow identity, sheets and version against the intended environment.
3. Complete and validate prerequisite setup before activating rules. Record the task, setup scope, resolved identifier and validation result for each dependency.
4. Validate rule upload and product activation separately; retain the workbook version, upload identifier, ESS request and errors, where applicable.
5. Run the separate [end-to-end tests](test-cases/acceptance-cases.md) against controlled transactions.

Do not mark the workflow ready while enablement, target template compatibility or a required setup value remains unresolved.
