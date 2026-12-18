# Expense type Projects settings

Use these Expense Types fields in the current workbook. All three can be
left blank on an edit to retain the baseline values.

| Workbook field | Normalized key | FSM expense-type column |
|---|---|---|
| Enable Projects? | `project_use` | `EnableProjectsFlag` |
| Default Project Expenditure Type | `expenditure_type_name` | `ExpenditureTypeName` |
| Require Project Receipts? | `receipt_rules.project_receipt_required` | `RcptRequiredProjFlag` |

Select Yes to enable Projects. The effective default expenditure type must be
present when Projects is enabled. Supply the default if the row has none.
When enabling Projects, an omitted project receipt flag defaults to No.
Edits to the default or receipt flag require Projects enabled in the
resulting row. Select No to disable Projects on an existing enabled type
with project receipts set to No, an effective default expenditure type, and
no project-unit exceptions. The candidate changes only the Projects flag
and preserves the default and receipt flag. Leave both fields blank in
the workbook when disabling Projects. An existing disabled type stays
disabled when explicitly set to No. For a new type, leave the field blank
to use the disabled default. Replacement and end-dating of exceptions
require separate qualification. Row deletion is outside scope.

Before packaging, verify the fresh export's ExpenseType node and all three
columns in the CSV and its XML metadata. For each explicit Projects request,
resolve the effective default, including a retained default, through the
matched destination's `GET /fscmRestApi/resources/11.13.18.05/expenditureTypesLOV`
using core REST. Use an exact name filter when needed and retrieve every
page of the result. Capture `ExpenditureTypeId`, `ExpenditureTypeName`,
`ExpenditureTypeStartDate` and `ExpenditureTypeEndDate`. Store the complete
batch as `expenditure_types` in the
[destination evidence format](destination-reference-contract.md).
Require one exact name match, a positive ID, and dates effective on the
later of today in UTC and the expense type start date. The REST response can
serialize the positive ID as an integer or a decimal string. The builder writes
the returned name. Use the normal CSV review and Data Loader approval flow.

Collect all required expenditure-type names before building. Include the
default on every expense type with a Projects control change. For disablement
of a currently enabled type, read its retained default from the baseline even
when the workbook leaves it blank. Also include the expenditure type on each
requested exception addition. Keep the union of exact lookup results in the
same baseline-bound `expenditure_types` batch. When collecting a missing name,
preserve the other verified rows and deduplicate repeated exact results.

If candidate validation reports a missing `expenditureTypesLOV` value, fetch
the reported name and retry the local build. Report a missing same-BU mapping
only when the builder's export-reference check fails.

## Add project-unit exceptions

Use the **Project Unit Exceptions** sheet and normalize populated rows into
the v1.5 top-level `project_mappings` array. The keys are `business_unit`,
`template_name`, `type_name`, `project_unit`, and `expenditure_type_name`.
An identity-only template entry is sufficient for an exception-only request.
The target expense type must already exist with Projects enabled and a
default. Add exceptions after verifying any separate enablement import.

The fresh export resolves at most one existing exception for the project
unit on that expense type. An identical effective mapping is a no-op. A different
expenditure type for that unit is a replacement and is blocked. For an
addition, require the same project-unit and expenditure-type pair in an
existing exception in the same BU. Scope the baseline export so it contains
the relevant BU's reference rows. All matching reference rows must agree on
the exact names, classification code and three technical dates. Validate
the reference dates and the effective expenditure type using the destination
lookup above. The builder copies the reference's exact technical fields to
the new relationship, records the reference row hash, and retains all
unrelated rows. If no qualifying reference exists, stop before candidate
construction. Technical values and row hashes are internal evidence.

The 27.04 exports 300105680499796 and 300105792764936 showed
`SysEffectiveDate` rolling with the export start date on all 219 unchanged
project exception rows. The verifier records this rollover for a protected
project exception member only when each row carries its export's date and all
other non-audit values and row counts match. A changed member still requires
exact comparison.

Oracle's 25D table reference identifies the expense type, project unit and
expenditure type as the relationship key. It lists no relationship end-date
column. The later table topic was unavailable when checked. The 27.04 task
CSV carries context dates, and the current workbook protects the existing
relationship from replacement or end-date requests.
[Oracle relationship table reference](https://docs.oracle.com/en/cloud/saas/financials/25d/oedmf/exmprojectexptypemaps-10733.html)

Archived 26.10 and 27.04 task exports show the type-level schema. The
populated 27.04 export shows Projects-enabled rows with a default expenditure
type and separate project-unit exceptions. The schema and name lookup
establish the candidate shape and reference identity. Confirm eligibility
and persistence through the approved import and fresh verification export.

Oracle describes the default and project receipt rules in the
[26D Expense Types topic](https://docs.oracle.com/en/cloud/saas/financials/26d/faiex/expense-types.html).
The lookup fields are in the
[26D Project Expenditure Types LOV reference](https://docs.oracle.com/en/cloud/saas/project-management/26d/fapap/op-expendituretypeslov-get.html).
The 27A equivalents were unavailable when checked.
