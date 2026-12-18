# Reconciliation rule-set design enforcement

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: CE_RECONCILIATION_RULE_SET::Description, CE_RECONCILIATION_RULE_SET::NextRuleOrder, CE_RECONCILIATION_RULE_SET::RulesetName, ORA_CE_RECONCILIATION_RULE_SET_ITEM::CE_RECONCILIATION_RULE_SET.RulesetName, ORA_CE_RECONCILIATION_RULE_SET_ITEM::MatchingRuleName, ORA_CE_RECONCILIATION_RULE_SET_ITEM::ToleranceRuleName -->
<!-- fscr-update-fields: CE_RECONCILIATION_RULE_SET::Description -->

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Identity and entity ownership | Target only rule-set headers and items. A changed key is not proof of an in-place rename or reparent |
| 2 | Reference/default readiness | Honor unresolved field and resolver blockers; do not invent values or endpoints |
| 3 | Preservation and intended order | Require exact baseline/candidate differences, affected siblings, counter effects and fresh-export verification through the enclosing workflow |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? | Source IDs |
|---|---|---|---|---|---|---|
| Create or update | Error |  | Unrequested non-audit field, sibling, identity or row drift in candidate or fresh persisted state | Require exact source-supported design, native package validation and fresh-export reconciliation of requested values plus all baseline non-audit values and rows. Controlled create and Description update/reverse-update preservation evidence does not prove arbitrary operations or deletion by omission | No silent repair | SRC-RULESET-AMIMPL; SRC-ITEM-JAVA; SRC-LIVE-DESCRIPTION-PRESERVATION-CPTEEHGQY-24525-24548 |
| Change child matching/tolerance membership | Error |  | Identity-changing update, nullable tolerance clearing or reparenting not qualified | Keep the original identity; require a separately evidenced operation before changing it | No delete/recreate substitution | SRC-ITEM-EO; SRC-SEED-REFERENCES; SRC-RULESET-AMIMPL |
| Change MatchingRuleOrder | Error |  | FSM setter/normalization and sibling/counter effects unresolved | Show full intended order and qualify actual persisted changes; do not claim out-of-range always rejects | No silent resequencing | SRC-ITEM-JAVA; SRC-UI-ITEM-VO |
| Request end-date or delete | Error |  | No end-date CSV field; physical deletion through this FSM contract is unresolved | Do not expose retirement/delete or describe an EO remove method as an approved cleanup mechanism | No | SRC-SEED-BO; SRC-ITEM-JAVA; SRC-RULESET-AM |

Create and update are source-supported task operations; uncertainty is retained per field, not converted into a create-only task. For explicitly unresolved business update fields, the enclosing Run Book may present an exact-operation/field application-validation choice after explaining the uncertainty. It cannot override keys, audit protection, identity ambiguity, proven-invalid values, unsupported operations, package safety or missing approval. Do not treat such acceptance as source qualification or retry authority.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CRS.DESIGN | step | 50 | design_enforcement | success->CRS.RESULT;failure->CRS.ISSUES | CRS.DEFAULTS | stop | create or update |
