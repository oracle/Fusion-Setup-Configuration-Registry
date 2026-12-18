# Segment value security defaults

Authoring source: FSCR-Segment-Value-Security-Assignment.xlsx,
Inputs and CSV, rows 15–18; Lookups and evidence, row 52. Assignment defaults apply only to a new user assignment. Policy defaults are
listed separately and apply only to a new policy definition. Neither changes baseline rows.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SVSA.DEFAULTS | step | 40 | apply_default | passed->SVSA.ROLE;failed->SVSA.ERROR | SVSA.STATIC | stop | Each row after policy and static resolution |
| SVSP.DEFAULTS | step | 280 | apply_default | passed->SVSP.DESIGN;failed->SVSA.ERROR | SVSP.EXISTING | stop | New policy groups; apply only policy defaults |

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| EndDate | Empty | Assignment: user omitted EndDate and selected policy has no EndDate | No | |
| EndDate | Selected PolicyEndDate; disclose this FSCR default | Assignment: user omitted EndDate and selected policy has a finite end date | No | |
| AttributeCategory | Empty | New base-flow assignment | No; nonempty flexfield input is unsupported | |
| CreatedBy | Empty | New assignment row | No; user-supplied audit identities are unsupported | |
| LastUpdatedBy | Empty | New assignment row | No; user-supplied audit identities are unsupported | |
| PolicyDescription and EndDate | Empty | Policy creation; omitted optional inputs | No | |
| AttributeCategory, ConditionFilterEnabledFlag, CreatedBy, LastUpdatedBy, GrantGuid and StatusCode | Empty | New base-flow policy rows; reject nonempty supplied technical values | No | |

The finite-policy default is explicitly defined by this skill, not inferred
Oracle behavior. For optional EndDate, an omitted or empty input is unset;
a supplied valid date is retained and checked by design enforcement. An invalid
date is not replaced with a default. Mandatory inputs have no defaults.
In particular, do not default StartDate, user, role, policy, value set, business
function, security context, context value or access level. Lookup-derived identifiers
are owned by the reference resolvers, not by this file. During a captured Data
Loader validation, compare the file with these rules; do not mutate captured
records or silently replace supplied values.

PolicyName, ValueSetCode, role, operator, operands, tree/version and StartDate
have no policy-creation defaults. Do not set StatusCode=SUCCESS or copy an
existing GrantGuid. Grant creation/status belong to Fusion processing.
