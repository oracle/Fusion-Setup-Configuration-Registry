# Pricing dimension assignments - Reference lookups

## Lookup Operations

| Resolver | Runs When | Source Values | Request Contract | Match Rule | Values to Fill | If No Match or Many Matches |
| --- | --- | --- | --- | --- | --- | --- |
| resolve_structure | Structure referenced | ApplicationId, KeyFlexfieldCode, StructureInstanceCode | Use a completed target-environment data export of ORA_VRM_MANAGE_REVENUE_PRICING_DIMENSION_STRUCTURES. Verify the task, environment and release in ASM_SETUP_CSV_METADATA.xml. Read ORA_FND_APP_KEY_FLEXFIELD_STRUCTURE_INSTANCE.csv | Require exactly one row matching FND_APP_KEY_FLEXFIELD.ApplicationId, FND_APP_KEY_FLEXFIELD.KeyFlexfieldCode and StructureInstanceCode respectively by exact text. Missing evidence or columns, zero matches, and duplicate matches block the load | Preserve portable tuple | Stop for clarification |
| resolve_document | Detail row selected | DocTypeName | Resolve source document type in the current environment | Exactly one applicable type | Preserve document type name | Stop before preview |
| resolve_source_column | Source mapping selected | AttrNameN and ObjectLevelN | Resolve the name at its object level for the same slot N, from 1 to 30 | Exactly one source column | Preserve the pair | Ask for an unambiguous mapping |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PDA.LOOKUP | decision | 20 | reference_lookup | resolved->PDA.READINESS;not_required->PDA.READINESS;missing->RETURN_ISSUES | PDA.INPUT | stop | A request has passed input validation |
