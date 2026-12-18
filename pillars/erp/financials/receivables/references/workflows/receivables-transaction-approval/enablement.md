# Receivables Transaction Approval Rules enablement

Confirm transaction review and control is enabled for the target business unit, transaction sources and types. Resolve those through Manage Receivables System Options, Manage Transaction Sources and Manage Transaction Types as applicable. The FSM entry belongs to Customer Billing while these transaction metadata belong to Receivables.

1. Confirm the target feature and `ORA_MANAGE_USER_DEFINED_RULES_FOR_RECEIVABLES` entry are available for the intended scope.
2. Retrieve the current product template and verify its workflow identity, sheets and version against the intended environment.
3. Complete and validate prerequisite setup before activating rules. Record the task, setup scope, resolved identifier and validation result for each dependency.
4. Validate rule upload and product activation separately; retain the workbook version, upload identifier, ESS request and errors, where applicable.
5. Run the separate [end-to-end tests](test-cases/acceptance-cases.md) against controlled transactions.

Do not mark the workflow ready while enablement, target template compatibility or a required setup value remains unresolved.

These are product enablement reference checks. The common SRC delivery ends at
terminal ESS processing; transaction acceptance is a separate activity and is not
a completion gate for that delivery. Use the common skill’s declared execution
route and approval gates. This imported reference does not authorize live calls.
