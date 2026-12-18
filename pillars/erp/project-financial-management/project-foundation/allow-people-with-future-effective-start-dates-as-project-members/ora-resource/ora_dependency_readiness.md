# Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Active profile | Resolve the exact active profile in the selected target. |
| 2 | Site level | Resolve the SITE definition. |
| 3 | Site baseline | Complete the collection and verify the exact item if present. |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| ACTIVE_PROFILE | Future-dated project member profile | Yes | Every request | Verify | Selected Fusion target | resolve_future_member_profile | Require the exact active profile | Stop with the observed definition issue | Profile identity and definition |
| SITE_LEVEL | Site level metadata | Yes | Every request | Verify | Selected Fusion target | resolve_future_member_levels | Require one SITE level definition | Stop with the observed level issue | Site level baseline |
| SITE_BASELINE | Configured Site value | Yes | Every request | Verify | Selected Fusion target | resolve_future_member_site_collection | Establish a configured row or verified absence | Stop if the baseline cannot be established | Site collection baseline |
| EXISTING_SITE_ITEM | Exact configured Site item | Conditional | Site collection contains one row | Verify | Selected Fusion target | resolve_future_member_site_item | Require agreement with the collection | Stop on a failed or inconsistent item read | Exact saved Site value |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Ready | Required lookups establish a consistent baseline | Continue to classification |
| Blocked | Identity, completeness or consistency cannot be verified | Stop before approval or dispatch |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFFUTURE.CHECK_DEPENDENCIES | step | 6 | resolve_dependency | ready->PJFFUTURE.NORMALIZE_VALUE;blocked->PJFFUTURE.HANDLE_ERROR | PJFFUTURE.READ_SITE_ITEM | stop | Check the completed authoritative reads and require a usable Site baseline |
