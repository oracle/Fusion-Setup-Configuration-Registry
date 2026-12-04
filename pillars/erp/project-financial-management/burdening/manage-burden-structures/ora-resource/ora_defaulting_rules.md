# Burden Structure Create Defaults

These are explicit FSCR create normalization values. Put each resulting value in the native CSV and disclose it in preview; they do not claim that native omission will apply a product default. Supplied valid values take precedence. Never apply these rules to an existing structure.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| OverrideSchFlag | Y | New structure and value omitted | No | |
| DefaultOvrSchFlag | N | New structure and value omitted | No | |
| Precedence | 1 | New code under verified Additive structure and value omitted | No | |
| CostBaseType | Exact verified native type of the matched cost base; this is reference-derived, not a default | Every new base assignment, including eligible OTHER/custom types | Never substitute INDIRECT COST; a conflicting supplied business type blocks | resolve_burden_base_type |
| EndDateActive | Blank/open-ended | New structure and end omitted | No | |
| Parent columns | Exact new IndStructureName and resolved CostBase | Constructing native child rows | No; conflicting supplied parents block | |

Calculation type and start date are mandatory supplied inputs. Do not infer precedence ordering, current database date, a new global default override structure, translations or DFF values. The importer resolves internal IDs; they are never customer input or CSV columns.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFBS.DEFAULTS | step | 50 | apply_default | applied->PJFBS.DESIGN;issues->PJFBS.ERROR | PJFBS.DEPENDENCIES | stop | Apply only omitted create defaults and disclose every resulting value |
