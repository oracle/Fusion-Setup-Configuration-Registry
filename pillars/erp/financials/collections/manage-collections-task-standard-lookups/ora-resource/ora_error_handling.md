# Handoff and errors

Sources: ../references/lookup-contract.md, ../references/apps-common-workflow.md, ../references/fsm-import-workflow.md and ../references/fsm-package-contract.md.

## Error Handling

| Condition | What Should Happen | Next Action | What Must Be Shown | What Must Not Happen |
|---|---|---|---|---|
| Missing scope, consumer, privilege or complete baseline | Stop with exact evidence gap | Obtain authoritative evidence | Known facts and unresolved requirements | No execution, inferred absence or weakening SECURE |
| Offline checks pass | Handoff for business confirmation and exact Core preview | Follow active workflow approval contract | Complete normalized design and remaining independent checks | No claim of live readiness or authorization |
| API/transport/auth/process/persistence failure | Classify failure and preserve permitted diagnostics | Read actual state before fresh repair proposal | Actual outcome and uncertainty | No automatic mutation retry or transport fallback |
| Verification or cleanup unavailable | Report NOT RUN or CONDITIONAL as appropriate | Obtain readback and exact cleanup approval | Retained data and ownership | No verified PASS or cleanup claim |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TSL_REVIEW_READY | terminal | 6 | terminal | none | TSL_DESIGN | stop | Validation handoff only; never execution approval |
| TSL_RETURN_ISSUES | terminal | 7 | terminal | none | none | stop | Any validation failure |
