# Corporate Card Expense Type Defaults

Source scope: EXM_CARD_EXPENSE_TYPE only. See ../references/source-notes.md and ../references/field-contracts.json. These rules evaluate task inputs and reference evidence; Run Book owns orchestration; Data Loader owns the code FSM lifecycle, and Apps Common Lookups owns the separately approved label update.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| LookupType | EXM_CARD_EXPENSE_TYPE derived from task seed | Always | No |  |
| EnabledFlag | Y from LookupGenericEO | New code with blank Enabled | No |  |
| Existing business fields | Retain exact target value for blank cells | Existing record | No | resolve_card_code_population |
| ViewApplicationId and ModuleId | Verified existing parent context; never UI default 2 | Package context | No | resolve_card_lookup_type |
| SetCode | No default | Every code | No | resolve_card_reference_set |
| Dates, sequence, tag, description | No invented default; new blank is absent | New record | No |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CARD.DEFAULTS | step | 40 | apply_default | applied->CARD.DESIGN;issues->CARD.ISSUES | CARD.DEPENDENCIES | stop | After operation and parent identity resolution |

<!-- E2E-DISCOVERY:CC-REFRESH-FLAG-REQUIRED-CREATE -->
## Required create initialization

For each newly created FUN_APP_GENERIC_LOOKUP or requested, independently qualified FUN_APP_GENERIC_LOOKUP_TRANSLATION row, serialize ChangeSinceLastRefresh=N explicitly (SRC-CODE-ENTITY and SRC-CODE-TRANSLATION-EO). Blank import cells can replace the entity default with null. This is generator-owned initialization, not an implementor input; retain existing values on update. Do not synthesize translation rows or infer translation propagation qualification.
