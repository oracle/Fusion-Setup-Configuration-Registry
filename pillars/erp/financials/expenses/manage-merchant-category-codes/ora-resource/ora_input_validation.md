# Merchant code input validation

## Required Information Groups

| Business Requirement | Accepted Information | If Missing | How to Resolve |
|---|---|---|---|
| Initial intake | Current Merchant Category Codes workbook; row 4 headers, row 5 records | Provide the generated environment workbook | Refresh references and generate the form before requesting user entries |
| Identity | Exact task lookup, literal code, destination SetCode | Block the row | Preserve leading zeros and select a current destination set |
| New code | Meaning, at most 80 characters | Return a cell-level issue | Correct workbook or chat, then revalidate |

## Validation Rules

| Business Value | Validation Rule | Applies When | If Invalid | Resolver |
|---|---|---|---|---|
| Lookup Type | Exactly EXM_MERCHANT_CATEGORY_CODE | Every row | Reject other lookup types, including ORA_EXM_MCC_CODES | |
| Text | Code at most 30; meaning 80; description 240; tag 150; literal input only | Populated cells | Correct source cell; do not truncate | |
| Dates and sequence | Real YYYY-MM-DD dates; integer display sequence; resulting start is not after end | Before candidate build | Correct workbook or retained-state conflict | |
| Destination references | Exact type/view/set/code identity, complete current population, unique resulting meanings | Before preview | Correct or refresh references | resolve_merchant_references |
| Blank updates | Blank preserves the existing field; Clear has no verified null contract | Existing code | Reject Clear; obtain corrected input | |
| Workbook entity scope | Merchant Category Codes only; legacy Reference Lists may be read for compatibility | Code-only input | Reject Lookup Types, nonempty normalized parent rows and malformed type-row inputs; never silently discard requested changes | resolve_merchant_references |

Sources: SRC-EO, SRC-EO-JAVA, SRC-UI, SRC-IMPORT and references/evidence.md.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MCC_INPUT | step | 1 | validate_input | success->MCC_DEP | none | stop | Always; validate captured normalized rows without reopening intake at Task Hook |
