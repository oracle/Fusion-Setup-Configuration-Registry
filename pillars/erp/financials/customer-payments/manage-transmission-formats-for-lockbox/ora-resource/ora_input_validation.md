# Validate Lockbox transmission-format input

Check the requested setup against the bank's file specification. Ask for the exact format and record identifier when a field name or field type occurs in more than one record. If the user says "import lockbox receipts", clarify whether they need to process transactions or configure their format. These operations take different files.

| Package member | Identify the requested layout | Fields to review |
|---|---|---|
| AR_TRANSMISSION_FORMAT.csv | FormatName | Description, StatusLookupCode, ZenginCharSet and relevant deployed flexfields |
| AR_TRANSMISSION_RECORD_FORMAT.csv | AR_TRANSMISSION_FORMAT.FormatName and RecordIdentifier | RecordTypeLookupCode, Description and relevant deployed flexfields |
| AR_TRANSMISSION_FIELD_FORMAT.csv | AR_TRANSMISSION_FORMAT.FormatName, AR_TRANSMISSION_RECORD_FORMAT.RecordIdentifier and FieldTypeLookupCode | FieldStartPosition, FieldEndPosition, Description and applicable formatting controls |

These are candidate business identifiers for reviewing layouts. Confirm that every referenced parent exists exactly once in the observed package. Stop on a blank, duplicate, ambiguous or orphaned identifier. The source import method resolves alternate keys at all three levels, but the actual key definitions remain open. A successful local match never authorizes a write.

Review positions against the submitted file layout. Clarify reversed ranges or contradictory definitions. Keep explicit blanks distinct from omitted changes. Reject unknown columns and operator-supplied CreatedBy, CreationDate, LastUpdatedBy, LastUpdateDate and LastUpdateLogin even if those columns appear in the export. Database lengths and not-null declarations describe storage, not the user's mandatory FSM inputs.

Sources: [Record types](https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/lockbox-transmission-format-record-types.html) · [Field types](https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/lockbox-transmission-format-field-types.html).

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Exact alternate-key components at all three levels | TBD — the FSM alternate-key declarations and merge behavior remain unverified. Stop before candidate construction until the exact keys and operation contracts are qualified. | Any requested write, including create, update, lifecycle, delete or mixed input | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LBOX_INPUT | step | 10 | validate_input | success->LBOX_DEPENDENCY | none | stop | true |
