# Subledger Journal Entry Rule Sets: Defaults

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| JournalRuleSetCode | Propose uppercase name with spaces replaced by underscores. Check allowed characters, 30-character limit from the source, current target length and collisions. | Omitted short code on create | No | find_journal_rule_set |
| InheritDescriptionFlag and InheritAccountRuleFlag | Use false for an omitted flag on a new explicit assignment when the target contract supports it. Preserve existing values on PATCH. Never infer inheritance from omitted description or account values. | New line or account assignment | No | verify_jers_contract |
| Header source and event defaults | Preserve the current source on omission. For new rule sets accept only the target's generated event-class default verified by readback. | New root or unrelated PATCH | No | resolve_header_attribute |
| Ownership, status, context and COA | Take owner/type, context and lifecycle defaults from verified target behavior. Omitted COA stays omitted unless the selected accounting-method context proves an exact value. Keep accounting COA and transaction COA separate. | Create | No | verify_jers_contract |
| Child source origin and event scope | Use verified returned context and source tuple. Preserve explicit compatible values and target-backed defaults. | Header source or event-scoped assignment | No | resolve_header_source |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| JERS.APPLY_DEFAULTS | step | 40 | apply_default | passed->JERS.ENFORCE_DESIGN;blocked->JERS.HANDLE_ERROR | JERS.CHECK_DEPENDENCIES | stop | Only applicable create defaults |
