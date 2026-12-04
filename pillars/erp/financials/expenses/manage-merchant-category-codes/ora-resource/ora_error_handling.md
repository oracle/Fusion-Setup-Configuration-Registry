# Merchant code errors and submission gate

## Error Situations

| Situation | What Should Happen |
|---|---|
| Input validation or catalog mismatch | Return sheet/cell/identity and correction; no external mutation |
| Auth/authz, transport/environment or Fusion API | Retain a redacted diagnostic and stage; core owns one permitted cached-token recovery; do not bypass TLS, auth or use SQL |
| Process timeout | Report environment, task, ProcessId, last status and elapsed wait; stop and use the shared same-process result helper only on a requested next check |
| Artifact persistence | Preserve previous immutable artifacts; use a new versioned path |
| Approval blocker | Keep candidate unsubmitted; only core's current retained preview can be approved |
| Partial or failed import | Retain Request ID, UCM Content ID, errors and available ProcessLog; reconcile actual state before a newly reviewed and approved correction |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Candidate review | Exact prepared ZIP and CSV review links, business changes and preservation gaps |
| Execution | Core Data Loader approval Markdown verbatim; contextual approval applies to that immutable source and preview only |
| Accepted initiation | Core Data Load In Progress report verbatim; acceptance is not configuration success |
| Later status request | Core status/errors report unchanged; successful completion requires fresh export/reference readback and separate verification |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Unsupported field or incomplete evidence | No invented default, assumed COMMON set, guessed lookup, fabricated successful validation or silently discarded setting |
| Approval, cancellation or uncertain result | No automatic resubmit; no persisted approval envelope; no approval replay into a new process |
| Task Hook | No recursive intake/export/reference calls or import. Evaluate captured rows, candidate and retained evidence only |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MCC_GATE | step | 6 | execution_gate | approved->MCC_READY;pending->MCC_WAIT | MCC_DESIGN | stop | Core retained native FSM source and ordered rules passed; present exact core preview and wait for contextual approval |
| MCC_READY | terminal | 7 | terminal | none | MCC_GATE | stop | Submit once through core Data Loader's approved-preflight and Task Hook envelope route; stop on accepted initiation |
| MCC_WAIT | terminal | 8 | terminal | none | MCC_GATE | stop | Keep the immutable artifact and core preview pending; do not invent approval |
