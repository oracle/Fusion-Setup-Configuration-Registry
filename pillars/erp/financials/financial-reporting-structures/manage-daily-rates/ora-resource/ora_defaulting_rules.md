# Daily rate defaults

| Field | Default | Applies When |
|---|---|---|
| To date | Use the requested day for both endpoints | User supplies one business date; both native columns are populated |
| Inverse rate | Keep the native field blank and preview the expected reciprocal | No explicit inverse supplied; rate-type controls permit the request |
| Descriptive attributes | Carry forward known values on updates; leave unused positions empty on creates | Carry forward available stored attributes. Preview blank output columns as clearing any existing values in both directions |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| GLDR.DEFAULTS | step | 50 | apply_default | ready->GLDR.DESIGN;blocked->GLDR.STOP | GLDR.BASELINE | stop | Resolve the single-day end, expected inverse and preserved attributes |
