# Source Application Defaults

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| LookupType | Fixed PJF_PM_PRODUCT_CODE derived parent join; conflicting selector rejected | Every new row | No | |
| EnabledFlag | Y disclosed and explicitly serialized | Create row with omitted flag; never update_dff assertions | No; preserve supplied valid N | |
| LookupCode and Meaning | No default; exact agreed strings, preserving case and any explicitly approved spaces; no automatic uppercase or underscore replacement | Every row | No | |
| Description, dates, DisplaySequence and Tag | Omit from business input and use empty native new-row cells; actual server values require readback | Omitted create optionals | No | |
| Audit | Empty new-child cells managed by Fusion; never customer-supplied | New native child row | No | |
| DFF fields and context | No inferred values; retain supplied validated values separately from native rows; omitted existing values are untouched | DFF branch | No | |

No default applies to existing no-op rows. Omitted optionals never authorize
clearing existing data. A historical seeded date or downstream Projects API
source-code default is not this task's create default. Empty CSV cells do not
prove universal null/clear/default behavior; verify them in controlled tests.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SRCAPP.DEFAULTS | step | 20 | apply_default | applied->SRCAPP.ROUTE;issues->SRCAPP.ISSUES | SRCAPP.INPUT | stop | Resolve per-new-row defaults without changing supplied values |
