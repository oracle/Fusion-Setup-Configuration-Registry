# Manual Subledger Entry Approval enablement

Confirm that manual subledger journal entry approval is enabled for the target application and ledger. Resolve source, category, accounting calendar, ledger currency and chart of accounts. Use ledger and chart-of-accounts setup tasks for dependencies; rule upload does not enable transaction approval.

1. Confirm the target feature and `ORA_MANAGE_WORKFLOW_RULES_IN_SPREADSHEET` entry are available for the intended scope.
2. Retrieve the current product template and verify its workflow identity, sheets and version against the intended environment.
3. Complete and validate prerequisite setup before activating rules. Record the task, setup scope, resolved identifier and validation result for each dependency.
4. Validate rule upload and product activation separately; retain the workbook version, upload identifier, ESS request and errors, where applicable.
5. Run the separate [end-to-end tests](test-cases/acceptance-cases.md) against controlled transactions.

Do not mark the workflow ready while enablement, target template compatibility or a required setup value remains unresolved.
