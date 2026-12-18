# Assignment design enforcement

Source: ../../references/sources.md and the operation contract. These are task-rule checks, not a submission or an execution approval.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Scope | Keep full requested operation/audience and classify gaps |
| 2 | Readiness | Require complete task contract, current identities, native mapping and privileges |
| 3 | Preview | Delegate source capture and the immutable approval boundary to Core |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Any prepared load | Blocking | resolve_assignment_loader_schema | Target, exact registration/template, task mapping, payload shape or current evidence is unqualified | Run record_capture.review_capture on the actual awaiting_task_rules event with the current stage baselines and the ordered outcomes of all task checks. Hold a changed, extra or unverified row | No |
| Any mutation | Blocking |  | No current immutable Core preview and required approval | Use the exact Core session; no write from validation and no source reread after approval | No |
| Unknown executable behavior | Blocking |  | A requested operation still has a canonical incomplete contract | Return the named pending item; source presence and user-selected scope do not supply missing values | No |
| Logical deletion | Blocking |  | Native DELETE or LearningRecordPurgeFlag Y is present | Use MERGE and Deleted status; a purge needs a separately selected workflow | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_assignment_loader_schema | Any load | Current exact native object/section/operation mapping | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LR.ENFORCE_DESIGN | decision | 5 | design_enforcement | passed->LR.CHECK_EXECUTION;blocked->LR.RETURN_ISSUES | LR.APPLY_DEFAULTS | stop | Selected task request; apply only the documented operation and conditional rules |
