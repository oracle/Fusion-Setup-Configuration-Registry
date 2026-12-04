# Defaulting rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| IBY_CODE_MAP_GROUP.CodeMapGroupCode | Import comment explicitly says code is not sequence generated. Require explicit stable customer code; do not reproduce unproven UI code generation. | Only stated source condition; never fill unknown business input | No |  |
| IBY_CODE_MAP_GROUP.CodeMapGroupName | No task import default declared; serialize explicit approved value when required. | Only stated source condition; never fill unknown business input | No |  |
| IBY_CODE_MAP_GROUP.Description | No import default. KEEP copies the fresh baseline value; SET serializes approved text; CLEAR uses an explicitly approved blank on this nullable field. Reviewed CSV/XML chain converts blank to null; pod confirmation remains pending. | Only stated source condition; never fill unknown business input | No |  |
| IBY_CODE_MAP_GROUP_TRANSLATION.IBY_CODE_MAP_GROUP.CodeMapGroupCode | Copy exact owning row identity; never independently edit contextual aliases. | Only stated source condition; never fill unknown business input | No |  |
| IBY_CODE_MAP_GROUP_TRANSLATION.IBY_CODE_MAP_GROUP.CodeMapGroupName | Copy exact owning row identity; never independently edit contextual aliases. | Only stated source condition; never fill unknown business input | No |  |
| IBY_CODE_MAP_GROUP_TRANSLATION.CodeMapGroupCode | Copy exact owning row identity; never independently edit contextual aliases. | Only stated source condition; never fill unknown business input | No |  |
| IBY_CODE_MAP_GROUP_TRANSLATION.CodeMapGroupName | No task import default declared; serialize explicit approved value when required. | Only stated source condition; never fill unknown business input | No |  |
| IBY_CODE_MAP_GROUP_TRANSLATION.Description | No import default. KEEP copies the fresh baseline value; SET serializes approved text; CLEAR uses an explicitly approved blank on this nullable field. Reviewed CSV/XML chain converts blank to null; pod confirmation remains pending. | Only stated source condition; never fill unknown business input | No |  |
| IBY_CODE_MAP_GROUP_TRANSLATION.Language | No task import default declared; serialize explicit approved value when required. | Only stated source condition; never fill unknown business input | No |  |
| IBY_CODE_MAP_GROUP_TRANSLATION.SourceLang | Explicit installed LanguageCode for supplied TL rows; preserve on updates unless approved. Framework-created TL rows default SourceLang to current session language; this is not permission to guess it for an explicit row. | Only stated source condition; never fill unknown business input | No |  |
| ORA_IBY_CODE_MAP_FIELD.IBY_CODE_MAP_GROUP.CodeMapGroupCode | Copy exact owning row identity; never independently edit contextual aliases. | Only stated source condition; never fill unknown business input | No |  |
| ORA_IBY_CODE_MAP_FIELD.IBY_CODE_MAP_GROUP.CodeMapGroupName | Copy exact owning row identity; never independently edit contextual aliases. | Only stated source condition; never fill unknown business input | No |  |
| ORA_IBY_CODE_MAP_FIELD.CodeMapFieldName | No task import default declared; serialize explicit approved value when required. | Only stated source condition; never fill unknown business input | No |  |
| ORA_IBY_CODE_MAP_FIELD.CodeMapGroupCode | Copy exact owning row identity; never independently edit contextual aliases. | Only stated source condition; never fill unknown business input | No |  |
| ORA_IBY_CODE_MAP_FIELD.DefaultValue | No import default. KEEP copies the fresh baseline value; SET serializes approved text; CLEAR uses an explicitly approved blank on this nullable field. Reviewed CSV/XML chain converts blank to null; pod confirmation remains pending. | Only stated source condition; never fill unknown business input | No |  |
| ORA_IBY_CODE_MAP_FIELD.ReturnInputFlag | UI VO default N only; import has no declared default. Ask return-input behavior and serialize Y or N explicitly. | Only stated source condition; never fill unknown business input | No |  |
| ORA_IBY_CODE_MAP_FIELD.InputValueSet | No task import default declared; serialize explicit approved value when required. | Only stated source condition; never fill unknown business input | No |  |
| ORA_IBY_CODE_MAP_FIELD.OutputValueSet | No task import default declared; serialize explicit approved value when required. | Only stated source condition; never fill unknown business input | No |  |
| ORA_IBY_CODE_MAP_FIELD_VALUE.IBY_CODE_MAP_GROUP.CodeMapGroupCode | Copy exact owning row identity; never independently edit contextual aliases. | Only stated source condition; never fill unknown business input | No |  |
| ORA_IBY_CODE_MAP_FIELD_VALUE.IBY_CODE_MAP_GROUP.CodeMapGroupName | Copy exact owning row identity; never independently edit contextual aliases. | Only stated source condition; never fill unknown business input | No |  |
| ORA_IBY_CODE_MAP_FIELD_VALUE.ORA_IBY_CODE_MAP_FIELD.CodeMapFieldName | Copy exact owning row identity; never independently edit contextual aliases. | Only stated source condition; never fill unknown business input | No |  |
| ORA_IBY_CODE_MAP_FIELD_VALUE.ORA_IBY_CODE_MAP_FIELD.CodeMapGroupCode | Copy exact owning row identity; never independently edit contextual aliases. | Only stated source condition; never fill unknown business input | No |  |
| ORA_IBY_CODE_MAP_FIELD_VALUE.InputValue | No default; preserve text including leading zeros and case; never cast numeric-looking codes. | Only stated source condition; never fill unknown business input | No |  |
| ORA_IBY_CODE_MAP_FIELD_VALUE.OutputValue | No default; preserve text including leading zeros and case; never cast numeric-looking codes. | Only stated source condition; never fill unknown business input | No |  |

UI ReturnInputFlag=N is not an FSM default. Require explicit Y/N (Yes/True and No/False normalize to these codes). Internal child IDs and audit history are framework-owned and excluded from normal business input. Sources: SRC-IMPL-027/029/044/046; SRC-FW-MIGRATOR.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CMG.DEFAULTS | step | 40 | apply_default | pass->CMG.DESIGN;fail->CMG.ISSUES | CMG.DEPENDENCIES | stop | Selected task create or update |
