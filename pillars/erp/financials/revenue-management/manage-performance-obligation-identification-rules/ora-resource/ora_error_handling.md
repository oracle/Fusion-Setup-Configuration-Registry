# Performance obligation identification rules — error handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Invalid rule or grouping criterion | Identify the row and missing or conflicting business value |
| Unknown import outcome | Keep the process ID and candidate hash and reconcile before retry |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Catalog mismatch | Wrong task, environment or package schema | Obtain fresh exact-task evidence |
| Input validation | Ambiguous name, invalid grouping or unresolved reference | Stop the batch and clarify the field |
| Process failed | Import completed with failed records | Retain process logs and inspect persisted setup |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Candidate review | Environment, task, immutable hash, row counts, changed fields and retained-state plan |
| Reconciliation | Terminal process status, warnings, requested values, sibling criteria and translation preservation |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Uncertain target or failed process | Never resubmit the candidate automatically |
| Missing child rows | Never infer deletion from omission |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| POIR.EXECUTION_GATE | step | 60 | execution_gate | success->POIR.DONE;failure->POIR.RETURN_ISSUES | POIR.DESIGN | stop | always |
| POIR.RETURN_ISSUES | terminal | 80 | terminal | none | none | stop | on failure |
| POIR.DONE | terminal | 70 | terminal | none | POIR.EXECUTION_GATE | stop | on success |
