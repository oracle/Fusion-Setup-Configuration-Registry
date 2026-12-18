# Assistance Listing Number Results and Issues

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| ALN.MISSING_INPUT | Required Number, language, title or business choice is absent | Name the field and original row. Ask only for the missing choice |
| ALN.DUPLICATE_INPUT | A parent or Number and Language key repeats | Report the exact identity and all original rows. Hold the affected package |
| ALN.INVALID_INPUT | Values, dates, references or explicit intents are invalid or conflict | Identify the affected fields and original rows and resolve the business intent |
| ALN.CONTEXT_UNVERIFIED | Project, environment, task, import Run Book or owner destination evidence is unavailable or inconsistent | The implementation owner restores the correct binding |
| ALN.LOOKUP_UNAVAILABLE | Export evidence is unreadable or the owning workflow failed | Restore the declared export/read path and leave dependent checks unassessed |
| ALN.LOOKUP_INCOMPLETE | Baseline scope or completeness cannot be established | Obtain a complete authorized result before classifying absence |
| ALN.REFERENCE_AMBIGUOUS | An exact listing or parent and language identity yields conflicting matches | Resolve the exact identity using the authoritative artifact. Ask for a business discriminator only if needed |
| ALN.CONTRACT_MISMATCH | Task, environment, artifact, required header or relationship differs from the native contract | Acquire the correct evidence or correct the native source and rerun validation |
| ALN.PRESERVATION_UNVERIFIED | Baseline comparison or independent readback cannot verify intended and retained values | Record the affected fields or languages and reconcile through the owning workflow |
| ALN.SCOPE_UNQUALIFIED | The supplied layout, language behavior or requested change is outside verified scope | Explain the unsupported operation and route it for qualification |

## Error Situations

| Situation | What Should Happen |
|---|---|
| Independent findings | Report the established issues with code, fields, original rows, owner and next action. Mark dependent checks unassessed |
| Business-input validation fails | Return the missing or conflicting fields and all affected original rows before assembly. Keep the whole batch on hold |
| Import Run Book unavailable | Return ALN.CONTEXT_UNVERIFIED with the prepared source and validation evidence, when available. Native FSM CSV preflight requires an active Run Book bound to the selected project, environment and task |
| Preflight identifies a different load type | Return ALN.CONTRACT_MISMATCH and hold the package. The qualified import is the full-header native FSM CSV ZIP associated with this task |
| Native failure, timeout, or uncertain completion | Retain the owning workflow's request diagnostics and any verified saved effects. Reconcile the existing request through Data Loader |
| Saved values differ | Report exact affected fields and languages, account for any Fusion-generated language rows and preserve the independent verification evidence |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ALN.HANDOFF | decision | 60 | execution_gate | ready->ALN.READY;issues->ALN.ISSUES | ALN.DESIGN | stop | Require the owning preflight to classify the immutable ZIP as FSM Setup. Match the archive, active Run Book, project, environment and task to the validated scope. Return results to Task Hook for preview. |
| ALN.READY | terminal | 70 | terminal | none | ALN.HANDOFF | stop | Return READY_FOR_DATA_LOADER with validated scope, artifact identity and preservation expectations. |
| ALN.ISSUES | terminal | 80 | terminal | none | none | stop | Return the consolidated issues, owners, and dependent checks that remain unassessed. |
