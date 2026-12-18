# Design Enforcement

Source: developer-selected existing FSM notification contract in pillars/hcm/hcm-tool/talent-profile-notifications-and-alerts-configuration/references/execution-contract.md and selection-review.md; developer-specified ProductCode HRR. This extension does not modify or delegate to the Profile provider. See ../references/execution-contract.md for the HRR execution contract.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Confirm scope and identities | Resolve only HRR rows from the validated current-data export and confirm any ambiguous candidate |
| 2 | Normalize explicit selection | Keep review bindings intact and require explicit enabled states; inspection cannot enter this path |
| 3 | Validate minimal package | Only selected changed rows, only NotifEnabled edits, native members and serialization preserved; no changes means no import |
| 4 | Enforce execution and verification gates | Core Data Loader owns its approval; successful recorded import requires independent approved fresh readback before verified |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Named notification request | Blocking | resolve_notification_inventory | Label/key absent, ambiguous or outside HRR | Show target inventory or ask candidate confirmation | No automatic selection |
| Narrow business scope | Blocking | resolve_notification_inventory | Include/exclude evidence does not account for every eligible row | Record complete scope decisions | User confirmation only |
| Package preparation | Blocking | resolve_notification_inventory | Any field other than NotifEnabled changes, or native metadata/members/header/row serialization is not preserved | Use offline helper and shared validator, only selected changed HRR rows | Only explicit enabled state |
| No-op | Informational | resolve_notification_inventory | No selected changed rows | Report current exact match; no package or import | No mutation |
| Readback | Blocking | resolve_notification_readback | Missing/ambiguous same-key row, wrong product or actual state mismatch | Persist readback_failed and explain next action | No replay |
| Other-product maintenance, creating/deleting alerts or delivery testing | Blocking | | Outside delivered HRR enabled-state scope | Route separate owning workflow | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_notification_inventory | Selection and package preparation | Validated HRR identity, current state, scope and source artifact binding | ora_reference_lookups.md |
| resolve_notification_readback | Post-import verification | Same-key fresh HRR actual state and original immutable desired state | ora_reference_lookups.md |


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TRN.DESIGN | decision | 5 | design_enforcement | changed->TRN.EXECUTION;no_change->TRN.NO_CHANGE;blocked->TRN.BLOCKED | TRN.DEFAULTS | stop | Normalize explicit selection and prepare minimal immutable changed-row ZIP; no unsupported edits. |
