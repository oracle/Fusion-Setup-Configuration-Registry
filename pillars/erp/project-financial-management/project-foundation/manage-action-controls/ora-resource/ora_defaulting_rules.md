# Action Control Defaulting Rules

Native input-presence behavior and business intent are separate. Omitted, blank or null native EndDateActive clears the end. This is not permission to clear an existing finite date when a high-level request merely omits a field. No environment, action or native date serialization default is inferred.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Source Application | No default; require exact resolved source | Every row | No | resolve_mac_source_application |
| Action | No default; require exact resolved delivered action | Every row | No | resolve_mac_delivered_action |
| From Date | No native default; require explicit intended calendar date | Every native row, including new rules | No | |
| To Date intent | High-level omission never clears a saved end. Propose carrying its exact saved value, resolve any ambiguous requested change, and show the resulting retain or clear effect before native preview | High-level request omits or ambiguously describes the end | No | resolve_mac_current_rules |
| To Date preserved value | Carry the exact finite saved To Date explicitly, or retain its proven open-ended state, after the current key and retain intent are resolved | Existing-rule proposal retains its end, including high-level omission | No | resolve_mac_current_rules |
| To Date open-ended result | No finite end after explicit open-ended intent; native omitted/blank/null has this effect, without an invented CSV sentinel | New open-ended rule or explicit reopen/clear intent after interval checks | No | |
| Native reference cells | Carry unchanged from the authoritative native baseline only under an established compatible preparation contract; never business-default their 19 values | Native preparation | No | resolve_mac_native_schema |

The manual UI initializes a new From Date to the session-local current day. That behavior does not supply an omitted FSM value. Keep supplied calendar dates stable; do not silently shift a date through time-zone conversion. Actual activation-day boundary behavior belongs to separately authorized behavioral verification.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MAC.DEFAULTS | step | 20 | apply_default | ready->MAC.DEPENDENCIES;issues->MAC.ERROR | MAC.SOURCE_LOOKUP | stop | Apply only the explicit no-default and presence policies after upfront source REST validation; retain preserve-current as unresolved until authoritative baseline resolution; no native file is serialized here |
