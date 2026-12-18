# Expense policy assignments

Use **Expense Policy Assignments** for Accommodations, Airfare, Car Rental,
Entertainment, Meals, Mileage, Miscellaneous, and Per Diem. Existing
workbooks with the **Meals Policy Assignments** sheet are also accepted.
Use the exact existing expense type, policy name and assignment start date
to change its end date. Enter `Clear` to remove a stored end date. For a new
assignment supply its start date and, optionally, its end date. Blank preserves the existing end date on edits
and leaves new assignments open-ended. Date ranges must be ordered,
within the expense type's effective period, and non-overlapping on that
type. An identical assignment is a no-op.

Normalize the rows into the v1.5 top-level `policy_assignments` array
using `business_unit`, `template_name`, `type_name`, `policy_name`,
`start_date`, and optional `end_date`. Include the owning template in
`templates`. An identity-only entry is sufficient for an assignment-only
request. The builder resolves the policy family from the expense type's
retained category and preserves unrelated rows and members.

## Validate both exports

1. Obtain the usual complete current-data export for Manage Expense Report
   Templates. Include the same BU's reference assignments in its scope.
   Verify `ORA_EXM_POL_EXP_TYPE_MAP.csv` and its child node. The selected
   policy must have an effective assignment in the same BU and category on
   the requested start date to qualify as a new assignment. An end-date edit
   uses the original assignment and retains its identity.
2. Under the same preparation workflow and after checking the catalog and
   privileges, use the shared task exporter for **Manage Policies by Expense
   Category** (`ORA_EXM_MANAGE_POLICIES_BY_EXPENSE_CATEGORY`). Obtain a fresh
   current-data export that includes the selected policy family. The builder
   checks that both exports completed for the same environment and release
   and started within 24 hours of each other. Require one exact policy name
   in the matching family member with `Status=ACTIVE`.
3. Bind the policy export SHA-256 as top-level `policy_export_sha256` in
   the normalized design and pass the archive via `--policy-export-zip`
   to the candidate builder. Keep both exports under the selected project's
   exports directory. Only the expense-template candidate goes to Data
   Loader. The policy definition archive stays as read-only evidence.

The candidate changes the assignment CSV only for an assignment-only
request. The business delta identifies the policy and assignment start date.
For an addition, the internal preview retains the reference row hash.
Use the existing CSV review, Task Hook, exact-artifact approval and
post-import export. Policy definition creation, activation, and physical
removal are outside this contract.

The 27.04 nonproduction qualification cleared the stored end date on one
Meals assignment. FSM request 297596 succeeded, and verification export
300105680499796 confirmed the blank date, the original assignment identity,
and unchanged business values across all other rows.

Archived task exports establish the child relationship schema and the
separate family policy status. Oracle documents dated assignments in its
[26D Airfare policy guidance](https://docs.oracle.com/en/cloud/saas/financials/26d/faiex/set-up-an-airfare-policy.html)
and [26D Meals policy guidance](https://docs.oracle.com/en/cloud/saas/financials/26d/faiex/set-up-a-meals-expense-policy.html).
The assignment key is documented in the
[26A table reference](https://docs.oracle.com/en/cloud/saas/financials/26a/oedmf/exmpolexptypemap-31184.html).
The newer exact table topic was unavailable when checked. Verify both
creation and end-date changes through the approved import and fresh export.
