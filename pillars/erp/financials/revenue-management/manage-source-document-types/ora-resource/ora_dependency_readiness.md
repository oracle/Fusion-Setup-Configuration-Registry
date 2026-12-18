# Manage Source Document Types Dependency readiness

Resolve the root before matching a translation or mapping. Translation identity comprises DocumentTypeId and Language. Mapping identity comprises DataObjectId, DestinationColumnName, DocumentTypeId, EffectiveEndDate, EffectiveStartDate, ObjectColumnName and ObjectName. Treat numeric identifiers as environment-local. Require evidence for each referenced object before accepting a candidate. An empty mapping export provides no write qualification.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SDT.READY | decision | 30 | resolve_dependency | ready->SDT.DESIGN;missing->RETURN_ISSUES | SDT.LOOKUP | stop | After reference evaluation |
