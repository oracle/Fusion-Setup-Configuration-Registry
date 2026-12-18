# Manage Calendar Events Dependency Readiness

## Source Basis

- Calendar flow UI and payload, user-provided request
- Manage Calender Events Test Technical Design Document for FSCIR, Confluence page 21472672490, version 3
- Calendar ID Data Loader requirement, user-provided clarification and refreshed live metadata

## Dependency Rules

| Dependency | Mandatory | Applies When | Ready Condition | If Missing or Unresolved | Resolver |
|---|---|---|---|---|---|
| Calendar Event and Calendar feature availability | Yes | Every request before object search or maintenance | Exact prerequisite option verified by the shared profile-option provider; retain whether evidence is effective-user or Site fallback | Stop and request administrator enablement or verification; do not change the option here | verify_calendar_event_feature_enabled |
| Calendar events | Conditional | The user adds events to a calendar | Every selected event resolves uniquely for the calendar context; an already-associated event is retained as existing membership and excluded from additions during update assessment | Stop ambiguous/unavailable selection; never add an event twice | resolve_calendar_events_for_calendar |
| Existing calendar ID | Yes | Updating a calendar or adding events after a calendar create through Data Loader | The Calendar ID is fetched from, and verifies against, the existing or newly created calendar record | Stop before preview and fetch the Calendar ID; do not derive, request it from the user, or replace it | verify_calendar_id_for_update |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MCAL.CHECK_EVENT_DEPENDENCY | step | 150 | resolve_dependency | ready->MCAL.RESOLVE_EVENTS;not_applicable->MCAL.ROUTE_CREATE_CHECK;blocked->MCE.HANDLE_ERROR | MCAL.RESOLVE_EVENT_SELECTOR | stop | Validate selected Calendar event dependencies; no selected events takes not_applicable and still requires a create check |
