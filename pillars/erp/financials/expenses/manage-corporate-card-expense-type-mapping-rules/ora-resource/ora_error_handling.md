# Mapping Rule Error Handling

## Failure Rules

| Situation | What Should Happen |
|---|---|
| Invalid input or lookup | Report all affected cells; retain literal values and request workbook or chat corrections, then revalidate all rows |
| Catalog or package mismatch | Stop with catalog mismatch; retain redacted task/member diagnostics |
| Auth, transport or unavailable reference | Stop dependent workbook/candidate generation and report unavailable; never infer zero matches or use stale options |
| Failed job or partial import | Retrieve the prescribed status and ProcessLog, preserve partial successes and errors; do not retry automatically |
| Polling timeout | Report environment, task, request/process ID, elapsed time and last status; resume only the existing request through the active status workflow |
| Artifact persistence or approval blocker | Stop before submission and preserve safe references; never move exports outside the selected project |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Before mutation | Exact target, operations and immutable candidate through current core.data-loader preview/approval; its own approval workflow is authoritative |
| After initiation | Return the accepted identity immediately when the active core contract requires it; monitor only through its status workflow |
| Completion | Separate process success, fresh-export persisted-state verification and Run Book synchronization; require human task disposition |
| Publication | Ship only portable guidance, code and synthetic test data. Keep environment exports, hostnames, internal links, source locators and raw diagnostics in the untracked project workspace |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CMR.GATE | step | 60 | execution_gate | ready->CMR.READY;blocked->CMR.ISSUES | CMR.DESIGN | stop | Return local preparation results; Run Book and Data Loader own live approval and submission |
| CMR.ISSUES | terminal | 70 | terminal | none | none | stop | Report correction or readiness blockers without mutation |
| CMR.READY | terminal | 80 | terminal | none | CMR.GATE | stop | Return validation results; this terminal is not import authority |
