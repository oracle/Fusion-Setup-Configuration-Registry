# Library Goal scope resolution

The [shared lookup/reference contract](library-goal-reference-resolution.md)
extends this Business Unit procedure to Department, Legal Employer, Job Family,
Job and Position LOVs for both variants and all three transports. Its shared
resolver is the mandatory execution adapter.

## Business Unit procedure

This shared procedure applies identically to Performance and Development
Library Goals. It is a declared `dependency_read` for associating an existing
Business Unit with a Library Goal. It does not maintain Business Units and does
not require a separate GHR setup-mutation provider. It takes precedence over
the generic GHR-provider row in dependent-setup-routing.md for this exact read.

## Owning workflow

1. Require an allowed current Library Goal task control, configured environment,
   confirmed Business Unit name, and read privileges. Use Core authentication
   and REST; renew Oracle SSO through the existing Chrome handoff when required.
2. Resolve the current HCM resource root through the owning Library Goal
   reference/metadata workflow. Through Core REST, GET the current
   `hcmBusinessUnitsLOV/describe`. Confirm the advertised GET operation, identity
   and display-name fields, supported query/finder inputs and pagination.
   Do not copy a captured tenant URL, revision, filter, field alias or ID.
3. GET `hcmBusinessUnitsLOV` through Core using that current contract. Use its
   supported name query/finder and retrieve all pages. Search results are
   candidates; require exactly one returned exact-name match locally. Keep any
   advertised effective/availability filters required by the current LOV.
4. Call `scripts/library_goal_scope.py:resolve_business_unit` with the confirmed
   name, complete pages, current environment, metadata-advertised name/ID fields
   and fresh evidence (`source`, `environment`, actual `verifiedAt`,
   `resource: hcmBusinessUnitsLOV`). Do not renew evidence timestamps locally.
   Zero/multiple matches, wrong environment, stale evidence, incomplete pages,
   invalid IDs or unavailable live metadata block this lookup with its specific
   reason. Missing generic GHR skill discovery is not a blocker for this read.
5. Put the returned numeric `BusinessUnitId` in the canonical goal row and its
   `evidence` in `resolvedReferences[GoalName][BusinessUnitId]`. Pass these to the
   normal native Library Goal resolver. Its current catalog maps BusinessUnitId
   to `ContentItem.ItemNumber1`, validates the full native template and binds
   value evidence. Never put the display name or a business-unit code in that
   numeric field. Keep `Visible=ALL`; scope and role audience are independent.
6. Before Core approval, repeat the declared lookup and validate the same
   captured business intent, resolved ID and current mapping. After loading,
   verify stored BusinessUnitId along with all approved goal fields. Neither
   successful lookup nor source generation marks the runbook task complete.

Business Unit creation/update/deletion still routes to its owning setup skill.
Other scope and conditional assignment reads use the explicitly declared
shared lookup/reference contract; dependency maintenance remains owner-routed.

## Resume checklist

Before a load preview confirm: exact task/plan binding; completed predecessor
owner evidence; current authentication; business input and scoped LOV evidence;
native-first capability decision; duplicate checks; full template and field
mapping; persisted identity-finalization stages when IDs are omitted; Core
captured-row validation and unchanged approval rendering. Report the failed
check precisely, rather than switching provider or asking for already confirmed
business input. Keep load initiation, successful import, identity verification,
activation and task completion as separate states.
