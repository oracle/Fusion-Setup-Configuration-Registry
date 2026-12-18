# Additional Satisfaction Event Rule Results and Handoff

Task: Manage Additional Satisfaction Event Rules (ORA_MANAGE_ADDITIONAL_SATISFACTION_EVENT_RULES).

## Error Situations

| Situation | What Should Happen |
|---|---|
| Rule import succeeds but query graph fails | Retain root success and query failure separately. Main FSM AM can commit root before query import. Do not resubmit automatically. Reconcile fresh export before a new decision. SRC-ASE-AMIMPL / SRC-ASE-QB-AMIMPL |
| Duplicate name or priority | Classify input validation or Fusion API diagnostic; preserve VRM_SETUP_IDRULE_NAME_UNIQ / VRM_SETUP_ADDL_SE_RULE_PRIORIT when surfaced; request corrected intent |
| Invalid days or priority | Preserve VRM_DAYS_AFTER_BASIS_DATE_ERR, VRM_DAYS_AFTER_BASIS_DATE_NULL or VRM_ADDL_SE_RULE_PRIORITY_ERR when surfaced; no automatic retry |
| Invalid generated condition query | Preserve FND_CMN_INVALID_ATTRB_API_SERV and source mapping; validation may execute SELECT in Fusion. Stop; repair only under a new reviewed candidate |
| Process timeout or uncertain initiation | Retain original process identity, last status, elapsed time and next-check route; never repeat submission |
| Authentication or authorization | Verify actual target and principal through core auth; use the active core retry policy, never browser or REST bypass |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| MISSING | Business input, readiness, evidence or approval missing | Request exact missing fact |
| UNSUPPORTED | Proven unsupported field or operation | Describe supported task boundary |
| FAILED | Catalog, auth/authz, transport, Fusion API, timeout, process, artifact or approval failure | Persist sanitized failure class and recommended next action |
| ALL_GOOD | Local task validation passed | Handoff to governed Run Book/Data Loader; this signal does not mean Fusion changed |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Before live handoff | Exact task, verified environment/principal, effective intended changes, current evidence gaps and missing core prerequisites |
| Approval | Active core owns immutable preview and candidate-specific approval; any changed material input invalidates approval |
| After execution | Distinguish accepted initiation, final process result, fresh-export persisted-state reconciliation, and Run Book synchronization |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Missing live route or approval | No task-local write client, direct REST, browser import or fallback route |
| Protected data | No credentials, tokens, private keys or customer configuration in tracked skill artifacts |
| Evidence gap | No invented accepted values, defaults, mutation capability or success claim |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ASE_HANDOFF | decision | 60 | execution_gate | ready->ASE_RETURN_READY;missing->ASE_RETURN_ISSUES;failed->ASE_ERROR | ASE_ENFORCE | stop | All task validations passed; check active core prerequisites before preview |
| ASE_ERROR | step | 70 | error_handler | classified->ASE_RETURN_ISSUES | none | stop | A failed declared task gate or prior governed execution needs diagnosis |
| ASE_RETURN_READY | terminal | 80 | terminal | none | ASE_HANDOFF | stop | Task-local checks satisfied; return ALL_GOOD for governed handoff only |
| ASE_RETURN_ISSUES | terminal | 90 | terminal | none | none | stop | Return exact MISSING, UNSUPPORTED or FAILED outcome and safe next action |
