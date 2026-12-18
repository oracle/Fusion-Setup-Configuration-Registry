# Invoice policy authoring patterns

Use this reference while interpreting Invoice Approval policies, alongside the
[product semantics](policy-interpretation.md), actual selected template and
[observed serialization contract](template-contract.md).
It is guidance for the shared SRC skill, not a separate execution route.

## Preserve the meaning of each pattern

| Pattern | Details to establish from the policy and product metadata |
| --- | --- |
| Supplier portal and ordinary approval | Select request versus standard approval stage explicitly; a skip in one stage is not an automatic approval in another. Empty conditions are permitted. Do not infer an unmatched condition from a block name. |
| Header filters | Bind source, supplier type, business unit, ledger, invoice type, e-invoice indicator and amount to exact exposed fields. A term such as subcontractor may require a confirmed business value. |
| PO matched/unmatched or mixed invoices | Distinguish header classification from individual line matches. Specify any, all, none or subset, line type (Item, Freight, Miscellaneous, goods/services), and match-level requirements. |
| COA segments | Identify the chart-of-accounts structure, segment and stored value. Account, balancing segment and cost center constraints may need to hold on the same distribution. |
| Nested line/distribution rules | Keep the distribution linked to its intended line; independently matching one line and another distribution does not prove the policy. Do not invent JSON correlation fields. |
| Amounts, aggregates and conversions | Identify eligible children, sum/average/count/minimum/maximum, sign, currency/rate/date, boundaries, empty-set behavior and multiplicity. Counting joined children must not repeat parent amounts. |
| Functions | Preserve function name, arguments, result comparison and case. Use actual template exposure; do not silently normalize literal values to suit a function. |
| Dates | Specify the business date field, inclusive/exclusive boundary and timezone where relevant. Do not substitute creation/submission/accounting dates. |
| Holds | Distinguish current active holds from released hold history and release reasons. “No active mismatch holds” differs from “no history of a mismatch hold.” |
| Projects | Distinguish no project on an invoice, line or distribution. A project manager requires the intended project responsibility and effective identity. |
| Hierarchies and job levels | Preserve requester/submitter/creator start, relative or absolute job level, included approvers, stop/top identity and missing-chain behavior. |
| Lists and datasets | Keep exact dependency names and recipient types. Capture no-match/overlap decisions without changing source ranges; use `value` for lists and `approver` for dataset outputs. |
| Block configuration and voting | Preserve serial levels, parallel groups, block-enabled rules, outcomes and notification timing. Voting is block-scoped on import; conflicting rule-level voting needs resolution. |

## Conversion and review evidence

The LLM authors native SRC JSON, recording policy locations and binding decisions
in the separate evidence sidecar. For every material requirement, retain its
source, affected stage/block/rules and resolved object scope. Record unreadable
content, missing lookup/COA/DFF context and unsupported semantics explicitly.
For complex rules, derive positive, negative, boundary and cross-child cases.
Writing those cases is not executing policy simulation.

Keep three statuses separate: selected-template exposure, local authoring checks,
and native/runtime verification. The supplied 11.13.25.10.0 workbook exposes
advanced functions and aggregates; its Group By In Aggregate and Sensor flags
are false. Do not infer grouped or temporal aggregation support from framework
VBA. Check a different template's own metadata before reuse.

The synthetic [advanced policy](test-cases/fixtures/advanced-invoice-policy.txt)
and [native JSON](test-cases/fixtures/advanced-invoice-rules.json) exercise
unconditional rules, parallel blocks, hierarchy datasets, lists, functions and
aggregates. They are test data, never defaults for customer thresholds or users.
