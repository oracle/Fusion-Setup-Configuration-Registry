# Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Verify fixed target and profile | Apply the target, profile and scope checks to the live baseline. |
| 2 | Gate a changed set | Validate write capability after classification and before preview. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every request | Block | resolve_future_member_profile | Conflicting target, profile or scope | Use the intended environment and the Site-level task | No |
| Configured row exists | Block | resolve_future_member_site_item | Inconsistent saved state | Resolve the disagreement before proceeding | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_future_member_profile | Every request | Active profile identity and selected target | ora_reference_lookups.md |
| resolve_future_member_site_item | Configured row exists | Exact Site key and value | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFFUTURE.ENFORCE_DESIGN | step | 8 | design_enforcement | pass->PJFFUTURE.CLASSIFY_REQUEST;blocked->PJFFUTURE.HANDLE_ERROR | PJFFUTURE.NORMALIZE_VALUE | stop | Enforce fixed profile, target, scope and permitted task intent before classification |
