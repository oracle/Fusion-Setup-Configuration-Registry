# Revenue scheduling rule error handling

## Error Situations

| Situation | What Should Happen |
| --- | --- |
| Two schedule lines have the same period number or their parent name and set do not match | Return the conflicting period and parent key and request correction. |
| Missing or ambiguous baseline | Preserve the requested key and report the scope and evidence needed to resolve it. |
| Failed external operation | The owning workflow records task, environment, stage, process ID if issued and last status. A retry requires a known safe resumption point. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARSCH.ERROR | terminal | 60 | terminal | none | none | stop | Report the blocking condition and its next action |
| ARSCH.PLAN | terminal | 70 | terminal | none | ARSCH.DESIGN | stop | Return the reviewed setup plan with its evidence and validation checkpoints |
