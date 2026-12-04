# Memo line diagnostics and handoff

## Error Situations

| Situation | What Should Happen |
|---|---|
| Failed primary duplicate read | Record the reason. Use the declared FSM data fallback after global target, identity and privilege checks pass |
| Existing, uncertain or conflicting key | Identify the affected set/name and source. Stop the batch before import |
| Unknown import result | Preserve process and request identifiers. Reconcile all parent and child rows before any approved retry |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Input validation or catalog mismatch | Invalid field, missing child, wrong task/ZIP or unsupported field | Report row, field and required correction |
| Auth/authz, transport/environment or Fusion API | Invalid principal/target, rejected or interrupted request | Recheck identity and use only the shared service's permitted one-time cached credential refresh |
| Process timeout or process failed | Export/import fails to reach success within owning workflow's polling window | Record elapsed time, target, task, process ID, last status and next status path. Retrieve ProcessLog when available |
| Artifact persistence or approval blocker | Unsafe destination, changed ZIP, missing immutable preview/approval | Preserve existing evidence, prepare new version and revalidate |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Preview | Environment, memo line set and name, effective dates, defaulted and explicit values, optional rows, duplicate source and immutable candidate |
| Results | Distinguish initiated, completed, verified and partial. Preserve failures per row and all outstanding reconciliation work |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Uncertain outcome or changed candidate | Never replay an import automatically or reuse the old approval |
| Diagnostics | Keep passwords, tokens, full exports and sensitive payloads out of logs. Store redacted diagnostics in the project |


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SML.GATE | decision | 90 | execution_gate | ready->SML.READY;blocked->SML.ERROR | SML.DESIGN | stop | Return complete candidate evidence to the Data Loader Task Hook |
| SML.ERROR | step | 100 | error_handler | handled->SML.ISSUES | none | stop | Preserve the blocking cause and safe resume point |
| SML.ISSUES | terminal | 110 | terminal | none | none | stop | Return issues without submission |
| SML.READY | terminal | 120 | terminal | none | SML.GATE | stop | Return validation evidence for the owning Data Loader preview |
