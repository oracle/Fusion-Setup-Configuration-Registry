# Execution gate and failures


The active Run Book and Data Loader own submission and approval. Follow their current contract; a task design preview is not import authorization. Changed inputs require fresh validation and approval.

After failure, timeout or uncertain submission, stop and inspect the original attempt. Do not automatically retry, switch execution routes, claim atomic rollback, or delete created rows.

A completed process alone is not proof of application. Inspect available warnings and logs, then reconcile a fresh exact-task export against the intended values and preserved rows. Translation verification includes text, SourceLang and parent context. Report Fusion outcome, persisted-state verification and Run Book progress separately.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CCB_GATE | step | 50 | execution_gate | success->RETURN_SUCCESS | CCB_DESIGN | stop | true |
| RETURN_SUCCESS | terminal | 60 | terminal | none | CCB_GATE | stop | true |
