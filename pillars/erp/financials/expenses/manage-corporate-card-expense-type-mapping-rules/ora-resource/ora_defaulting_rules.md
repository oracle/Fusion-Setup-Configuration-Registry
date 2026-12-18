# Mapping Rule Defaults

## Default Rules

| Business Value | Field | Default | Applies When | Can User Override? | Resolver |
|---|---|---|---|---|---|
| Destination type domain | ToLookupType | EXM_CARD_EXPENSE_TYPE, serialized explicitly | New rule only | No; preserve existing legacy baseline domain on Edit |  |
| Application ownership | FromApplicationShortName and ToApplicationShortName | EXM, derived from the verified Expenses-owned lookup scope; importer resolves IDs | New rule only | No IDs collected |  |
| Unmatched transaction default | DefaultLookupCode | MISCELLANEOUS, only after current target eligibility check; record the applied default | New rule with blank default | Yes, select an eligible type | resolve_mapping_card_type |
| Existing optional values | Description, DefaultLookupCode and ToLookupCode | Blank means unchanged; Clear means an explicit empty value | Existing identity | Yes |  |
| New mapping without target | ToLookupCode | Empty, preserving the application's unmapped behavior | New child with no target | Yes, select an eligible type |  |
| History | Audit columns | Server managed; preserve unrelated rows | Every package | No |  |
| New rule descriptions | Description and SourceLang | Send a null root Description, one literal Description per selected language, and SourceLang equal to the row's Language | Grouped Create with verified installed languages and exact translation state | Supply text and language in the workbook |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CMR.DEFAULTS | step | 40 | apply_default | applied->CMR.DESIGN;issues->CMR.ISSUES | CMR.DEPENDENCIES | stop | Apply source-backed defaults only after target resolution |
