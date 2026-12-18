# Receipt rule design enforcement

<!-- fscr-supported-operations: create, update -->

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| RECEIPT.DESIGN | step | 50 | design_enforcement | pass->RECEIPT.ERROR;fail->RECEIPT.ISSUES | RECEIPT.DEFAULT | stop | Receipt rule task validation |

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Resolve identity and references | Use exact rule and assignment keys; complete applicable reference contracts. |
| 2 | Check assignment dates | Check ordered bounds and overlap using authoritative assignment history. |
| 3 | Assess lifecycle and reconciliation | Use the source-backed create/update contract. Reconcile an end-date change by directly observing the persisted assignment. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Assignment dates supplied | Error |  | Start later than end; SRC-RECEIPT-ASSIGN-EO | Provide start <= end. Migration path does not apply UI start>=today rule. | No automatic date rewrite |
| Assignment created or changed | Error |  | Missing complete same-environment All Rule Assignments evidence, or overlapping intervals for the same business unit and rule type, including equal endpoints and open intervals; SRC-RECEIPT-ASSIGN-EOIMPL | Choose a non-overlapping interval. Block if the captured history does not cover all applicable receipt rules and pages for the affected BU. | No automatic date rewrite |
| Assignment end date changed | Error |  | Missing exact persisted end date in the fresh FSM export and bound All Rule Assignments observation. | Use the task reconciliation contract. If evidence cannot be captured and bound, report unverified. Export absence alone is inconclusive. | No |
| Create or update requested | Error |  | Task hook and shared helper qualify alternate-key create and update | Check operation and field disposition before candidate building | Preserve exact portable keys |
| Only a non-key field or reference contract is uncertain after operation is proven | Warning |  | Evidence_unresolved field requires an exact governed application-validation decision | Explain the field gap and anticipated error surface. Explicit acceptance remains subject to normal candidate approval, single submission and fresh reconciliation. Never bypass identity, key/audit, known-invalid or unsupported controls. | Only through current governed approval route |

## Lifecycle Evidence

| Operation | Disposition | Boundary | Source IDs |
|---|---|---|---|
| create | Source-backed | Match the exact package keys and verify the result in the destination. Blank handling remains unverified. | SRC-RECEIPT-AMIMPL; SRC-RECEIPT-ASSIGN-VO; SRC-RECEIPT-ASSIGN-EO |
| update | Source-backed | Match the exact package keys and verify the result in the destination. Blank handling remains unverified. | SRC-RECEIPT-AMIMPL; SRC-RECEIPT-ASSIGN-VO; SRC-RECEIPT-ASSIGN-EO |
| end-date | Source-backed | Set an explicit end date on the existing assignment. A bound UI observation verifies a missing ended assignment. | SRC-RECEIPT-AMIMPL; SRC-RECEIPT-ASSIGN-VO; SRC-RECEIPT-ASSIGN-EO |


For every assignment operation, include its exact parent rule row and preserve the rule's existing business values unless the change requests a policy update. The adapter orders a handoff so the ending assignment is processed before the incoming assignment. When both assignments use the same parent rule, the ending assignment precedes the incoming row within that rule. If simultaneous handoffs require conflicting parent order, validate them as separate imports. Compare the intended intervals against complete assignment history.

## Assignment evidence through the setup UI

In Setup and Maintenance, open Manage Expense Report Receipt and Notification Rules and select the exact rule. In Business Unit Assignments set the effective date range to All Rule Assignments, clear other filters and inspect every page. Capture the environment, time, rule name, business unit, start date and end date. For an overlap check, repeat for every receipt rule that can apply to the affected BU. If permissions, paging or enterprise-wide scope prevent complete coverage, record the preflight as unverified.

For end-date verification, freshly reload the same view after the import completes. Match the exact rule, BU and original start date, and require the requested end date to be displayed. Keep the task receipt type and enterprise context bound to the evidence. A missing row or a comparison against the current-only FSM CSV does not verify the change.

Evidence: SRC-RECEIPT-UI-ALL, SRC-RECEIPT-UI-ALL-AM, SRC-RECEIPT-UI-ASSIGN-HISTORY and SRC-RECEIPT-ASSIGN-VO.
