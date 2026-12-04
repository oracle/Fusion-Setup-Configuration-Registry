# Corporate Card Expense Types Mapping Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Input/reference error | Return exact row/cell/context; preserve input; do not silently correct |
| Unresolved source contract | Retain evidence_unresolved for the exact condition; registry compilation is not evidence closure |
| Auth/transport/incomplete capture | Record unavailable separately from zero; follow core read recovery; stop candidate construction |
| Failed or uncertain Fusion submission | Retain permitted diagnostics and confirmed IDs; no automatic retry. Importer has separate commits, so check partial effects rather than promise atomic rollback |
| Persistence failure | Stop dependent work with artifact_persistence and safe artifact reference |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Preview | Exact environment, action, BU/template/card code, requested changes, preservation and qualification limitations |
| Import | Active Run Book and current core.data-loader approval for the exact immutable artifact. Task-rule success is not approval |
| Completion | Fresh same-task readback of target and preserved non-target business values. Accepted initiation is not setup completion |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CCETM.RETURN | terminal | 60 | terminal | none | CCETM.DESIGN | stop | Return validated task results to core; this terminal never submits |
