# Assignment error handling

Source: ../../references/sources.md and the operation contract. These are task-rule checks, not a submission or an execution approval.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Input validation or catalog mismatch | Return field/component/task findings, preserve all source rows and stop before preview |
| Auth/authz or transport/environment | Report the failed read and exact next action; never replace live evidence with stale source snapshots |
| Fusion API or process failed | Preserve confirmed partial outcomes, error array and existing receipt; do not replay |
| Process timeout | Report target, operation, TaskCode, job/request ID, last state, elapsed wait and resume-by-ID path |
| Artifact persistence or approval blocker | Report the intended safe artifact path or missing bound approval; no side effects until resolved |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Execution gate | Complete plan, source-capture and task checks passed; exact intended mutation and its owning approval workflow are known; otherwise blocked |
| Outcome | Keep validation, initiation, load, processing and independent business readback separate |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Uncertain earlier mutation | No duplicate load, process or ESS submission |
| Incomplete graph or protected values | No implicit override, fabricated resolver, source reparse or credential/payload persistence |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LR.CHECK_EXECUTION | decision | 6 | execution_gate | ready->LR.READY;blocked->LR.RETURN_ISSUES | LR.ENFORCE_DESIGN | stop | Selected task request; apply only the documented operation and conditional rules |
| LR.READY | terminal | 7 | terminal | none | LR.CHECK_EXECUTION | stop | All applicable task rules passed; ready for Core preview, not submission or business completion |
| LR.RETURN_ISSUES | terminal | 8 | terminal | none | none | stop | Any blocked, unsupported, failed or incomplete condition |
