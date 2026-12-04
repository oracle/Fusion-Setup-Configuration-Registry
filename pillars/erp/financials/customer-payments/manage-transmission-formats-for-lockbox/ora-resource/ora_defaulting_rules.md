# Preserve source values and classify defaults

| Field family | Handling |
|---|---|
| Omitted fields in a change request | Preserve the exact baseline value in the design. A blank, null or missing input never implicitly clears the setting. |
| Format status, Zengin character set, record and field types | Ask for business intent where relevant. No FSM create-time default has been verified. |
| Amount, date and time format, justification, fill character, overflow indicator | Review applicability to the specific bank-file field. Do not copy a code from an unrelated record or infer one from the user's locale. |
| AttributeCategory and Attribute1 through Attribute15 | Use only the deployed context and mapping for this exact header or record flexfield. Preserve other contexts and segments. |
| CreatedBy, CreationDate, LastUpdatedBy, LastUpdateDate, LastUpdateLogin | Classify as service-managed audit columns. Do not accept them from the implementation user or derive user identities, timestamps or session values. |
| ModuleId | Technical seed-data ownership on the header. Preserve baseline ownership for assessment. A change requires separate evidence of import mutability. |

The expected input to a bank format does not establish which fields an FSM importer defaults or requires. Carry an unresolved field into the evidence review.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LBOX_DEFAULT | step | 30 | apply_default | success->LBOX_LOOKUP | LBOX_DEPENDENCY | stop | true |
