# Journal Approval enablement

Confirm the primary or secondary ledger approval options and relevant journal sources require approval. Resolve ledger, source, category, accounting calendar, currency and hierarchy/group membership before loading rules. Use the existing Specify Ledger Options and ledger setup tasks for prerequisites.

1. Confirm the target feature and `ORA_MANAGE_WORKFLOW_RULES_IN_SPREADSHEET` entry are available for the intended scope.
2. Retrieve the current product template and verify its workflow identity, sheets and version against the intended environment.
3. Complete and validate prerequisite setup before activating rules. Record the task, setup scope, resolved identifier and validation result for each dependency.
4. Validate rule upload and product activation separately; retain the workbook version, upload identifier, ESS request and errors, where applicable.
5. Run the separate [end-to-end tests](test-cases/acceptance-cases.md) against controlled transactions.

Do not mark the workflow ready while enablement, target template compatibility or a required setup value remains unresolved.
