# Manage Parse Rule Sets Defaulting Rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| ORA_CE_BANK_STMT_PARSE_RULE_SET.ActiveFlag | Y | Create and user omitted ActiveFlag | No |  |
| CE_BANK_STMT_PARSE_RULE.ActiveFlag | Y | Create and user omitted ActiveFlag | No |  |

Sources: SRC-ADE-C3520511E6 and SRC-ADE-226B7A1BCB (declared EO defaults). Materialize defaults explicitly in the design. Preserve ActiveFlag on update when not requested.

OverwriteFlag has no reviewed EO default: ask for Yes or No on create. SequenceNum has an EO/UI max-plus-one expression, but omission through FSM is unqualified: obtain explicit intended order. Description has no business default. Preserve expression whitespace and case; do not invent parse syntax or transaction codes. Audit columns are service-owned and cleared from candidates, never defaulted from the local clock.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PRS.DEFAULTS | decision | 30 | apply_default | ready->PRS.DESIGN;missing->RETURN_ISSUES;invalid->RETURN_ISSUES | PRS.DEPENDENCIES | stop | Create defaults or unchanged update values |
