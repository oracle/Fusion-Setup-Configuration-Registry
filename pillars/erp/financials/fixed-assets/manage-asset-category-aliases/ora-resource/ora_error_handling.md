# Error Handling

Use the parent Fixed Assets error, preview, approval, retry and persistence
contracts. Apply the alias-specific diagnoses below without reproducing those
shared policies.

## Error Situations

| Situation | What Should Happen |
|---|---|
| StructureInstanceCode cannot be resolved for CAT# | Report the requested instance and missing/ambiguous owning KFF evidence; return to dependency readiness |
| Existing Name/instance conflicts with Create | Report the exact differing alias fields from Operation Classification and request an explicit operation decision |
| Dependent component lacks parent context | Request the unresolved business parent identified by the value resolver; retain the intended partial mapping |
| Alias import unexpectedly updates or duplicates a record | Stop and reconcile the current exact Name/instance and approved delta through the existing-alias resolver; retain any accepted request identity |
| Translation mapping fails | Identify the affected alias, language and unresolved mapping; preserve other row findings |
| Imported alias differs from the approved pattern | Return the parent read-back differences, including intentional blank components; do not report a verified alias |

## Alias Result Disclosure

Show Name, structure business code, supplied component prompts/values and exact
alias differences. Internal shorthand codes and numeric instance keys stay out
of business previews.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CAA.HANDOFF | decision | 100 | execution_gate | ready->CAA.READY;incomplete->CAA.APPROVAL_PENDING | CAA.FINAL_READINESS | stop | Require completed read-only FINAL_READINESS and the unchanged immutable artifact; return validated_for_import without requiring submission approval or an acceptance receipt. Data Loader obtains submission approval after task validation and its final preview. |
| CAA.READY | terminal | 810 | terminal | none | CAA.HANDOFF | stop | Return validated_for_import to the parent; this is not an import-completion result. |
| CAA.MATCHED | terminal | 850 | terminal | none | CAA.CLASSIFY_OPERATION | stop | Return the completed comparison result from Operation Classification. |
| CAA.HANDLE_ISSUES | step | 900 | error_handler | reported->CAA.BLOCKED | none | stop | Apply Error Situations and Alias Result Disclosure; delegate shared failure handling to the parent. |
| CAA.BLOCKED | terminal | 920 | terminal | none | CAA.HANDLE_ISSUES | stop | Return findings and the safe resume stage. |
| CAA.APPROVAL_PENDING | terminal | 930 | terminal | none | CAA.HANDOFF | stop | Return the missing, stale or mismatched validation/artifact evidence. Do not request submission approval during task validation. |
| CAA.INPUT_PENDING | terminal | 950 | terminal | none | none | stop | Return the business inputs requested by the reached input-request node. |
