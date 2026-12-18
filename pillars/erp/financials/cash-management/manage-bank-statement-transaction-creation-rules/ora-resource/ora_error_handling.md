# BSTC error handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Input, catalog or malformed package | Stop before submission; identify exact field/member/logical row and expected task/header |
| CE_CT_SEARCH_STRING_NULL / CE_BSTCR_LINE_CRITERIA | Report incomplete search pair / missing line criterion; correct only after explicit design review |
| FND_CMN_INVALID_ATTRB_API_SERV | Report exact invalid domain value and owning field; do not guess replacement codes |
| FND_CMN_OBJECT_NAME_EXISTS | Report the declared duplicate-name diagnostic when surfaced; do not infer unreviewed inherited validator internals |
| No/ambiguous reference | Preserve exact failure and pause affected request; no fabricated match or internal ID |
| Auth/authz or TLS/network failure | Use the active owning authentication/readiness workflow; no TLS verification bypass or token copying |
| FSM import processing failure | readXML allows partial failure. Preserve process/row diagnostics, fetch fresh exact-task evidence through its route, and reconcile partial persistence before a retry decision |
| Process timeout or lost response | Retain original accepted identity and last known status, report elapsed wait, and use supported status monitoring; do not resubmit |
| Run Book synchronization failure | Keep Fusion execution, persistence verification and Run Book progress separate; do not erase a successful import or label task Completed prematurely |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Input validation / catalog mismatch | Wrong task, field or package | Correct exact design and validate again |
| Auth/authz / transport/environment | Denied or unavailable owning route | Resolve through the owning workflow; no substitute client |
| Fusion API / process failed / process timeout | Rejected, partial or uncertain import | Disclose state and stop before retry |
| Artifact persistence / approval blocker | Missing evidence or changed immutable candidate | Restore evidence and obtain required candidate approval |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Before submission | Exact environment, executor entitlement evidence, RuleName identities, operation, requested changes, baseline, unresolved boundaries, package validation and possible GL creation effect |
| After submission | Original request/process identity, status/log references, changed and unchanged state verification, unresolved rows and one safe next step |
| Completion | Completed only after fresh persistence proof and human completion decision; otherwise In Progress. Not Applicable requires task-specific scope evidence |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Changed candidate or failed/unknown mutation | Never reuse stale approval, replay or retry automatically |
| Sensitive runtime data | Never print or retain credentials, tokens, private keys or protected runtime envelopes contrary to the active contract |
| Missing routed operation | Never substitute direct REST, SQL, browser submission or a task-owned import client |
| Unqualified removal | Never promise FSM delete cleanup or call ActiveFlag update deletion |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BSTC-HANDOFF | step | 60 | execution_gate | prepared->BSTC-PREPARED;blocked->BSTC-ERROR | BSTC-DESIGN | stop | Selected BSTC task;apply only rules relevant to the requested operation and fields |
| BSTC-ERROR | step | 90 | error_handler | stopped->BSTC-STOPPED | none | stop | Selected BSTC task;apply only rules relevant to the requested operation and fields |
| BSTC-PREPARED | terminal | 100 | terminal | none | BSTC-HANDOFF | stop | Selected BSTC task;apply only rules relevant to the requested operation and fields |
| BSTC-STOPPED | terminal | 110 | terminal | none | BSTC-ERROR | stop | Selected BSTC task;apply only rules relevant to the requested operation and fields |

BSTC-PREPARED means package/design preparation is complete for the owning Run Book/Data Loader gate; it does not mean Fusion changed or the implementation task completed. BSTC-STOPPED reports the exact blocker and safe resume stage. Mutations and status monitoring remain owned by the active routed workflow.

## Release scope

Nonblank TrxnSubtypeCode create/update/clearing is excluded from this skill release by explicit developer scope approval. Preserve unrequested blank values. This is not a claim that Oracle Fusion globally lacks subtype support; do not permit an application-validation override for this excluded field. Source: SRC-BSTC-BLANK-SCOPE-V365 (explicit developer release-scope decision).
