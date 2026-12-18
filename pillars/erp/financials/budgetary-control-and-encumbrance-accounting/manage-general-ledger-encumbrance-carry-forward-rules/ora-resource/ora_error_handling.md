# Encumbrance Carry Forward Rules Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Invalid package, rule or filter input | Stop the affected candidate before preview. Record the rule, object, row, field, failure and correction with redacted evidence |
| Missing or ambiguous lookup | Record the resolver and match coverage. Stop the dependent filter or rule. Keep unavailable, ambiguous, inactive and absent results distinct |
| Unqualified operation or transport | Record the exact unverified behavior so it can be reviewed. Do not infer defaults or match semantics from a template alone |
| Later approved import reaches a terminal result | Read Data Loader status and native process logs, then reconcile a fresh complete native export before assessing what persisted. In the waived orphan-link test Data Loader reported success, while the native log recorded warnings and the re-export showed parent-only persistence. Report partial changes before proposing a correction. Retry requires reconciliation and approval |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Validation completion | Selected task, operation, applicable checks and evidence. An import preview and approval of its exact archive belong to Data Loader |
| Post-import reconciliation | Record load status, counts and warnings. In a complete same-task re-export, compare the exact Name, chart context, description, linked rows, filter XML and segment projections to the approved package. For a description-only update, confirm Description is the sole business difference from the baseline and the linked filter count and values agree. Keep application-managed audit fields, generated IDs and DFF outside the business comparison |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ECF.READY | terminal | 60 | terminal | none | ECF.DESIGN | stop | All applicable validation checks passed |
| ECF.DIAGNOSE | step | 70 | error_handler | reported->ECF.RETURN_ISSUES | none | stop | Classify the validation blocker and record evidence |
| ECF.RETURN_ISSUES | terminal | 80 | terminal | none | none | stop | Return actionable blocking findings |
