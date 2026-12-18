# Manage Classrooms Defaulting Rules

For `operation=update`, no create defaults apply. Omitted values remain unchanged;
null means an explicit clear request and requires a supported clear contract.
Never default Description to Title, Set to COMMON or Status to Active on update.
See [Classroom maintenance](../../references/classroom-maintenance.md).

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Description | Exact user-provided Title | Description is missing and the user explicitly accepts the one-time warning and chooses to continue | No |  |

An explicit Skip means omit an optional field; it is not a default. Never default Title, Location, Owner, Data Loader keys, Set, Capacity, Contact, Training Supplier, Status, DFF context or segments, or advanced source-reference fields. When a template is needed, the workflow may generate the business-friendly XLSX; this is intake preparation, not a business-value default. The technical live-metadata workbook stays internal. Never assume COMMON, Active, or any person role.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CL.APPLY_DEFAULTS | decision | 4 | apply_default | applied->CL.ENFORCE_DESIGN;not_applicable->CL.ENFORCE_DESIGN;blocked->CL.BLOCKED;failure->CL.FAILED | CL.CHECK_DEPENDENCIES | stop | Apply only the explicitly accepted Description default; preserve all other values and Skip decisions |
