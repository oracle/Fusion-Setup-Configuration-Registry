# Contingency assignment rule error handling

## Error Situations

| Situation | What Should Happen |
| --- | --- |
| Ambiguous parent or rule, unresolved result, or an unverified change to an expression | Return the affected key, business field and evidence required to resolve it. |
| Missing or ambiguous baseline | Preserve the requested key and report the scope and evidence needed to resolve it. |
| FSM warns that a parent row is missing and skips a child | Check the detailed process log and compare a fresh export with the baseline. Rebuild with the exact parent chain and request review of the revised package. |
| Failed external operation | The owning workflow records task, environment, stage, process ID if issued and last status. A retry requires a known safe resumption point. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARASSIGN.ERROR | terminal | 60 | terminal | none | none | stop | Report the blocking condition and its next action |
| ARASSIGN.PLAN | terminal | 70 | terminal | none | ARASSIGN.DESIGN | stop | Return the reviewed setup plan with its evidence and validation checkpoints |
