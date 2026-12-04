# Manage Lockbox — Results and recovery

## Error Situations

| Situation | What Should Happen |
|---|---|
| Ambiguous or incomplete business request | Ask one focused question with the unresolved record and choices. Retain the answers already supplied. |
| Wrong or stale data, package integrity error or header drift | Record the failing stage, field or member, environment and expected release; obtain replacement exact-task evidence through the routed workflow. |
| Unresolved or inaccessible prerequisite | Report the missing evidence and the precise dependency. A security-filtered lookup cannot prove absence. |
| Qualified contact update | After design confirmation, hand the validated immutable candidate to Core Data Loader. Require its own candidate approval and submit once. |
| Evidence-unresolved field | Capture the named uncertainty and informed decision bound to the exact field, operation and preview. Reject override of deterministic, identity, authority and unsupported-operation blockers. |
| Import fails, times out or has unknown status | Preserve the request identity and sanitized diagnostics. Do not resubmit. Obtain fresh exact-task state to determine partial persistence before reviewing any new candidate. |
| Import reports success | Verify terminal success, zero failed rows and resolved warnings. Reconcile the fresh export against each requested delta and all preserved rows and fields. |
| Verification complete | Report the requested identity and evidence-backed result in the project. Redact bank and customer data from logs and shared artifacts. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LB.GATE | decision | 60 | execution_gate | verified->LB.REVIEWED;update_ready->LB.UPDATE_READY;blocked->LB.HOLD | LB.DESIGN | stop | Return the verification result or route an eligible validated update to governed design and candidate approval. |
| LB.REVIEWED | terminal | 70 | terminal | none | LB.GATE | stop | Exact package inspection or record review is complete |
| LB.UPDATE_READY | terminal | 75 | terminal | none | LB.GATE | stop | Update preflight passed. Hand the exact design to the governing workflow for confirmation, candidate validation, independent approval, single submission and fresh-export reconciliation. |
| LB.CLARIFY | terminal | 80 | terminal | none | none | stop | Ask for missing inputs or evidence and resume at input validation |
| LB.HOLD | terminal | 90 | terminal | none | none | stop | Record the blocker and stop before any mutation |
