# Maintenance Condition Defaults

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MCC.DEFAULTS | step | 40 | apply_default | resolved->MCC.DESIGN;invalid->MCC.ISSUES | MCC.DEPENDENCIES | stop | Create defaults only; preserve update intent separately |

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| PersonTypeCode | EMP | New condition, person type omitted and no explicit different person-type intent | No | |
| JobBasedFlag | N | New condition and no job restriction requested | No | |
| SchedulingFlag | Y | New condition and no explicit staffing choice; disclose the resulting managed-resource scope | No | |
| UnitOfMeasure | HOURS | New condition and rate unit omitted | No | |
| EnableConditionFlag | Y | Documented new-condition enabled default; preserve explicit disable | No | |

## Default Boundaries

Accept an explicit positive ProcessOrder or the user's relative processing-order
intent. For "last", reuse an available authoritative current-data export for
this exact task and target. Read ProcessOrder from all condition parent rows,
including disabled conditions, and use max(ProcessOrder) + 1; use 1 only when
the complete export establishes there are no conditions. Validate the result
against the native 18-digit positive integral field. Preserve a later explicit
numeric choice rather than replacing it with a derived value.

Record the export reference, target, acquisition time, completeness and derived
value. A header-only template, partial/filtered export, mismatched target or
stale snapshot cannot establish the last order. If no suitable export exists,
hand off current-data acquisition through the active workflow's governed
task-level export route, subject to its prerequisites and approval. Do not
substitute a direct condition-collection request. If acquisition is unavailable,
ask for a numeric order and explain the missing export. This is a snapshot-based
order, not a guarantee against concurrent changes.

Preserve
supplied calendar, pool, hierarchy and reference-date values; do not synthesize
target IDs or configured defaults. Omitted optional values use native Fusion
processing rather than an author-supplied lookup or default.

No default is invented for rates, currencies, description, organization, BU,
job rows or translations. A populated rate needs its own supplied currency or
an already authorized explicit value. Create literals above do not reset updates.

Use existing authorized native state if it is already supplied. Additional
current-state acquisition is needed only when the requested relative order
cannot otherwise be resolved; it is not mandatory for an explicit numeric order
or an optional authoring check.
Preserve requested field presence without inventing clear tokens or sentinels.
