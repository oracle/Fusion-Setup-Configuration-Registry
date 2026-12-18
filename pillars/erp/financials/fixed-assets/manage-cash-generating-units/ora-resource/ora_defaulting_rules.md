# Defaulting Rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Business Enabled state | Yes; explicit FSCR proposal, serialized through Status Mapping | New CGU with omitted status and a verified compatible target contract | No |  |
| Description | Blank optional description | Create with omitted Description and current metadata permitting blank | No |  |

## Omitted-Value Handling

| Operation or field | What Happens | Verified source boundary |
|---|---|---|
| Book scope | No default; consume the explicit selected-book or unassigned scope | BookTypeCode is nullable in the entity and XSD; no automatic current-book assignment was found |
| CGU name | No default | CashGeneratingUnit is required by CashGenUnitEO |
| Update | Explicitly preserve all omitted Description/status and other unchanged contract fields from the exact current row when safe under the current import contract | importData delegates to MigratorHelper.readXML; automatic omission preservation is not established |
| Explicit clear | Treat separately from omission; require verified target clearing semantics and exact approved delta | A blank CSV cell alone does not prove preserve-versus-clear behavior |
| Technical keys | Do not fabricate or accept user values; let the migration alternate-key mechanism resolve them | importData calls updatePrimaryKeysInXML using AltKey_CashGenUnit |

## Template Default Evidence

The verified same-task template is header-only and declares no default values.
It establishes field names, order and string types; it does not demonstrate
what Fusion supplies for an omitted or blank value. Name and book selection
have no FSCR default. Omitted Description is an explicit blank-create proposal,
and omitted status uses the Standard Defaults proposal. Neither is a measured
Oracle importer default. A live import/read-back is still needed to verify
actual behavior; do not infer it from template emptiness.

## UI Versus FSM Defaults

CashGenUnitUIVO contains a DisabledFlag transient expression of Y, while the
shared selectable-unit criterion accepts null or N. No matching default was
found in the entity or service view, and the reviewed UI AM has no CGU create
initializer. Do not copy that UI expression into FSM or claim it proves an
importer default. The explicit Enabled=Yes proposal above is FSCR policy,
not an Oracle default. Show it in the Design Preview and use Status Mapping
from ora_reference_lookups.md. Preserve every explicit valid user choice.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CGU.APPLY_DEFAULTS | step | 50 | apply_default | applied->CGU.ENFORCE_DESIGN;blocked->CGU.HANDLE_ISSUES | CGU.CLASSIFY_OPERATION | stop | Apply Standard Defaults and Omitted-Value Handling. |
