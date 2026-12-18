# Contingency assignment rule design enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
| --- | --- | --- |
| 1 | Check scope | Match the AR context, enclosing query group and exact QueryName. Include the matching context row and query-group row from the current export with the target query. Copy every non-audit value on both parents and leave their audit fields blank. Exclude sibling queries and other branches. |
| 2 | Review expected business behavior | Compare assignments for a qualifying line and a near-miss. Resolve precedence and overlapping conditions before endorsing an accounting outcome. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
| --- | --- | --- | --- | --- | --- |
| Every proposed change | Error |  | Proposed design changes unrelated records or settings | Narrow the proposed change to the requested scope | Only with explicit revised intent |
| Preparing an import | Error |  | Task-specific import contract and execution evidence are unverified | Record the missing qualification and return the design for review | No automatic import |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARASSIGN.DESIGN | decision | 50 | design_enforcement | reviewed->ARASSIGN.PLAN;blocked->ARASSIGN.ERROR | ARASSIGN.DEFAULTS | stop | Check scope and return the proposed design for review |

The AR service exports the AR application’s AR_REVENUE_DEFERRAL_REASONS context including seed data. It delegates imports to Query Builder. The delegated importer resolves alternate keys for eight views and resolves a default result by matching ResultName against the context results. Check the parent context, query group and result before proposing a new criterion. Preserve the existing SelectStatement verbatim unless a supported criteria authoring flow produced the reviewed change.

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_QUERY::EnabledFlag, ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_QUERY::ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_QUERY_GROUP.QueryGroupName, ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_QUERY::ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_RULE.ApplicationId, ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_QUERY::ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_RULE.ContextName, ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_QUERY::QueryDesc, ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_QUERY::QueryName, ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_QUERY::QueryUserName, ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_QUERY::SelectStatement, ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_QUERY::SequenceNum -->
<!-- fscr-update-fields: ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_QUERY::EnabledFlag, ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_QUERY::QueryDesc, ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_QUERY::QueryUserName -->
