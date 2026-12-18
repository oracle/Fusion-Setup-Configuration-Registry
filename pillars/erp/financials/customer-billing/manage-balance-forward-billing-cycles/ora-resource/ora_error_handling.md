# Balance forward billing cycle error handling

## Error Situations

| Situation | What Should Happen |
| --- | --- |
| Wrong task, release, environment or malformed archive | Identify the inconsistent metadata or member and require the exact-task export receipt. |
| Missing duplicate or orphan identity | Report the affected entity and request complete evidence. |
| Header update or child write | Stop before generating an import artifact. Existing dates and language rows require independently qualified preservation. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARBFB.ERROR | terminal | 60 | terminal | none | none | stop | Report cause and next action |
| ARBFB.PLAN | terminal | 70 | terminal | none | ARBFB.DESIGN | stop | Return the read-only schedule review |
