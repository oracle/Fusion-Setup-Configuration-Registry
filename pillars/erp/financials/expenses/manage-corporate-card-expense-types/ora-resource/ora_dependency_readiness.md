# Corporate Card Expense Type Dependencies

Source scope: EXM_CARD_EXPENSE_TYPE only. See ../references/source-notes.md and ../references/field-contracts.json. These rules evaluate task inputs and reference evidence; Run Book owns orchestration; Data Loader owns the code FSM lifecycle, and Apps Common Lookups owns the separately approved label update.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Fixed type | Resolve actual parent context |
| 2 | Selected sets and existing records | Resolve complete contextual identities |
| 3 | Languages | Resolve requested translations |
| 4 | Governed execution | Bind project, target, privileges and active Run Book/Data Loader before any external execution |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| CARD.TYPE | Existing EXM_CARD_EXPENSE_TYPE | Yes | Always | Lookup | Fusion | resolve_card_lookup_type | Task scope is fixed | Resolve exact existing type | Target view/module/configuration context |
| CARD.SET | Reference data set | Yes | Each code | Lookup | Fusion | resolve_card_reference_set | Portable import resolver maps SetCode to SetId | Provide business set code | SetCode and SetId |
| CARD.CODE | Complete code population | Yes | Create/update | Verify | Fusion | resolve_card_code_population | Empty exports exclude seed rows | Acquire set-aware identity evidence | Existing state and operation classification |
| CARD.LANG | Languages | Conditional | Translations | Verify | Fusion | resolve_card_language | Translation identity and original-language context | Provide codes and qualify propagation | Language availability |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CARD.DEPENDENCIES | step | 30 | resolve_dependency | ready->CARD.DEFAULTS;blocked->CARD.ISSUES | CARD.LOOKUPS | stop | After lookup results; unresolved field gates affect that field only |
