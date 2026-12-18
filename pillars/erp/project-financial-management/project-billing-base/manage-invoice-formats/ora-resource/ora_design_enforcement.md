# Manage Invoice Formats Design Enforcement

## Enforcement Order
| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Header/detail relationship | Retain at least one detail and bind it to resolved grouping option. |
| 2 | Position rules | Reject overlapping nonexcluded position ranges. |
| 3 | Internal invoice rule | For non-INVOICES with Internal Invoices Y, require Group Type CONTRACT LINE and CONTRACT LINE detail column. |
| 4 | Package gate | Use documented CSV members and owning workflows. |

## Design Rules
| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every request | Blocker | resolve_existing_invoice_format | Header Name does not resolve consistently | Use correct create/update operation | Yes |
| Multiple formats using one group | Allowed | resolve_invoice_group | None solely because a resolved group is reused by a different Header Name | Preserve distinct Header Names and validate each format's own details | Yes |
| Multiple formats using one column | Allowed | resolve_invoice_group_column | None solely because a resolved column is reused by a different Header Name | Preserve distinct Header Names and validate each format's own details | Yes |
| Every detail | Blocker | resolve_invoice_group_column | Column is outside selected group | Select eligible current row | Yes |
| Non-INVOICES with InternalInvoiceFlag Y | Blocker | resolve_invoice_group | Not CONTRACT LINE or no CONTRACT LINE detail | Choose compliant grouping and column | Yes |
| Nonexcluded non-INVOICES detail | Blocker | | Positions missing, outside 1 through 240, reversed, or overlap | Supply valid nonoverlapping positions | Yes |
| Before execution | Blocker | | Native CSV members differ from documented schema | Refresh native template | No |

## Design Lookup Requirements
| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_existing_invoice_format | Before choosing create or update | Exact existing header identity | ora_reference_lookups.md |
| resolve_invoice_group | Before header preparation | Exact Grouping Option and Group Type | ora_reference_lookups.md |
| resolve_invoice_group_column | Before detail preparation | Exact eligible Grouping Column and Column Code | ora_reference_lookups.md |
## Task Nodes
| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJBIF.DESIGN | step | 70 | design_enforcement | ready->PJBIF.EXECUTION_GATE;blocked->PJBIF.ISSUES | PJBIF.DEFAULTS | stop | Valid request |
