# Source Application Defaults

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| LookupType | Fixed PJF_PM_PRODUCT_CODE parent scope; conflicting selector rejected | Every new row | No | |
| Lookup type Meaning and Description | No default; send only supplied values that differ from the current parent | Lookup type update | No | |
| Standard code fields | Keep saved values for omitted fields and apply no defaults | update_code | No | |
| EnabledFlag | Y disclosed and explicitly serialized | Create row with omitted flag; never update_dff assertions | No; preserve supplied valid N | |
| LookupCode and Meaning | No default; exact agreed strings, preserving case and existing code identity | Every row | No | |
| Description, dates, DisplaySequence and Tag | Omit unsupplied fields from the create body. Report actual server values after readback | Omitted create optionals | No | |
| Audit | Let Fusion populate audit fields | New lookup code | No | |
| Required DFF and context | For a new code, use a concrete deployed default only if the planner validates it. Resolve a deployed context default against the enabled options and include any derived DFF values in the approval preview. Keep omitted existing DFF values | New code with a required field or an applicable context default | No; explicit values take precedence | |

No default applies to existing no-op rows. Omitted optionals never authorize
clearing existing data. A historical seeded date or downstream Projects API
source-code default is outside this task's create contract.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SRCAPP.DEFAULTS | step | 20 | apply_default | applied->SRCAPP.ROUTE;issues->SRCAPP.ISSUES | SRCAPP.INPUT | stop | Resolve per-new-row defaults without changing supplied values. For lookup type and standard code updates use only supplied values |
