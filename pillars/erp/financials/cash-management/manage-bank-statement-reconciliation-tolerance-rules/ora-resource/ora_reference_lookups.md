# Tolerance Rule Reference Evidence

<!-- fscr-supported-operations: create, update -->

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Exact target or duplicate resolution | Route a fresh current-data export through shared.setup-export.task-level-export for CE_MANAGE_BANK_STATEMENT_RECONCILIATION_TOLERANCE_RULES; compare exact ToleranceRuleName in CE_RECONCILIATION_TOLERANCE.csv |
| Create target count is zero | Continue only with the approved complete new-rule design |
| Create target count is nonzero | Return duplicate-create issue; do not convert to update |
| Update target count is one | Preserve the complete matched row and apply only requested fields |
| Update target count is zero or multiple | Return target-not-found or ambiguity; ask a bounded question; build nothing |
| Snapshot is stale or task, environment, release, metadata or hash binding differs | Stop and acquire matching evidence through the declared workflow |
| Flags | Y/N are fixed UI binding values, not an environment FND lookup |
| Assignment evidence for ActiveFlag change | The exact-task tolerance export alone does not prove absence of bank-account or rule-set references; use the task dependency gate |

This file evaluates evidence returned by the approved shared export workflow. It declares no direct REST call, guessed filter criteria, external lookup or local-authority override. The alternate key is source-defined by SRC-CE-EO, SRC-CE-BO-SEED and SRC-CE-SERVICE-AM-IMPL. Do not introduce a bank, account, BU or set identifier into the portable key.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CETOL.IDENTITY | decision | 20 | evaluate_result | valid->CETOL.DEPENDENCIES;blocked->RETURN_ISSUES | CETOL.INPUT | stop | Approved shared workflow returns fresh exact-task export evidence |
