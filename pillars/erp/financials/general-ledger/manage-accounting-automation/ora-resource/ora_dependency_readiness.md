# Manage Accounting Automation Dependency Readiness

This resource checks supplied workflow and lookup outcomes. It neither acquires
an export nor creates missing ledgers, users, roles or journal sources.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MAA.CHECK_DEPENDENCIES | step | 30 | resolve_dependency | satisfied->MAA.APPLY_DEFAULTS;issues->MAA.REPORT_ISSUES | MAA.RESOLVE_REFERENCES | stop | All applicable resolver results are available |

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Workflow identity | Selected project/environment, active Run Book and exact CSV-supported task established by router/core |
| 2 | Current local baseline | Completed populated task export establishes singleton, headers, metadata and existing detail keys |
| 3 | Reference resolution | Apply only the applicable local and live resolvers owned by reference lookups |
| 4 | Addition context | All business references resolved and duplicate report empty before applying defaults |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| workflow_context | Project and task identity | Yes | Always | Satisfied only with active Run Book, pinned environment and CSV support Y; otherwise Blocked | Runbook-supplied project state and effective task catalog | | Export/import routing requires the selected task and approved project | Resume the owning core workflow for missing context | workflow_ready |
| exported_context | Current singleton and schema | Yes | Always | Verify | Current task-export resolver result | resolve_exported_setup_context | Retained singleton is required for additions to be processed | Supply the current populated export through FSCR | baseline context from resolver |
| error_category | Canonical notification category | Conditional | Notification category is not explicit All | Lookup | User-approved versioned seed LoV | resolve_error_category_seed | CSV needs the supported category meaning | Choose a listed category meaning or code | canonical category from resolver |
| notification_literal | Explicit broad notification scope | Conditional | User requests All or Any or No Ledger | Verify | Explicit user choice and researched local literal table | resolve_notification_literal | These meanings have distinct semantics | Confirm the intended broad scope; never apply it as a default | canonical literal from resolver |
| journal_source | Existing journal source | Conditional | Real notification source or source exclusion | Lookup | Standard Fusion journal source LOV result | resolve_journal_source | Notification and exclusion references use source names | Provide an exact existing source | canonical source from resolver |
| ledger_identity | Existing ledger or set | Conditional | Named User notification scope or ledger exclusion | Lookup | Standard Fusion ledger LOV result | resolve_ledger | Canonical identity and type govern CSV mapping and exclusions | Provide exact ledger or ledger-set name | ledger identity and type from resolver |
| active_recipient | Active user account | Conditional | User notification | Verify | Standard HCM user-account LOV result | resolve_active_user | Notification recipients must be eligible accounts | Provide an eligible account username | canonical recipient from resolver |
| recipient_person | Account/person link | Conditional | User notification | Verify | HCM account result | resolve_user_person | Researched selection requires a linked person | Resolve access or unsupported account class if no link can be verified | person context from resolver |
| recipient_name | Effective person name | Conditional | User notification | Verify | Current effective HCM name result | resolve_current_person_name | Researched recipient selector checks current name eligibility | Resolve missing access/effective name evidence | recipient eligibility from resolver |
| notification_role | Eligible role | Conditional | Role notification | Lookup | Standard HCM role LOV result | resolve_notification_role | Role names can have active/inactive duplicates | Provide one uniquely eligible role | canonical role from resolver |
| new_business_keys | Nonexisting detail keys | Yes | Always | Verify | Current exported detail rows and canonical requested additions | check_addition_keys | Importer upserts existing keys; this skill only adds | Remove conflicting additions or request separately designed update work | duplicate report and intended new keys |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Applicable prerequisite verified by current evidence | No create; reuse this run's resolved value |
| Lookup | Applicable value needs its declared resolver | Read-only resolver only |
| Verify | Applicable dependency evidence needs evaluation | Declared read-only or local resolver only |
| Blocked | Missing, ambiguous, inaccessible or unsupported dependency | No create and no import; return exact blocker |
| Not Applicable | Resolver condition does not apply to this row/mode | No call; do not synthesize a value |
