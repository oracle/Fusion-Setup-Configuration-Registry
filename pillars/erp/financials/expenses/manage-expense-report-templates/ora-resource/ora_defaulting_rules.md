# Manage Expense Report Templates Defaulting Rules

## Workbook-First Defaults

Do not propose archetypes or seed input. Required blanks remain issues;
optional blanks for new records mean no value. Blanks for existing records preserve the target value.
Apply the defaults below only when the corporate-card contract does not
supply an explicit value.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Supplied workbook or correction value | Retain the validated implementor value | Initial workbook or either correction mode | No | |
| Business Unit, name, start date | Leave unknown values blank; retain supplied values | Generating intake | No | |
| Target-resolved existing blank or omitted field | Preserve the fresh-baseline value | Partial update | No | |
| Field-behavior `Blank` | Treat as an unentered field-behavior value | Any intake mode | No | |
| Explicit Clear | Null, only if nullable and supported | Implementor clears an existing-record field | No | |
| Optional target-resolved new-record blank | No value, as disclosed in intake instructions | Completed create intake | No | |
| New template card mapping and receipt flags | Mapping N; omitted receipt flag N and threshold null | Create | Receipt values only | |
| New type card receipt flag | Omitted flag N; omitted threshold null | Create | Receipt values only | |
| Selected card-enabled template/type | Preserve retained card values | Explicit card receipt, template card control or eligible mapping change | Apply only supplied supported fields | Builder |
| Policy | No assignment on Create; preserve existing association on Edit | Policy is outside captured scope | No | |
| Itemization display | Disabled, Enabled, Required | Intake presentation | No | |
| Legacy itemization labels | Not required becomes Disabled; Optional becomes Enabled | Reading older seed labels | No | |
| Account | Required for every created type; blank Edit preserves; supplied account number resolves the BU primary ledger and maps to Segment1 | Every imported expense type | No guessed ledger or account; missing Create account blocks packaging | Destination BU/ledger REST evidence |
| Tax and Projects | New types leave tax blank and Projects disabled unless supplied. Omitted edit fields preserve existing values | v1.5 imported expense type | Verified tax classification and type-level Projects values | Builder |
| Internal IDs, WHO and optimistic-lock data | Generated/resolved or preserved by authorized importer/Fusion | Save/verification | No | |
