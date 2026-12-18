# Defaulting Rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Enabled | Y | Mapping-row enabled value is omitted | Yes | |
| EffectiveStartDate | 1951-01-01 | Omitted on a new mapping value (POST) | No | |
| EffectiveEndDate | 4712-12-31 | Omitted on a new mapping value (POST) | No | |
| NumberInputs | Count of resolved ordered sources (1–10) | Operational Mapping Set | No. Reject a conflicting supplied count. | |
| MappingSetCode | Convert the supplied Mapping Set Name to uppercase and replace each space with an underscore. Reject or resolve any remaining disallowed characters; check the 30-character limit and application-scoped collisions before use. | New Mapping Set when MappingSetCode is omitted | Yes; preserve a valid explicit MappingSetCode | find_mapping_set |
| AmbContextCode | DEFAULT | No explicit context is supplied; use for read/duplicate scope only. Returned/entity field; do not include it in a REST create payload. | Yes | |
| SourceTypeCode | S | Setup Sources REST resolves the source but omits SourceTypeCode | No | resolve_mapping_set_input_source |
| StripeId | Resolved chart-of-accounts ID | OutputType is Account Combination or Segment | No | resolve_account_combination_ccid |
| Flavor fallback output | Unset on create. Preserve stored default on PATCH. | Default output omitted | No | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MS.DEFAULTS | step | 40 | apply_default | applied->MS.DESIGN;blocked->MS.HANDLE_ERROR | MS.DEPENDENCIES | stop | After REST dependencies are ready and before design enforcement |
