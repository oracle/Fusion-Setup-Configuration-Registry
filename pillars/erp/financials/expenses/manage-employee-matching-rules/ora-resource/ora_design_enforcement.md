# Employee matching design gates

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Workbook preparation and validation | Error | read_employee_matching_codes | Incomplete lookup evidence, duplicate identity, missing existing code, or new code already present | Refresh target evidence and correct the input | Yes |
| System-level lookup | Error | read_employee_matching_type | New code or requested change to Enabled, either active date, or Tag | Submit only reviewable edits to an existing code | Input only |
| Candidate preparation | Error | | Missing schema-complete preservation baseline, unresolved code identity, or a requested change outside Meaning, Description, and Display Sequence | Retain validation results and stop before candidate creation | No |
| Live execution | Error | | Data Loader approval, target privileges, or exact package validation missing | Use the active Run Book and Data Loader workflow after qualification | No |

A lookup code configures the setup entry consumed by the corporate-card program. A custom matching algorithm requires separately qualified product support. See [Options for Creating Corporate Cards](https://docs.oracle.com/en/cloud/saas/financials/26d/faiex/options-for-creating-corporate-cards.html).

<!-- fscr-supported-operations: update -->
<!-- fscr-update-fields: FUN_APP_GENERIC_LOOKUP::Description, FUN_APP_GENERIC_LOOKUP::DisplaySequence, FUN_APP_GENERIC_LOOKUP::Meaning -->

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| read_employee_matching_codes | Before validating a returned workbook | Complete existing code inventory | ora_reference_lookups.md |
| read_employee_matching_type | Before generating or validating a workbook | Exact lookup configuration level | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| EMP_MATCH_DESIGN | step | 5 | design_enforcement | success->EMP_MATCH_REVIEW | EMP_MATCH_DEFAULTS | stop | Always |
