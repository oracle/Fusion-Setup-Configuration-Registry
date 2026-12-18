# Staffing Status Create Defaults

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PSS.DEFAULTS | step | 40 | apply_default | resolved->PSS.DESIGN;invalid->PSS.ISSUES | PSS.DEPENDENCIES | stop | Materialize documented new custom-evaluation defaults only |

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| ObjectType | RESOURCE | New custom resource staffing-status definition | No | |
| ActiveFlag | Y | New definition and active choice omitted | No | |
| InitialStatusFlag | N | New custom definition; initial indicator is read-only in the task UI | No | |
| SeededFlag | N | New customer-defined evaluation label | No | |
| SystemFlow | NOM_FLOW | New custom nomination evaluation definition | No | |
| SystemStatusCode | IN_PROCESS | New custom nomination evaluation definition | No | |
| UsedBy | PMRM | New custom definition and setter authority omitted | No | |

Preserve explicit permitted Active and UsedBy choices. Preserve existing values
on update and keep original/current/requested presence states separate; a missing
cell is not automatically a native clearing instruction. Do not default a name,
description, language, workflow transition, generic attribute or effective date.
Do not promote a custom row into the initial or delivered status family.
