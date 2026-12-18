# Revenue policy error handling

## Error Situations

| Situation | What Should Happen |
| --- | --- |
| More than three high-risk classification levels or a classification unresolved in the target scope | Return the precise classification or count requiring correction; never substitute a risk classification. |
| Missing or ambiguous baseline | Preserve the requested key and report the scope and evidence needed to resolve it. |
| Failed external operation | The owning workflow records task, environment, stage, process ID if issued and last status. A retry requires a known safe resumption point. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARPOL.ERROR | terminal | 60 | terminal | none | none | stop | Report the blocking condition and its next action |
| ARPOL.PLAN | terminal | 70 | terminal | none | ARPOL.DESIGN | stop | Return the reviewed setup plan with its evidence and validation checkpoints |
