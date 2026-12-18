# Credit case folder template error handling

## Error Situations

| Situation | What Should Happen |
| --- | --- |
| Unsupported field, blank description, missing header or ambiguous identity | Return the affected business key and the evidence or explicit description needed to proceed. |
| Missing or ambiguous baseline | Preserve the requested key and report the scope and evidence needed to resolve it. |
| Failed external operation | The owning workflow records task, environment, stage, process ID if issued and last status. A retry requires a known safe resumption point. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARCFT.ERROR | terminal | 60 | terminal | none | none | stop | Report the blocking condition and its next action |
| ARCFT.PLAN | terminal | 70 | terminal | none | ARCFT.DESIGN | stop | Return the reviewed setup plan with its evidence and validation checkpoints |
