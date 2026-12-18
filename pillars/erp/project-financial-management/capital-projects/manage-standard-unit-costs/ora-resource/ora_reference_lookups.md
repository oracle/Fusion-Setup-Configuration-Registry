# Manage Standard Unit Costs reference evidence

## Required Reference Evidence

| Reference | Evidence to supply | Acceptance |
| --- | --- | --- |
| Asset book and ledger | Book code, class, ineffective date and ledger currency | Use exact target book and ledger match. An unverified book is a lookup blocker. |
| Category | Exact target-rendered category value and target structure, plus enabled state and date eligibility where available | Require one exact target identity. Do not choose an arbitrary matching category. |
| Existing amount | Complete scoped read for the target book/category pair | A verified zero-row result allows a create proposal. One result allows amount change or no change. Multiple results hold. |

When suggesting references, start with current corporate books and current enabled categories. For an explicit selection or wider search, use the requested scope and report observed eligibility facts. Treat product-enforced eligibility separately from the default search filters.

These are evidence requirements for the local dependency step. Select authorized reads only through the active implementation workflow and the owning skill. For task-level export, verify the exact task and target, terminal export state and relevant rows. Treat a failed lookup, complete zero-match result, ambiguous result and verified ineligibility as distinct outcomes.
