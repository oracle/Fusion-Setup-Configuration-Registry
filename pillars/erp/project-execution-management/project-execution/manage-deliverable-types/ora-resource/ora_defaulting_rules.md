# Defaulting Rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| DeliverableTypeClass | DOCUMENT | Customer type create | No; class is derived for this scope | |
| Supplied From Date / StartDateActive | Use the validated explicitly supplied calendar date | From Date supplied | No; preserve the supplied calendar date | |
| Omitted From Date / StartDateActive | resolved_creation_date with creation_date_provenance; assign the same frozen date to every eligible row in the request | Create, identity is absent and From Date omitted; confirmed creation-date context resolved | No; never replace supplied dates or repair explicit blank/null values | resolve_deliverable_type_creation_date |
| Date serialization | Format the validated supplied or resolved default calendar date as YYYY/MM/DD in native StartDateActive and EndDateActive; e.g. supplied 2026-12-01 becomes 2026/12/01 without changing its day | Preparing a new parent row | No additional date or timezone shift after date resolution | |
| Description and To Date | Empty native CSV cells when omitted on a new row; no implicit clearing of an existing row | New type only | No | |
| Existing values | Compare requested fields before applying creation defaults. Omitted fields are not comparison criteria and never trigger a write | Existing type | Return ALREADY_MATCHES if every requested value matches; otherwise hold update as specified in Design Rules | find_deliverable_type_by_identity |
| Disabled | No serialized default; there is no native CSV column. Do not infer a stored N default from an unchecked control | All FSM requests | No | |
| EnterpriseId | Resolved target enterprise identifier | Preparing parent record | No copied or seeded fallback | resolve_deliverable_type_enterprise |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJE.DT.DEFAULTS | decision | 40 | apply_default | resolved->PJE.DT.VALIDATE_EFFECTIVE_DATES;blocked->PJE.DT.RETURN_ISSUES | PJE.DT.DEPENDENCIES | stop | Apply only Standard Defaults; preserve supplied dates and existing state; assign the resolved request-level creation date only to absent new records with From Date omitted |
