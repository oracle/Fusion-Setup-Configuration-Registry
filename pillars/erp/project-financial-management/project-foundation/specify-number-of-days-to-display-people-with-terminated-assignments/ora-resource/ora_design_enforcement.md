# Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Protect scope | Use only PJF_TERMINATED_EMPLOYEE_DAYS at Site level |
| 2 | Protect value | Accept only canonical nonnegative integer days within range |
| 3 | Protect write | Apply selected-route gates; Core Data Loader owns FSM approval after this read-only validation, REST provider owns REST approval |
| 4 | Protect outcome | Require independent Site readback after one delegated update |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every request | Blocker | resolve_terminated_assignment_days_profile | Exact profile identity missing or ambiguous | Resolve target/profile state | Yes |
| Changed-value update | Blocker | resolve_terminated_assignment_days_profile | Definition is inactive or activation state is unresolved | Resolve activation through its owning workflow; do not change the definition here | No |
| Every request | Blocker | resolve_terminated_assignment_site_value | Existing Site item missing, ambiguous or inconsistent with collection | Resolve the existing row; do not create or clear | No |
| Changed-value update | Blocker | resolve_terminated_assignment_profile_levels | Site disabled/non-updatable or enabled non-Site scope contradicts this task's Site-only policy | Resolve capability through its owning workflow; do not alter levels here | No |
| REST update only | Blocker | resolve_terminated_assignment_profile_schema | Existing Site item PATCH or ProfileOptionValue mutability is not advertised | Resolve the REST provider capability gap | No |
| REST update only, before mutation handoff | Blocker |  | Profile Options write authorization unresolved or fresh exact approval absent | Return missing prerequisites; do not submit or label the preview executable | Yes, only through the provider and approval workflow |
| FSM import task-rule validation | Blocker |  | Fresh-export comparison missing, final prepared archive differs from reviewed members, or any change exceeds the single existing Site ProfileOptionValue cell | Reject package; repeat the manifest's preparation workflow; do not substitute mutable original sources during the hook | No |
| FSM import task-rule validation | Blocker |  | Wrong profile/application/SITE keys, extra value rows, changed definition/level/metadata/other companions, or stale export baseline | Reject package; preserve exact exported identities, columns and companion bytes | No |
| FSM import execution only, after task-rule validation | Blocker |  | Data Loader runtime checks fail or final exact-archive preview is not approved | Remain in the defined Data Loader workflow; its final approval is not a task-rule prerequisite | Yes, through Data Loader only |
| Update scope | Blocker |  | Create, delete, clear, Product or User operation requested | Use one existing Site-value update only | No |
| Result communication | Blocker |  | Preview or HTTP acceptance presented as verified update; person searchability or membership claimed | Report configuration only and require independent readback | No |

0 hides the terminated-person option. A positive value only makes it available
in a supporting Project person search; the person using that consumer must
select it. This task does not determine the consuming screen, persona, or transaction result.

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_terminated_assignment_days_profile | Every request and before update | Exact definition and activation facts | ora_reference_lookups.md |
| resolve_terminated_assignment_site_value | Every request, before update and after acceptance | Existing Site identity and baseline or verified persisted value | ora_reference_lookups.md |
| resolve_terminated_assignment_profile_levels | Every request; write policy for changed value only | Complete level evidence and Site flags | ora_reference_lookups.md |
| resolve_terminated_assignment_profile_schema | Every request; PATCH policy for REST update only | Schema-confirmed child/field mapping; REST alone requires advertised update capability | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFTERM.ENFORCE_DESIGN | decision | 9 | design_enforcement | pass->PJFTERM.RETURN_VALIDATED;blocked->PJFTERM.HANDLE_ERROR | PJFTERM.APPLY_DEFAULTS | stop | Return a view/no-op or validate the changed-value preview boundary; never dispatch a write |
