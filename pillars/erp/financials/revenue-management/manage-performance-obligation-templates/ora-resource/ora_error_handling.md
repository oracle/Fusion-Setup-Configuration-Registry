# Performance obligation templates: error handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing scope or identity | Return the missing field and stop before a candidate |
| Stale baseline or unknown process outcome | Reconcile the original process and refresh exact-task evidence before another candidate |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Input validation | Invalid date, duplicate identity or conflicting rows | Reject the batch with row-level issues |
| Catalog mismatch | Wrong task or package shape | Obtain exact-task template and current export |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Preview | Show environment, scope, changed fields, row counts, validation result and immutable hash |
| Result | Report process ID, terminal state, warnings and persisted outcome separately |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Omitted assignments or translations | Never interpret omission as a deletion |
| Unknown import outcome | Never replay the import automatically |
| Unverified field or reference | Keep the operation unresolved until semantic qualification |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| POT.EXECUTION_GATE | step | 60 | execution_gate | success->POT.DONE;failure->POT.RETURN_ISSUES | POT.DESIGN | stop | always |
| POT.RETURN_ISSUES | terminal | 80 | terminal | none | none | stop | on failure |
| POT.DONE | terminal | 70 | terminal | none | POT.EXECUTION_GATE | stop | on success |
