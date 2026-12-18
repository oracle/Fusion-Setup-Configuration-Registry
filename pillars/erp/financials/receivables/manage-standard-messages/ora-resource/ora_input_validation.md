# Standard message business inputs

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
| --- | --- | --- | --- | --- | --- |
| Create a standard message | Name, Type, From Date and Message. Optional To Date. | Ask for missing fields together. | Collect answers for each proposed Name. | Every message | |
| Additional language versions | Target import language and each additional language with its Message | Ask for the missing language or text. | Validate against the selected target. | Additional versions requested | resolve_standard_message_languages |

## Field Validation

| Check | What Happens | Applies When | Resolver |
| --- | --- | --- | --- |
| Name | Nonblank text up to 30 UTF-16 code units, matching the form field. Preserve case and internal spaces. Ask the user to confirm a proposed name without surrounding spaces before packaging. | Every message | |
| Type | A nonblank display label or exact code. Normalize to the current target TextUseType. | Every message | resolve_standard_message_type |
| From Date | Required valid calendar date. Normalize to YYYY-MM-DD. | Every message | |
| To Date | If present, a valid calendar date on or after From Date. Normalize to YYYY-MM-DD. | When supplied | |
| Message | Nonblank text up to 2,000 UTF-16 code units, matching the form field. Keep punctuation, Unicode and embedded line breaks. | Every base or additional message | |
| Translations | Explicit additional language and message pairs. Reject an empty code, a repeated language or a translation for the import language. | When supplied | resolve_standard_message_languages |

Save reported missing Name, From Date, and Message. With those fields
supplied, the server rejected a blank Type. A To Date before From Date
raised AR-856302. The live task accepted a same-day range and a blank To Date.
StandardTextEO also validates the Name alternate key. The UI input and entity have room for
2,000 characters. The live task stored and reopened 256 and 2,000 ASCII
characters in separate tests. The product guide specifies 255 characters for
a printed message. [Oracle 26D Receivables implementation guide](https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/implementing-receivables-credit-to-cash.pdf#page=66)

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SM.INPUT | decision | 20 | validate_input | valid->SM.BOSS;invalid->SM.ERROR | SM.DEFAULT | stop | Validate the shape and local field values of the normalized design, then resolve target codes after the duplicate decision |
