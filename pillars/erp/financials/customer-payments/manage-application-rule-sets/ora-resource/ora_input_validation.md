# Business inputs and field validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Set identity | Name, optional Description | Ask for Name | Preserve spelling, punctuation and case | Each new set | |
| Ordinary allocation | Rule name and numeric sequence or declared order, with its detail rows | Ask for the allocation or explicit unfrozen draft intent | Collect ordinary rules by group and order. An explicitly empty ordinary list still yields the automatic overapplication rule and its detail. | Each set | |
| Detail | Type, tax treatment and rounding selection | Ask for each unresolved choice | Accept UI labels and the codes below. Scope each detail to one rule in one set. | Each supplied detail | |
| Flexfields | Level, context and requested segments | Resolve required target context and segment values | Read the selected target's deployed segment definitions and value sets through the routed reference workflow before populating any requested segment | Configured or requested DFFs | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Name | Required nonblank text up to 30 characters. Reject the reserved ORA_ prefix case-insensitively for customer-created sets. Reject duplicate candidate names and clarify whitespace or equivalent-name ambiguity. | Header | |
| Description | Optional text, up to 240 characters | Header | |
| Rule Name | Required nonblank text up to 30 characters, unique within its parent including the automatic row | Every rule | |
| Sequence | Ordinary rows require distinct finite numeric positions within their set. Retain the user's relative order. The automatic rule has no editable input position. | Ordinary rule | |
| Type | Line = LINE, Freight = FREIGHT, Charges or late charges = CHARGES. Tax is part of the line treatment. | Detail | |
| Tax treatment | Before = BEFORE, After = AFTER, Prorate = PRORATE, None = NONE. Reject blanks after dependent defaults. | Detail | |
| Flags | Map checked or Yes to Y and unchecked or No to N. Freeze and rounding are separate choices. Reject unknown values. | Header or detail | |
| Parent keys | Unique set name; unique set name plus rule name; unique set name plus rule name plus tax treatment plus line type. Reject orphan or ambiguous links and duplicate ordinary sequence values. | Batch and individual candidate | |
| Flexfields | Validate context and deployed segment types, lengths and allowed values at each level. Reviewed context capacity 30 and segment capacity 150 characters. | Populated or required segments | |

## Interpretation

Before pays tax first. After pays the line first. Prorate shares between line and tax. Line First – Tax After and Line and Tax Prorate can each use three successive ordinary rules for Line, Freight and Charges. Prorate All puts all three types in one ordinary rule and allocates proportionately. A custom design may group two types at one position and the third at another. Always show the resulting grouping and rounding choice to the user. [Oracle examples](https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/examples-of-using-application-rules.html) · [Tax treatment](https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/what-s-the-tax-treatment.html)

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ARS.INPUT | decision | 20 | validate_input | valid->ARS.DESIGN;invalid->ARS.ERROR | ARS.DEFAULT | stop | Validate normalized business inputs and candidate identities |
