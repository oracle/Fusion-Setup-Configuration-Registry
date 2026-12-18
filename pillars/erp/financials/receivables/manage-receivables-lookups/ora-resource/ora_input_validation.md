# Lookup-code intake

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
| --- | --- | --- | --- | --- | --- |
| Code creation | Lookup Type, Lookup Code, Reference Data Set and Meaning | Ask for missing values together | Resolve the parent and set on the selected target | Every row | |
| Optional code values | Enabled, Display Sequence, Start Date, End Date, Description and Tag | Apply omission defaults | Preserve confirmed explicit values | Every row | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
| --- | --- | --- | --- |
| Lookup Type and Lookup Code | Each is nonblank and fits 30 UTF-16 code units. Preserve the exact identifier spelling and confirm surrounding whitespace before preparation. | Every row | |
| Reference Data Set | Require a set name or exact SetCode. Normalize it to the authoritative code and ID. Resolve exact view separately when omitted. | Every row | resolve_receivables_reference_set |
| Meaning, Description and Tag | Meaning is nonblank and fits 80 UTF-16 units. Description and Tag are optional with limits of 240 and 150 respectively. Preserve approved text and reject NUL. | Every row | |
| Display Sequence and Enabled | Sequence is a whole number with at most 18 decimal digits. Enabled is a true or false choice. | When supplied | |
| Start and End Date | Accept valid calendar dates independently. When both are supplied, the end must be on or after the start. Normalize to YYYY-MM-DD. | When supplied | |
| Other setup fields | Reject type creation, type edits and code edits. A required configured flexfield or explicitly translated payload needs a separate proven task contract. | Every row | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARLOOK.INPUT | decision | 20 | validate_input | valid->ARLOOK.CONTEXT;invalid->ARLOOK.ERROR | ARLOOK.DEFAULT | stop | Validate each proposed create row before target discovery |
