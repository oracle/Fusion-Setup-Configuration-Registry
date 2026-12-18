# Manage Contract Identification Rules — dependency readiness

Resolve each requested source document type and its grouping attribute in the selected environment. Detail identity combines the parent rule, matching group and document type. Confirm the attribute and object level for that document type. Pause on ambiguous or missing mappings. A previously exported numeric identifier is environment-specific.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CIR.READY | decision | 30 | resolve_dependency | ready->CIR.DESIGN;missing->RETURN_ISSUES | CIR.LOOKUP | stop | After reference evaluation |
