# Revenue contingency error handling

## Error Situations

| Situation | What Should Happen |
| --- | --- |
| Missing set, unrecognized event or ambiguous contingency name | Return the affected key, business field and evidence required to resolve it. |
| Missing or ambiguous baseline | Preserve the requested key and report the scope and evidence needed to resolve it. |
| Failed external operation | The owning workflow records task, environment, stage, process ID if issued and last status. A retry requires a known safe resumption point. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARCONT.ERROR | terminal | 60 | terminal | none | none | stop | Report the blocking condition and its next action |
| ARCONT.PLAN | terminal | 70 | terminal | none | ARCONT.DESIGN | stop | Return the reviewed setup plan with its evidence and validation checkpoints |
