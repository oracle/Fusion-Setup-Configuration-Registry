# Client-Side Defaulting

Sources: the task owner's explicit defaulting instruction and [Create one special handling type — Oracle Procurement 26D](https://docs.oracle.com/en/cloud/saas/procurement/26d/fapra/op-specialhandlingtypes-post.html).

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Requires Single Supplier | true | The field is omitted on a create record after local validation | No; preserve an explicitly supplied false or true | |

Leave this field omitted on an update when no value was supplied. Do not treat
null, empty text, or a string boolean as omission. Do not add other client-side
defaults; the backend owns remaining defaulting.

Serialize Boolean values, including this default, as lowercase `true` or
`false` when writing text in a workbook or loader artifact. Preserve explicit
values; JSON uses Boolean literals rather than quoted strings.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SHT.APPLY_DEFAULTS | step | 30 | apply_default | completed->SHT.READY_FOR_DATALOADER | SHT.CHECK_CODE_PREFIX | stop | Basic input and code-prefix checks passed |
