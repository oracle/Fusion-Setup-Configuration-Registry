# Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Fix scope | Use only PJF_TM_PROJ_MEMBER at SITE/SITE |
| 2 | Require existing state | Preserve the exact readable configured row and definition |
| 3 | Limit changed fields | Set only explicit Y/N ProfileOptionValue through the common provider |
| 4 | Separate validation and mutation | Return a view/no-op or preview-ready handoff; runtime approval precedes the one PATCH |
| 5 | Verify result | Independent exact readback precedes any configured-persistence success claim |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every request | Blocker | resolve_task_manager_profile | Different profile, inactive definition or definition editing requested | Use the fixed delivered profile and value-maintenance scope | No automatic repair |
| Every request | Blocker | resolve_task_manager_profile_levels | Non-Site scope requested, contradictory enabled scopes, or Site not enabled/updatable for set | Preserve Site-only operation; stop an unsupported set | No level changes |
| Every request | Blocker | resolve_task_manager_site_value | Missing, inconsistent or non-Y/N current value | Resolve the baseline; never reset to N to repair it | No automatic creation or clearing |
| Change requested | Blocker |  | Create/upsert, clear, delete, removal, arbitrary attributes, audit input or native import requested | Return unsupported; do not convert removal to No | No |
| Set request | Blocker | resolve_task_manager_profile_capabilities | Site PATCH or ProfileOptionValue mutability not established | Resolve capability before preview | No route fallback |
| Runtime mutation | Blocker | resolve_task_manager_site_value | Missing exact approval, changed approved baseline, unknown earlier write or unavailable no-replay dispatch | Stop; reconcile or prepare a new exact preview | Only a separately approved subsequent update |
| Result communication | Blocker |  | Claiming task-manager assignments, workforce changes, universal import parity or fresh-session effects from configured-state readback | Report only the verified configuration result; use separately authorized consumer tests | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_task_manager_profile | Every request | Fixed profile identity and active definition | ora_reference_lookups.md |
| resolve_task_manager_profile_levels | Every request; mutability checks on set | Actual Site and other level flags | ora_reference_lookups.md |
| resolve_task_manager_site_value | Every request, pre-submit refresh and verification | Exact stored Y/N baseline and readback | ora_reference_lookups.md |
| resolve_task_manager_profile_capabilities | Set request | Advertised Site PATCH and writable value attribute | ora_reference_lookups.md |

No additional task-specific advisory practice is imposed. A pre-submit read is
not a lock; use a controlled administrator window. Next-sign-in application
behavior is separate from stored Site configuration.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFTM.ENFORCE_DESIGN | decision | 9 | design_enforcement | pass->PJFTM.CLASSIFY_REQUEST;blocked->PJFTM.HANDLE_ERROR | PJFTM.APPLY_DEFAULTS | stop | Enforce bounded Site-value policy before view/no-op/preview classification |
