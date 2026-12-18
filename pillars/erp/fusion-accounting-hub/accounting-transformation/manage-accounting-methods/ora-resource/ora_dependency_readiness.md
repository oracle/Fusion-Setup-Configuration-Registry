# Accounting Methods: Dependencies

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Parent and contract | Verify target operation, method key and owner. |
| 2 | Assignment context | Resolve application and event scope for each affected assignment. |
| 3 | Existing state | Resolve exact JERS, COA and complete affected timelines. Verify ledger usage when required. |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| AM.DEP_1 | Target REST and Data Loader contracts | Yes | REST preparation | Verify | Selected environment | verify_accounting_method_contract | Prevent wrong-scope writes | Resolve before preview. | Verified operation and loader keys |
| AM.DEP_2 | Subledger application | Yes | Application-scoped operations | Verify | Selected environment | resolve_application | Prevent wrong-scope writes | Resolve before preview. | Exact application |
| AM.DEP_3 | Event scope | Yes | Event-scoped operations | Verify | Selected environment | resolve_event_model | Prevent wrong-scope writes | Resolve before preview. | Exact event context |
| AM.DEP_4 | Accounting method | Yes | Create, update or readback | Verify | Selected environment | find_accounting_method | Prevent wrong-scope writes | Resolve before preview. | Current object or scoped absence |
| AM.DEP_5 | Chart of accounts | Yes | COA supplied | Verify | Selected environment | resolve_coa | Prevent wrong-scope writes | Resolve before preview. | Exact COA |
| AM.DEP_6 | Journal entry rule set | Yes | Each assignment | Verify | Selected environment | resolve_jers | Prevent wrong-scope writes | Resolve before preview. | Exact compatible JERS |
| AM.DEP_7 | Ledger usage | Yes | Disable, delete, or setting or clearing COA | Verify | Verified same-target ledger options evidence | verify_method_ledger_usage | Protect affected ledger and JERS associations | Establish complete usage evidence before preview. | Exact ledger associations and COAs or confirmed absence |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| AM.CHECK_DEPENDENCIES | step | 30 | resolve_dependency | passed->AM.APPLY_DEFAULTS;blocked->AM.HANDLE_ERROR | AM.LOOKUP_REFERENCES | stop | Evaluate applicable dependencies |
