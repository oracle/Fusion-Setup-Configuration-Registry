# Manage Collectors — defaulting

Source basis: reviewed CollectorEO, CollectorServiceAMImpl, CollectorService CollectorVO, actual UI CollectorVO and row implementation, shared setup seeds and user-supplied MigratorHelper. Source IDs below identify the bounded reviewed evidence; FSCORE_MAIN_GENERIC helper equivalence to a deployed release is unverified.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Status | No automatic business default; require explicit enabled intent | Create | No |  |
| ResourceType | No automatic import default; require explicit type | Create | No |  |
| Unrequested persisted fields | Preserve exact baseline; no business value invented | Update | No |  |

UI Status A and ResourceType RS_EMPLOYEE defaults are UI-only. CollectorEO has Status I, while the import service has no local override. Explicit design prevents relying on the difference. UI setters that clear/set InactiveDate do not establish service behavior. COL-CODE-EO-01, COL-CODE-ACTUAL-UIVO-01, COL-CODE-UIROW-01, COL-CODE-VO-01.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| COL.DEFAULTS | step | 40 | apply_default | success->COL.DESIGN;failure->COL.ISSUES | COL.DEPENDENCIES | stop | All requests |
