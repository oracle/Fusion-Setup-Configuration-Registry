# Subledger Journal Entry Rule Sets: Dependencies

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Context | Resolve target application and event scope. |
| 2 | References | Resolve requested existing definitions and compatibility before preview. |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| JERS.DEP_1 | Target REST and Data Loader contracts | Yes | REST preparation | Verify | Selected environment | verify_jers_contract | Prevent wrong-scope writes | Resolve before preview. | Verified operation and loader keys |
| JERS.DEP_2 | Subledger application | Yes | Application-scoped operations | Verify | Selected environment | resolve_application | Prevent wrong-scope writes | Resolve before preview. | Exact application |
| JERS.DEP_3 | Event scope | Yes | Event-scoped operations | Verify | Selected environment | resolve_event_model | Prevent wrong-scope writes | Resolve before preview. | Exact event context |
| JERS.DEP_4 | Journal entry rule set | Yes | Create, update or readback | Verify | Selected environment | find_journal_rule_set | Prevent wrong-scope writes | Resolve before preview. | Current object or scoped absence |
| JERS.DEP_5 | Chart of accounts | Yes | COA supplied | Verify | Selected environment | resolve_coa | Prevent wrong-scope writes | Resolve before preview. | Exact COA |
| JERS.DEP_6 | Journal line rule | Yes | Line selected | Verify | Selected environment | resolve_journal_line_rule | Prevent wrong-scope writes | Resolve before preview. | Line identity |
| JERS.DEP_7 | Account rule | Yes | Account rule selected | Verify | Selected environment | resolve_account_rule | Prevent wrong-scope writes | Resolve before preview. | Rule identity |
| JERS.DEP_8 | Supporting reference | Yes | Reference selected | Verify | Selected environment | resolve_supporting_reference | Prevent wrong-scope writes | Resolve before preview. | Definition and source membership |
| JERS.DEP_9 | Header attribute source | Yes | Source changed | Verify | Selected environment | resolve_header_source | Prevent wrong-scope writes | Resolve before preview. | Source tuple |
| JERS.DEP_10 | Description rule | Yes | Rule selected | Verify | Selected environment | resolve_description_rule | Prevent wrong-scope writes | Resolve before preview. | Rule code and type |
| JERS.DEP_11 | Header accounting attribute | Yes | Header mapping or required-attribute check | Verify | Accounting attribute catalog and scoped assignments | resolve_header_attribute | Validate level, requirement and generated defaults | Resolve the attribute before selecting a source. | Attribute, target default and existing child identity |
| JERS.DEP_12 | Accounting method usage | Yes | Delete, deactivation assessment or usage-sensitive edit | Verify | Accounting Methods and assignment collection | find_accounting_method_usage | Prevent changes that invalidate assigned methods | Confirm complete usage and COA compatibility before preview. | Exact method assignments or verified absence |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| JERS.CHECK_DEPENDENCIES | step | 30 | resolve_dependency | passed->JERS.APPLY_DEFAULTS;blocked->JERS.HANDLE_ERROR | JERS.LOOKUP_REFERENCES | stop | Evaluate applicable dependencies |
