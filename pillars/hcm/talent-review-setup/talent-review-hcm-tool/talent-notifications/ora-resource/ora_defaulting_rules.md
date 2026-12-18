# Defaulting Rules

Source: developer-selected existing FSM notification contract in pillars/hcm/hcm-tool/talent-profile-notifications-and-alerts-configuration/references/execution-contract.md and selection-review.md; developer-specified ProductCode HRR. This extension does not modify or delegate to the Profile provider. See ../references/execution-contract.md for the HRR execution contract.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Product scope | HRR | All notification inventory and implementation | No; other products are out of scope | |
| Requested enabled state | No default; explicit Y/N intent required | Implementation | No | |
| Selection | Nothing implicitly selected | Review without exact user choices | No | |
| Provider identity | Nonblank globally unique NotifId; otherwise unique NotifName with provisional disclosure | Target identity resolution | No | resolve_notification_inventory |
| Continuation | Resume recorded process; never resubmit | Existing loader request | No | |


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TRN.DEFAULTS | step | 4 | apply_default | applied->TRN.DESIGN;invalid->TRN.BLOCKED | TRN.INVENTORY | stop | Apply HRR scope without inventing desired state, target identity or selection. |
