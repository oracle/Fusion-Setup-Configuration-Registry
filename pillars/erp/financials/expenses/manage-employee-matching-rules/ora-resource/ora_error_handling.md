# Employee matching errors and review

## Error Handling

| Situation | What Should Happen |
|---|---|
| Invalid workbook | Report the affected rows and require correction before preview. |
| Unavailable lookup inventory | Stop and report authorization, transport, response-contract, or paging failure. |
| Fusion failure after an approved submission | Retain the process result or log under the project and report the attempt through Data Loader. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| EMP_MATCH_REVIEW | terminal | 6 | terminal | none | EMP_MATCH_DESIGN | stop | Return validated design for review |
