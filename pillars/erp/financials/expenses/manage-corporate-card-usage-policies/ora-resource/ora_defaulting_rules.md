# Corporate Card Usage Policy Defaults


No business defaults are established by SRC-EO or SRC-EOJAVA. Never default missing limit, tolerances or display flag to zero or N. On create, omitted optional values remain blank. On update, merge only explicit changes into the fresh baseline; preserve all other fields. An explicit clear is different from an omitted field and must still satisfy the final-row dependency and ordering checks. Audit values are owned by Fusion, not user defaults.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
| --- | --- | --- | --- | --- |


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CC_USAGE_DEFAULTS | step | 40 | apply_default | pass->CC_USAGE_DESIGN;fail->CC_USAGE_ERROR | CC_USAGE_LOOKUPS | stop | All requests |


## Sources

See [source evidence](../references/source-evidence.md) for the exact implementation and package contracts.
