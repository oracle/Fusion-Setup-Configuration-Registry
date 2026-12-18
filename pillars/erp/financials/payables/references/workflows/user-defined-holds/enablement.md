# User-Defined Holds enablement

Resolve the eligible hold definition and its active dates. Confirm the policy for releasing manually placed holds before setting Release Manual Holds. Create test invoices with controlled validation state and line matching; keep the release-setting test separate from hold-placement tests.

1. Confirm the target feature and `ORA_MANAGE_PAYABLES_QUEUE_DEFINITIONS` entry are available for the intended scope.
2. Retrieve the current product template and verify its workflow identity, sheets and version against the intended environment.
3. Complete and validate prerequisite setup before activating rules. Record the task, setup scope, resolved identifier and validation result for each dependency.
4. Validate rule upload and product activation separately; retain the workbook version, upload identifier, ESS request and errors, where applicable.
5. Run the separate [end-to-end tests](test-cases/acceptance-cases.md) against controlled transactions.

Do not mark the workflow ready while enablement, target template compatibility or a required setup value remains unresolved.
