# Memo line business input

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Memo line | Memo Line Set, Name, Description, Type, From Date after defaults | Collect missing values together | Accept set display name or code and business-language labels | Each new line | |
| Pricing, tax and scheduling | Unit List Price, Unit of Measure, Tax Classification, Tax Product Category, Invoicing Rule, Rule | Omit unused choices | Ask for names or codes, preserving any explicit amount | When requested | |
| Reference accounts | Business Unit, applicable Ledger, Revenue account segments | Resolve ledger from BU if unambiguous. Ask for missing business choices | Collect one intended revenue assignment per business unit | When accounts requested | |
| Translations | Target language, translated Name and Description, source language | Resolve from installed language and source-language evidence | Ask which text is intended for each language | When explicit translations requested | |
| Extensibility | Context Value or Regional Information, applicable segments, Exclude from Revenue Management Processing | Preserve explicit values pending target mapping | Request segment labels/values shown in that context | When requested | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Text | Require nonblank name up to 50 characters and description up to 80. Preserve spelling, punctuation and Unicode. Reject truncated values | Parent and supplied translations | |
| Type | Chargeback = CB, Charges = CHARGES, Debit memo reversal = REV, Freight = FREIGHT, Line = LINE, Tax = TAX | Each header | |
| Dates | Resolve dates unambiguously. To Date may equal or follow From Date. Reject impossible dates and reversed intervals | Each header | |
| Price | Accept finite decimal in the target format. Distinguish omission from zero. Resolve ambiguous currency symbols and separators before packaging | When supplied | |
| Invoicing | Accept Invoice in Advance or Invoice in Arrears. Rule is a separate revenue scheduling rule | When supplied | |
| Batch identity | Reject repeated set/name in one candidate even when types or dates differ. Escalate ambiguous case or whitespace near-matches. Cross-set names require independent set checks | Batch CREATE | |
| Child identity | Tie every row to one intended parent. Reject duplicate translation language or duplicate reference BU for that parent and incomplete child rows | Any children | |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Business input is complete | Proceed | Resolve references at their owning stages. A missing duplicate receipt at intake is expected | |
| An explicit UI choice has no validated target field | Block candidate | Report the choice and affected line. Preserve it for the user | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SML.INPUT | decision | 20 | validate_input | valid->SML.CHECK_BOSS;invalid->SML.ERROR | SML.DEFAULTS | stop | Check the requested business input. Reserve target lookups and package verification for later stages |
