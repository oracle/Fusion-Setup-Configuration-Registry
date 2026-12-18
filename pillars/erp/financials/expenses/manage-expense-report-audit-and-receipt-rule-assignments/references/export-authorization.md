# Receipt service export authorization

An FSM export request can be accepted while its business-object service later
denies execution. Inspect the completed process log through the governed export
workflow before diagnosing a malformed archive or changing customer input.

The verified receipt-service resource belongs to **Manage Expense Report Receipt and Notification
Rule**, code `EXM_MANAGE_RECEIPTS_AND_NOTIFICATIONS_RULE_PRIV`. In the reviewed
target Security Console, it is inherited by **Expense Audit Rules Management**
(`ORA_EXM_EXPENSE_AUDIT_RULES_MANAGEMENT_DUTY`), which is inherited by **Expense
Manager** (`ORA_EXM_EXPENSE_MANAGER_JOB`). Oracle's [26D security reference](https://docs.oracle.com/en/cloud/saas/financials/26d/oafrm/Expense_Manager_job_roles.html)
also documents this role/privilege hierarchy. This hierarchy is distinct from
the assignment UI privilege, **Manage Expense Audit and Receipt Rule Assignment**.

The deployed privilege's Resources details list the receipt service with method
wildcard ExpenseReceiptManagementRuleService#*. This membership was verified in
Security Console under the duty's Functional Security Policies, Privileges tab,
then the receipt privilege's Resources action. The denied export log identifies
the required permission class as oracle.wsm.security.WSFunctionPermission,
action invoke, and method exportDataAsync. The resource-details dialog displays
the resource name and description; it does not independently expose the granted
Java permission class and action. Keep that observation separate from the log's
exact denied tuple. Do not substitute source adjacency for deployed evidence.

For a submitter, inspect both direct roles and the privilege's effective
inheritance: expand toward Users, show Users, load indirect relationships and
filter the exact login. An empty filtered result records absence in that loaded
Console view; it is not a runtime token or policy-cache test. Retain the target,
filters and result. The task workspace owns account-specific evidence.

Do not save while inspecting a role policy. Exit the inspection with Cancel.
No access change or successful export is established by viewing this metadata.
This privilege includes receipt-rule maintenance and a wildcard service
resource; it is an environment access prerequisite, not an export-only grant.

If the log denies `ExpenseReceiptManagementRuleService#exportDataAsync` with
`oracle.wsm.security.WSFunctionPermission`, classify it as authorization failure.
Report the exact denied operation, submitter, environment, process/request IDs,
object outcomes and log location. Ask the Fusion security administrator to check
the privilege's service permission and the submitter's effective role
inheritance. Do not infer that a BU data-access grant or another OAuth sign-in
will repair this function permission. Preserve any separately observed data
security requirements for later qualification.

Report unavailable permissions to the customer's security administrator. Role
and privilege provisioning and security synchronization are separate environment
administration, outside this expense-assignment skill. Resume exports through
their declared workflow only after access is resolved and the export approval
gate passes. Keep remediation evidence in the project workspace.
