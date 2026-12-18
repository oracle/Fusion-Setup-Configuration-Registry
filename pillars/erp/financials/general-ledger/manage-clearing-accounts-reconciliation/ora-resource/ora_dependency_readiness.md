# Dependency readiness for clearing accounts reconciliation

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Target and current definition | Establish the authorized target, intended scope and required current-state coverage |
| 2 | Ledger and clearing accounts | Resolve the chart and any specifically named ledger. Check the prerequisites relevant to the operation |
| 3 | Package | Qualify the exact task and requested write operation before proposing an FSM handoff |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| CAR_CHART | Chart of accounts | Yes | Create or explicitly resolve chart scope | Lookup | Documented chart list | resolve_reconciliation_chart | The chart identifies the segment structure and ledger association | Select the exact chart | Chart identity and instance |
| CAR_LEDGER | Ledger identity | Conditional | Ledger-level create or explicit ledger eligibility check | Lookup | Documented ledger list | find_reconciliation_ledger | Scope cannot cross charts or identify a ledger set | Supply the exact eligible ledger | Ledger identity, category and chart |
| CAR_LEDGER_ENABLE | Ledger reconciliation option | Conditional | Ledger-level create or a claim that a specific ledger participates | Verify | Specify Ledger Options for the selected ledger | verify_ledger_reconciliation | Only reconciliation-enabled primary or secondary ledgers participate | Identify a disabled ledger separately from the definition. For chart scope report only established participating coverage | Enable reconciliation setting and ledger scope |
| CAR_ACCOUNTS | Natural account reconciliation and inheritance | Conditional | Create or an explicit eligibility review | Verify | Selected chart and value set, plus process and effective combination evidence when attributes changed | verify_reconcilable_accounts | Existing combinations can retain the old inherited value | Set Reconcile to Yes in Manage Chart of Accounts Value Set Values where required. Review Inherit Segment Value Attributes for affected existing combinations | Natural accounts, qualifiers, affected coverage and inheritance status |
| CAR_BASELINE | Current type and name coverage | Yes | Inspect or prepare a change | Verify | Current task-page evidence or fresh populated export | find_reconciliation_type | Prevents an unintended duplicate, rename or overwrite | Report coverage limits. Require full uniqueness scope for create or rename | Current record, comparable fields, candidate name matches and evidence scope |
| CAR_PACKAGE | Native task specification | Conditional | A business-state difference requires an FSM candidate | Verify | Exact task specification from the shared exporter and native package | inspect_reconciliation_package | A readable UI field alone does not establish FSM write or clear semantics | Collect the native task specification and reconcile it with the requested change | Member/field mapping, operation support and archive identity |

A read-only inventory can report the records it was authorized to inspect. A description edit or inactivation can target an existing type even after a ledger or natural account ceased to be eligible. Recheck eligibility when it affects the requested action and list unrelated prerequisite findings separately. Enabling ledgers, changing natural accounts and running inheritance are separate activities.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CAR.CHECK_DEPENDENCIES | decision | 30 | resolve_dependency | pass->CAR.PRESERVE_VALUES;blocked->CAR.HANDLE_ERROR | CAR.RESOLVE_REFERENCES | stop | Check operation-specific readiness and return unresolved dependencies by name |
