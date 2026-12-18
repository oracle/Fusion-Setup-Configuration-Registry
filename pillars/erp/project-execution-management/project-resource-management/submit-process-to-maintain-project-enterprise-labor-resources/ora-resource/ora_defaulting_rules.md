# Maintain Labor Resources Defaults

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MLR.DEFAULTS | step | 20 | apply_default | materialized->MLR.ACTIONS | MLR.INPUT | stop | New preparation; explicit choices preserved |

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Create resources | Y | Omitted on new request preparation | No | |
| Remove resource availability | Y | Omitted on new request preparation | No | |
| Update resource personal information | N | Omitted on new request preparation | No | |
| Update resource additional information | N | Omitted on new request preparation | No | |

These are native initial scheduler defaults, not prior-run values or execution
approval. Materialize all four values in the immutable preview, including the
removal choice. Explicit N always wins over a default. An explicit blank/null
requires clarification rather than silently adopting a default.

Do not invent a condition filter, person, pool, calendar, rate, currency,
recurrence, effective date or requested start time. Resource attributes are
supplied by applicable maintenance conditions and the process's own documented
rules. This task does not replace the owning setup task or edit condition defaults.
