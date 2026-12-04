# Check Lockbox references

The 26.10 Receivables model identifies these lookup types in application category 222. Use them to interpret evidence and ask precise questions. The application-specific resolver, enabled values, label-to-code mapping and a supported public read path for this task remain unverified.

| Package field | Model lookup type |
|---|---|
| ZenginCharSet | AR_ZENGIN_CHAR_SET |
| RecordTypeLookupCode | TRANS_RECORD_TYPES |
| FieldTypeLookupCode | TRANS_FIELD_TYPES |
| DatePictureLookupCode | TRANS_DATE_FORMATS |
| TimePictureLookupCode | TRANS_TIME_FORMATS |
| JustificationLookupCode | TRANS_JUSTIFICATIONS |
| FillCharacterLookupCode | TRANS_FILL_CHARACTERS |

The package also contains StatusLookupCode and AmountFormatLookupCode. Their task-specific resolver contracts remain open. An observed code or generic standard-lookup endpoint cannot prove a current enabled value in this context. Unresolved, absent or ambiguous values require clarification for the affected design field.

Header flexfields correspond to Transmission Formats; record flexfields correspond to Transmission Records. Verify the user's requested context, segment-to-column binding and value set using environment-specific evidence before interpreting Attribute1 through Attribute15. The field CSV has no such slots.

Sources: [Format table](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/artransmissionformats-12376.html) · [Record table](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/artransrecordformats-12373.html) · [Field table](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/artransfieldformats-12370.html) · [Descriptive flexfields](https://docs.oracle.com/en/cloud/saas/financials/26d/fafcf/considerations-for-managing-descriptive-flexfields.html).

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LBOX_LOOKUP | step | 35 | evaluate_result | success->LBOX_DESIGN | LBOX_DEFAULT | stop | true |
