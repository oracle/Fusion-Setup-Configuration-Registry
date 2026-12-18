# Contingency assignment rule input validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
| --- | --- | --- | --- | --- | --- |
| Setup identity | Application, context, query group and query name | Return missing identity | Ask for the missing business key | Every request |  |
| Requested behavior | Specific settings and intended operation | Return missing intent | Ask for the change to review and its intended outcome | Every request |  |

## Field Validation

| Check | What Happens | Applies When | Resolver |
| --- | --- | --- | --- |
| Task-specific inputs | Collect the qualifying criteria, target contingency, matching transaction line and near-miss. Determine whether the request is already covered by a revenue policy or deferred scheduling rule. | Design review |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARASSIGN.INPUT | decision | 10 | validate_input | valid->ARASSIGN.DEPENDENCIES;invalid->ARASSIGN.ERROR | none | stop | Review identity and requested changes |

<!-- fscr-supported-operations: create, update -->
For a new query, require an explicit integer SequenceNum. Review the existing sequences in the same application, context and query group when choosing its position. The same-task FSM import evidence POD-QUERY-SEQUENCE confirms that Fusion rejects a query create missing this field with JBO-27014 on QueryEO. Existing-query edits can omit the sequence.

<!-- fscr-create-fields: ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_QUERY::EnabledFlag, ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_QUERY::ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_QUERY_GROUP.QueryGroupName, ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_QUERY::ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_RULE.ApplicationId, ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_QUERY::ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_RULE.ContextName, ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_QUERY::QueryDesc, ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_QUERY::QueryName, ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_QUERY::QueryUserName, ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_QUERY::SelectStatement, ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_QUERY::SequenceNum -->
<!-- fscr-update-fields: ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_QUERY::EnabledFlag, ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_QUERY::QueryDesc, ORA_RECEIVABLES_REVENUE_CONTINGENCY_ASSIGNMENT_QUERY::QueryUserName -->
