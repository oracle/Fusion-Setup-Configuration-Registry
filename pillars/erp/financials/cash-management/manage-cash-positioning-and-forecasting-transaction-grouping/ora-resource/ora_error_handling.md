# Transaction grouping error handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Unsafe output path | Reject existing output files, input/output aliases and symlink destinations before writing. Run Book/Data Loader selects project-contained artifact locations; values in the design never select filesystem destinations. |
| Input/catalog/package/reference failure | Return exact entity/key/field and blocking reason. Produce no partial candidate. |
| Changed baseline or preview | Invalidate candidate and approval; fresh export and a new immutable design are required. |
| Upload/initiation accepted | Do not report success. Follow active Data Loader status workflow using the original accepted identity. |
| Import failed, warning, timeout, lost response or partial rows | Stop. Preserve diagnostics and request fresh export/reconciliation; do not resubmit. Import hook uses partialFailureAllowed=true and can commit successful work. |
| Recovery | Reverse update only after its exact persisted before/after state is established and separately approved. CSV deletion/restoration remains unqualified; UI delete renumbers slots. |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Before governed import | Exact environment/task, immutable candidate and baseline hashes, complete row changes, explicit defaults, unresolved limitations, and active workflow approval requirement. |
| Completion | Terminal process result plus row diagnostics and fresh-export reconciliation; never equate upload with success. |
| Diagnostics | Retain only active core-contract permitted evidence in the project workspace; redact credentials, tokens and private keys. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TG.DONE | terminal | 80 | terminal | none | TG.DESIGN | stop | All applicable validation checks pass; no mutation implied |
| TG.ISSUES | terminal | 90 | terminal | none | none | stop | An applicable task check fails |

## Evidence

- SRC-CS-IMPORT: CubeExtensibilitySetupServiceAMImpl.java; reviewed implementation source, exact revision and link retained in developer evidence. This is not a runtime API.
- SRC-CS-UIAM: CubeDimensionAMImpl.java; reviewed implementation source, exact revision and link retained in developer evidence. This is not a runtime API.
