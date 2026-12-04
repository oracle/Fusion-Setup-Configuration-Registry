# SIC Defaulting Rules

Evidence: ../references/source-notes.md and ../references/field-contracts.json. Scope: code maintenance within the existing EXM_SIC_CODE type. Reference reads use core.fusion-api.rest-api-client; writes use the active Run Book and core.data-loader.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| EnabledFlag | Y | Create; field omitted | No |  |
| ChangeSinceLastRefresh | N | Create; field omitted | No |  |

Do not default ViewApplicationId, SetCode, SetId, language, module identity, dates or audit fields. LookupType is the task scope EXM_SIC_CODE, not an inferred destination value. Preserve omitted optional values on update. Defaults are established by LookupGenericEO.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SIC.DEFAULTS | step | 40 | apply_default | resolved->SIC.DESIGN;unresolved->SIC.ERROR | SIC.DEPENDENCIES | stop | Apply documented defaults only when the create input omits the field |
