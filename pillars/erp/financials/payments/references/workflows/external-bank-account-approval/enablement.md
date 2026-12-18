# External Bank Account Approval enablement

Confirm employee bank-account approval enablement and the target employee account-change flow. Resolve account-owner users and supported role recipients. Do not apply these rules to supplier-bank-account or payment approval. Use synthetic account details for test transactions.

1. Confirm the target feature and `ORA_IBY_MANAGE_USER_DEFINED_RULES_FOR_EMP_BANK_ACCT_APPROVALS` entry are available for the intended scope.
2. Retrieve the current product template and verify its workflow identity, sheets and version against the intended environment.
3. Complete and validate prerequisite setup before activating rules. Record the task, setup scope, resolved identifier and validation result for each dependency.
4. Validate rule upload and product activation separately; retain the workbook version, upload identifier, ESS request and errors, where applicable.
5. Run the separate [end-to-end tests](test-cases/acceptance-cases.md) against controlled transactions.

Do not mark the workflow ready while enablement, target template compatibility or a required setup value remains unresolved.

These are product enablement reference checks. The common SRC delivery ends at
terminal ESS processing; transaction acceptance is a separate activity and is not
a completion gate for that delivery. Use the common skill’s declared execution
route and approval gates. This imported reference does not authorize live calls.
