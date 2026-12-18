# Project Note Type errors and recovery

## Error Handling

| Situation | What Happens | Next Action |
|---|---|---|
| REQUIRED, CODE_INVALID, MEANING_INVALID, DESCRIPTION_INVALID, TAG_INVALID, DATE_INVALID or SEQUENCE_INVALID | Report affected code or position, field, and accepted value. Collect independent issues before package generation. | Requester corrects the values. |
| BASELINE_UNVERIFIED, INVALID_EXPORT, SCHEMA_MISMATCH or TASK_MISMATCH | Report the failed export, environment or assignment check. Mark dependent absence, uniqueness and ownership checks not assessed. Stop before preview. | Resolve the selected pod through the owning workflow and obtain a fresh populated export using Task-Level Export. |
| PARENT_MISSING, PARENT_AMBIGUOUS, PARENT_INELIGIBLE, CODE_MISSING or IDENTITY_AMBIGUOUS | Distinguish zero, multiple and ineligible results using the complete source. A missing native parent row leaves saved state unassessed. | For a header-only create, acquire the declared Apps Common snapshot. Otherwise verify the delivered setup or resolve ambiguous data through the environment owner. |
| LOOKUP_SNAPSHOT_UNVERIFIED | Stop before preview when the independently acquired lookup cannot confirm the exact parent, complete code inventory or freshness. | Use the approved profile on the same pod. Reconcile denied, ambiguous or incomplete reads through Apps Common Lookups. |
| CODE_PROTECTED or OWNERSHIP_UNVERIFIED | Preserve proven delivered rows and stop where customer ownership remains unverified. | Request a different code or have the implementation owner corroborate ownership. |
| CREATE_CONFLICT | Show the existing code, saved business values, and requested versus saved differences. Prepare no partial archive. | Ask whether to request an explicit update when customer ownership is corroborated. Wait for the user's decision before refreshing the baseline and validating that update separately. For a protected or unverified code, report the ownership blocker. |
| DUPLICATE_MEANING or BASELINE_STALE | Report conflicting requested or saved values. Prepare no partial archive. | Use unique input or refresh saved state and explicitly review the supported change. |
| SAVED_DATE_UNVERIFIED or INTERVAL_INVALID | Block a date update if a saved endpoint cannot be verified or the resulting End Date precedes Start Date. | Confirm the saved date format or correct the proposed endpoint so the resulting interval is valid. |
| FSM reports Display Sequence precision | Report the native diagnostic and independently check which rows were saved. | Correct the rejected value and obtain approval of a newly prepared candidate for remaining work. |
| Unsupported change | Keep the affected write outside the eligible load scope. | Correct the request using the supported operation and fields. |
| Failed or uncertain import | Preserve the original request ID and known status, log and affected rows. A completed process alone leaves verification pending. | Use Data Loader's status and diagnostics workflow and a fresh export. Rebuild and reauthorize only remaining changes after reconciliation. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJF.PNT.RETURN_ISSUES | terminal | 50 | terminal | none | none | stop | Return blockers, held inputs and evidence gaps with owners and next actions |
| PJF.PNT.READY | terminal | 51 | terminal | none | PJF.PNT.DESIGN | stop | Return a candidate eligible for Data Loader preflight. Retain exact artifact and validated task evidence |
| PJF.PNT.REVIEWED | terminal | 52 | terminal | none | PJF.PNT.DESIGN | stop | Return saved codes and evidence limits without a package |
| PJF.PNT.MATCHED | terminal | 53 | terminal | none | PJF.PNT.DESIGN | stop | Return ALREADY_MATCHES and perform no load. For a create request, show the verified saved business values for each matching code |

## Local artifact recovery

| Situation | What Happens | Next Action |
|---|---|---|
| ARTIFACT_PATH or ARTIFACT_FAILURE | Report the file-access issue and stop before loader preview. | Correct the workspace path or permissions using the local preparation requirements in SKILL.md. Use a new output path if candidate creation failed. |
