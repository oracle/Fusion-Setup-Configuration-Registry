# Manage Contract Identification Rules — reference lookups

Use the current task export to find the rule by Name and verify Priority. Resolve the business document type and source column using the task import service mapping. A source column for one document type cannot establish availability for a different type. Use the existing source document type setup and ask for the intended type if the match is ambiguous.

An enabled-rule list from the task export can omit predefined rules. Compare it with the complete, independently captured setup inventory using the skill's enabled-inventory command. An absent row cannot by itself establish an available name, priority or source column. Retain the target's portable code for a classification and the source-specific object level for a grouping column.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CIR.LOOKUP | decision | 20 | reference_lookup | resolved->CIR.READY;missing->RETURN_ISSUES | CIR.INPUT | stop | After input validation |
