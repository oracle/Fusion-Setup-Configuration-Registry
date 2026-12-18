# Check template relationships

The header alternate key is Name. A detail belongs to its parent template and is identified by ItemType and the item or memo line it resolves to. Match translations by the exported parent name and Language. Preserve SourceLang. Require one unambiguous detail identity and retain its sibling details on any header update. The observed CSV package exposes no Query Builder condition member. Route a request to change Included Conditions for assisted review and stop before preparing an incomplete design. Join the header Name to the qualified parent Name column in the translation CSV. Use Language to identify the affected row and retain each sibling’s own localized Name and SourceLang.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| IPOB.READY | decision | 30 | resolve_dependency | ready->IPOB.DESIGN;missing->RETURN_ISSUES | IPOB.LOOKUP | stop | After reference evaluation |
