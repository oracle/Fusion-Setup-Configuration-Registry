# Manage Additional Intercompany Balancing and Clearing Options: errors and handoff

## Error Situations

| Situation | What Should Happen |
|---|---|
| Invalid CSV, option, dates or segments | Classify input validation; report affected source records and fields; continue with valid creates when record boundaries and shared prerequisites are verified |
| Wrong task or incompatible package | Classify catalog mismatch; obtain correct selected-target package |
| Missing or ambiguous target mapping | Classify input validation; show missing reference category and safe lookup/native-input next action |
| Unauthorized client or insufficient privileges | Classify auth/authz or approval blocker; use existing workflow recovery only |
| Failed or timed-out import | Classify process failed or process timeout; retain ProcessId, status, logs, elapsed wait and last stage. Native warning/skip is not full success. No blind resubmission |
| Transport, API or artifact failure | Classify transport/environment, Fusion API or artifact persistence; preserve completed stages and sanitized evidence |
| Readiness passed | Return ready for Data Loader preview, not imported. core.data-loader owns approval; do not add a second approval gate |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ICBO.READINESS_GATE | step | 60 | execution_gate | ready->ICBO.HANDOFF;blocked->ICBO.ERROR | ICBO.ENFORCE_DESIGN | stop | All applicable runtime evidence passed; exact package bound to selected target; mutation still pending Data Loader approval |
| ICBO.HANDOFF | terminal | 90 | terminal | none | ICBO.READINESS_GATE | stop | Hand off to core.data-loader authoritative preview and approval; no import claimed |
| ICBO.ERROR | step | 100 | error_handler | reported->ICBO.RETURN_ISSUES | none | stop | Classify failure and safe resume stage |
| ICBO.RETURN_ISSUES | terminal | 110 | terminal | none | none | stop | Return blockers and one safe next action |
