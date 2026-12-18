# Mapping Rule Input Validation

Read [workbook intake](../references/workbook-intake.md) and the source-bounded
[contract notes](../references/source-notes.md). These rules validate inputs;
Run Book and Data Loader own submission and approval.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Rule identity | Name and Source Lookup Type | Report the sheet and row | Enter exact rule name and source type code | Every populated input row | resolve_mapping_source_type |
| Mapping identity | Rule identity and Source Lookup Code | Block affected row | Select code from that source type | Every Code Mappings row | resolve_mapping_source_code |
| Destination type | Default Card Expense Type or Card Expense Type | Preserve existing values; apply documented new-rule default only | Select a current code or explicitly clear an existing optional field | Supplied destination fields | resolve_mapping_card_type |
| Description language | Description and Description Language together | Report the sheet and row | Select an existing language for that exact rule; leave both blank to preserve translations | Every Description request | resolve_mapping_baseline |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Workbook contract | Require the six generated sheets, row-4 headers and literal text inputs; reject unknown/reordered/duplicate headers, formulas, external relationships, macros and embedded objects | Every intake |  |
| Length and identity | Name, source type and codes max 30 characters; description max 240. Preserve leading zeros; reject numeric identifiers and surrounding whitespace. Rule names are case-insensitively unique | Populated rows |  |
| Resulting relationship | Resolve parent from workbook or fresh baseline; reject duplicate mappings, orphan rows, inconsistent parent coordinates, rename and source-type changes | Every mapping |  |
| Lookups in preflight | Validate each supplied source type, source code, target card type and applied default using fresh complete same-environment evidence bound to the baseline; workbook reference cells are never authority | Before candidate generation | resolve_mapping_source_code |
| Description request | Require an existing language and retain the named-language request even when its text equals the root view Description. Route forward only when the exact candidate preserves every other language | Description supplied | resolve_mapping_baseline |
| Explicit-language static compilation | Derive the complete final TL graph simultaneously from the same baseline. Reject Clear/null/multiline, mixed business edits, unknown languages or changed preimages; user cannot edit SourceLang or supply dependency rows | descriptionState proposal | resolve_mapping_baseline |
| Blank and Clear | Existing blank means unchanged. New blank target mapping remains unmapped. Clear is an explicit existing optional-value request; ordinary execution currently rejects it pending null/candidate qualification | Create or Edit |  |
| Unsupported columns | No application IDs, audit history, program assignments, template assignments, direct translation rows, SourceLang, delete or end-date fields are collected by this workbook | Every request |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CMR.INPUT | step | 10 | validate_input | valid->CMR.LOOKUPS;invalid->CMR.ISSUES | none | stop | Parse workbook and validate exact task scope |
