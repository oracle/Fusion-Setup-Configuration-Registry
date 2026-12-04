# Service Types Defaults

For native FSM, only omitted-create Enabled defaults to Y; new-row omitted
optionals map to empty CSV cells and are recorded as omissions, not requested
N/blank equivalents. No defaults apply to updates or review. Existing updates
copy unspecified cells from this skill's own fresh native baseline. Record
business-to-native date transformation separately from defaults. The captured
mapping node checks these facts against exact business intent.

The tables below retain local comparison rules for read-only REST review and
historical proposal compatibility; they never authorize a REST mutation.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| EnabledFlag | Y | Create and EnabledFlag is omitted | No | |

All other optional fields remain omitted. Review never changes or defaults
stored values. Null and blank are not omissions.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFST.DEFAULTS | step | 30 | apply_default | applied->PJFST.PARENT;not_applicable->PJFST.PARENT;issues->PJFST.ISSUES | PJFST.DEPENDENCIES | stop | Every supported request; not_applicable for review or explicit EnabledFlag |
