# Defaults for a new memo line

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Type | Line (LINE) | Omitted for a new header | No | |
| From Date | Selected Fusion application's current date | Omitted or user requests today. Keep provisional until the target date or explicit business date is established | No | |
| To Date | Open end represented by an empty cell | Omitted | No | |
| Set, Name, Description | Ask for the missing value | Each header | No | |
| Tax Classification, Tax Product Category, Unit List Price, Unit of Measure, Invoicing Rule, Rule | Blank | Omitted. Preserve an explicitly supplied zero price | No | |
| Exclude from Revenue Management Processing, Context Value, Regional Information | Unselected | Omitted. An explicit No is a separate user choice | No | |
| Reference accounts, additional translations | Empty collection | No rows requested. Let Fusion manage generated language rows | No | |

The create form selected Line and populated From Date. Its set, name and
description fields were empty. Six saved UI scenarios accepted equal dates
with all optional values blank. Existing far-future dates, commonly used
units, languages, tax rates and accounts in a populated export describe that
environment. They supply no omission defaults.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SML.DEFAULTS | step | 10 | apply_default | applied->SML.INPUT;invalid->SML.ERROR | none | stop | Record omission-only defaults before validating supplied business values |
