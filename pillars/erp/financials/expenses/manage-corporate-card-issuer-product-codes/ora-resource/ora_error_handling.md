# Product-code failure and approval handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Input validation or catalog mismatch | Return exact sheet/cell/identity and correction. Never truncate, guess a set or silently drop a requested field |
| Auth/authz or transport/environment | Preserve redacted failure class and stage. The core owns permitted token recovery; never bypass TLS or substitute SQL/browser writes |
| Fusion API or partial import | Retain safe process/request references and available ProcessLog through the active core. Verify every requested record and preserved translation group |
| Process timeout | Report environment, task, ProcessId, last status and elapsed wait; stop. Continue the same request only through the selected status workflow |
| Artifact persistence | Preserve the prior artifact; write a new version and report the failed stage |
| Approval blocker or uncertain result | Do not submit/replay/retry. A changed input or lost session needs a fresh core session and approval |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Candidate | Business changes, exact task and target, workbook issues, preservation gaps and validated artifact |
| Execution | Current core Data Loader approval presentation unchanged; contextual approval applies only to its immutable preview |
| Accepted initiation | Return the core initiation result immediately. Acceptance is not verified configuration success |
| Verification | Fresh same-task export plus complete reference readback, row-level results, errors and unresolved differences. No automatic completion from process status |

Do not persist memory-only session inputs, hashes, previews or approval envelopes.
Follow the active Data Loader retention/status contract. Offline authoring
artifacts are not approval or session recovery records. Task Hook evaluates
captured inputs and evidence; it performs no recursive reads or writes.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CPC_GATE | step | 6 | execution_gate | approved->CPC_READY;pending->CPC_WAIT | CPC_DESIGN | stop | Ordered task checks passed; present exact core preview and obtain contextual approval |
| CPC_READY | terminal | 7 | terminal | none | CPC_GATE | stop | Hand off once to the active core Data Loader; this terminal does not itself submit |
| CPC_WAIT | terminal | 8 | terminal | none | CPC_GATE | stop | Leave the candidate unsubmitted while approval is pending |
