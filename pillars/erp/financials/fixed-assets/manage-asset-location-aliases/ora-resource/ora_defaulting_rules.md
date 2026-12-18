# Defaulting Rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| EnabledFlag | Y, explicitly proposed and serialized by FSCR from the observed UI default | New alias with omitted status; current FSM contract supports this field | No |  |

## UI Initialization and FSM Scope

| Field | Observed VM implementation | FSM implication |
|---|---|---|
| EnabledFlag | LocationAliasUIVO.xml: DefaultValue=Y on the UI ViewAttribute | The service view has no corresponding declared default. The Standard Defaults row is an explicit FSCR proposal, not an assumed importer default |
| StartDateActive | LocationAliasUIAMImpl.createLocationAliasRow sets the current application-runtime timestamp during UI creation | No same default was found in the reviewed service view or import method. Do not substitute the agent machine date or silently assume the UI initializer runs during import |
| EndDateActive and Description | No default declaration found in the reviewed alias entity/service/UI view | Keep user-supplied values. For omitted create values use only the verified current import contract's optional-field semantics |
| Segment columns | No static segment default declaration found in the reviewed alias entity/service/UI view | Do not invent segment values or copy full-combination defaults; configured alias behavior must come from the selected KFF's current metadata |

## Omitted Component Handling

| Operation | FSCR preparation rule | Verified code boundary |
|---|---|---|
| Create | Preserve the user's partial pattern. Leave omitted components blank only when the current alias contract permits | This is not a source-defined segment default or proof that every empty pattern is accepted |
| Update | Resolve the exact existing alias, then explicitly preserve omitted fields in the prepared delta when the import contract permits. Block when preservation cannot be established | LocationAliasAMImpl.importData delegates to MigratorHelper.readXML. The reviewed alias code does not establish that an omitted XML/CSV field automatically preserves the database value |
| Explicit clear | Evaluate separately from omission and require verified import clearing semantics before accepting the delta | Do not infer clear-versus-preserve behavior from a blank CSV cell |

## Default Scope

The UI observations above are source facts, not additional defaults for FSM.
For an omitted StartDateActive, do not add a date when the verified target
contract allows an empty create value; otherwise request the business date.
Show the single applied FSCR business default in the parent Design Preview.
For omitted update descriptions, dates, translations and other existing values, use
the same explicit preservation rule as omitted components; do not rely on
unverified automatic migrator behavior.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LAA.APPLY_DEFAULTS | step | 60 | apply_default | applied->LAA.ENFORCE_DESIGN;blocked->LAA.HANDLE_ISSUES | LAA.CLASSIFY_OPERATION | stop | Apply Standard Defaults, Omitted Component Handling and Default Scope. |
