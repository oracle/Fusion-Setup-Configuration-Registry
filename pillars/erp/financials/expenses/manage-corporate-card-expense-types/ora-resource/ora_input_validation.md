# Corporate Card Expense Type Input Validation

Source scope: EXM_CARD_EXPENSE_TYPE only. See ../references/source-notes.md and ../references/field-contracts.json. These rules evaluate task inputs and reference evidence; Run Book owns orchestration; Data Loader owns the code FSM lifecycle, and Apps Common Lookups owns the separately approved label update.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Code identity | Lookup Code and Reference Data Set Code | Request missing literal code/set; do not default | Correct source workbook row | Every code row |  |
| New code text | Meaning | Block new row | Provide meaning after complete target resolution | New code |  |
| Translation identity | Parent code/set where applicable, Language; Meaning and SourceLang for new translation | Block affected row | Correct translation row and qualify propagation | Translation rows | resolve_card_language |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Workbook shape | Use the two current sheets and row-4 headers; accept complete four-sheet legacy layouts only with blank translation tables. Ignore empty rows; reject populated legacy translation tables, formulas, macros, external links, duplicate sheets/headers and unknown populated columns. Preserve provenance. | Workbook intake |  |
| Literal values | Code max 30, Meaning max 80, Description max 240, Tag max 150 characters. Keep codes as text; preserve leading zeros/spaces. | Relevant fields |  |
| Scalar types | Enabled Yes/No maps to Y/N; signed integer sequence at most 18 digits; calendar dates accept ISO YYYY-MM-DD text or whole-day date-styled Excel serials in the workbook's 1900/1904 system. Reject booleans, fractional days, timestamps and lossy numeric conversions. | Supplied fields |  |
| Resulting dates | Start must be on or before end when both resulting values exist, including preserved target values. | Create/update |  |
| Duplicate identities | Reject duplicate complete code/set identities and parent/language identities; do not silently merge contradictory rows. | Within intake |  |
| Operation fields | Apply independently evidenced create/update contracts in field-contracts.json. Keys identify records; audit/derived permissions are system managed. SourceLang update remains unresolved. | Every change |  |
| Fixed parent labels | Validate supplied Meaning/Description through prepare_lookup_type_patch.py with fresh Describe, actual view-bound item identity and complete captured evidence. Select the existing Apps Common Lookups update workflow and shared client; obtain exact-payload approval before one PATCH. No Task Hook REST command or parent CSV applies. Fresh readback must satisfy the original label request before code FSM preparation continues. | Meaning/Description of the fixed lookup type | resolve_card_lookup_type |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CARD.INPUT | step | 10 | validate_input | valid->CARD.LOOKUPS;invalid->CARD.ISSUES | none | stop | Every request |
