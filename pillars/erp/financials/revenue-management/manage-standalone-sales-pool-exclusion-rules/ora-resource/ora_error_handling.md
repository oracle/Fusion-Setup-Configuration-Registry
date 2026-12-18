# Standalone sales pool exclusion rules — error handling

## Error Situations

| Situation | What Should Happen |
| --- | --- |
| Wrong environment, release, task or template | Identify the mismatch and hold candidate generation. |
| No matching parent or multiple matches | Report the level and portable business inputs needed for a unique match. |
| Failed or uncertain import | Retain process IDs and diagnostics, obtain fresh exact-task evidence and reconcile before retry. |
| Unverified field or operation | Return its evidence gap and keep the change unsubmitted. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SSPE.INSPECTED | terminal | 50 | terminal | none | SSPE.DESIGN | stop | Return structural inspection findings only |
| SSPE.REPLAY_HANDOFF | terminal | 55 | terminal | none | SSPE.DESIGN | stop | Hand the unchanged export to the governed Data Loader preview for approval |
| RETURN_ISSUES | terminal | 60 | terminal | none | none | stop | Return the evidence gap before building a candidate |

## Workbook guidance

Distinguish invalid fields, unsupported operations, ambiguous identity, denied scope, invalid cursors and missing reference evidence. Fail closed without disclosing protected values or broadening a filter. Keep lookup absence distinct from provider failure. Report the rule ID, condition, validator stage, and any open mapping. Keep saved setup, evaluation and downstream effect as distinct outcomes.
