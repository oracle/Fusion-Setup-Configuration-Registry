# Manage Calendar Events Input Validation

Source: user-provided authoring instruction, 19 October 2026: pass null when explicitly clearing or removing a field value. This changes field-value semantics only; existing operation scope and execution routes remain authoritative.

## Source Basis

- Developer-requested Calendar Event and Calendar update-impact assessment before approval

- Developer request for partial Calendar Event search and exact/close duplicate discovery before Calendar Event or Calendar creation

- Developer-requested read-only Calendar search, listing, and membership comparison, 2026-10-15

- Manage Calender Events Test Technical Design Document for FSCIR, Confluence page 21472672490, version 3
- calendar-events-ui-rest-mapping.md, developer-provided attachment
- Calendar Events payload date-time example, user-provided clarification
- Calendar flow UI and payload, user-provided request
- REST date serialization, user-provided clarification
- Calendar ID Data Loader requirement, user-provided clarification and refreshed live metadata

Source clarification, 2 November 2026: user requests #NULL string encoding for explicit field removal or clearing across Workforce Scheduling Data Loader DAT tasks. Applies to all supported editable fields; existing task-specific restrictions remain binding.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Explicit Event deletion | Explicit request to delete the Event itself and an intended existing event name/code or previously verified identity | Block ambiguous target or confusion with Calendar membership removal | Ask which Event to delete; resolve the saved target. Do not require new dates, category, description or treatment inputs for deletion. | Deleting a Calendar Event, not a Calendar or its membership | resolve_calendar_event_for_delete |
| Explicit event update | Selected existing event and explicit fields to change; distinguish omitted values from intentional clearing | Block update if target or requested change is ambiguous | Request the intended selection/change, then load current state; search/reuse alone is not update intent | Updating an existing Calendar Event | read_calendar_event_update_state |
| Explicit Calendar update | Verified existing Calendar, explicit configuration changes, and membership additions/removals when requested | Block ambiguous target, field clearing, replacement, or removal | Load current state and resolve each requested event; an omitted event list preserves membership. Do not infer a destructive replacement from an empty list. | Updating an existing Calendar or its membership | read_calendar_update_state |
| Calendar Event search | Optional partial event name, description, code, category, dates, and treatment; no criteria required for an explicit list | Clarify ambiguous object or search scope, not create-only fields | Route read-only event search separately from Calendar search and maintenance. For an unverified category meaning, compare against returned Category locally; only a provider-verified CategoryCode may narrow a server query. | Read-only event search or listing | find_calendar_event_candidates |
| Calendar search | Optional name, description, desired events, and search scope; an explicit list request needs no name or dates | Clarify an ambiguous search intent or scope; do not require create-only fields | Accept explicit exact-name/partial-name scope, or broad discovery when full comparison is requested. Derive proposed criteria from the user requirement without treating them as saved values; clarify material ambiguity before lookup. | Read-only Calendar search or listing only | find_calendar_candidates |
| Calendar event identity | Calendar event name, explicit or defaulted category, calendar event code | Block only when a required value remains unresolved after applicable documented defaults | Request only missing nondefaulted values; resolve an omitted category using the documented Public Holiday default | Creating a calendar event | resolve_calendar_event_category |
| Calendar event date range | Start date and end date | Block before preview or write handoff | Supply both dates and validate their order | Creating or updating a calendar event |  |
| Calendar identity | Calendar name and calendar start date | Block before preview or write handoff | Supply both values; derive the DAT-only Calendar ID | Creating a calendar |  |
| Calendar event selection | Explicit or defaulted calendar event type and one or more selected calendar events | Block only unresolved type or missing event selections | Use the documented Event type default when omitted; request only unresolved selections | Adding events on a calendar | resolve_calendar_events_for_calendar |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| A category selection is supplied | Continue only after its selected category resolves to one category code | Use the resolved category code for the request candidate | resolve_calendar_event_category |
| A mutation is requested | Continue only after the separate writable execution contract, target describe evidence, preview, and current approval are present | Hand off validated facts; do not construct or submit a write in this resource layer |  |
| A calendar is requested | Continue only after calendar name and start date pass validation | Route to the Calendar-only workflow |  |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Calendar event name | Require a nonblank value | Creating or updating |  |
| Calendar event code | Require a nonblank value | Creating or updating |  |
| Category | For create, accept an explicit selection or the documented Public Holiday default without prompting; for update, retain the saved category when omitted. Require provider resolution and submit its resolved code rather than its display meaning | Creating or updating | resolve_calendar_event_category |
| Description | Accept as optional | Creating or updating |  |
| All day | Require a boolean value; use the documented default when omitted on create, preserve an explicit false, and retain the saved value when omitted on update | Creating or updating |  |
| Start and end date | Require both values and reject an end that is before the start | Creating or updating |  |
| Date-time serialization | Send each date-time as YYYY-MM-DDTHH:mm:ss without a time-zone suffix. The user may select any start date and any end date, provided the end is not before the start. For an all-day event, send the selected start date at 00:00:00 and the selected end date at 23:59:59; preserve the supplied date-time values without conversion | A request candidate contains dates |  |
| Half day for elapsed work schedules, Working event, Allow shifts | Accept boolean values when supplied; do not infer an undocumented server-side dependency | Creating or updating |  |
| Calendar name | Require a nonblank value | Creating or updating a calendar |  |
| Calendar ID in Data Loader source | Include the CalendarId column in every absenceCalendars DAT parent record. For create, derive one unique numeric DAT-only correlation value of no more than 18 digits and use that same value in every related parent and child record. Do not send it in the REST payload. For update or a follow-on event add, require only the Calendar ID fetched from the created or existing calendar, and retain that exact value in the parent and child records | Creating or updating a calendar through Data Loader | verify_calendar_id_for_update |
| Calendar start date | Require a date-only value in strict YYYY-MM-DD format | Creating or updating a calendar |  |
| Calendar end date | Accept as optional; when supplied, require strict YYYY-MM-DD format | Creating or updating a calendar |  |
| Date-only serialization | Serialize every date-only value, including Calendar Start Date and Calendar End Date when supplied, as strict YYYY-MM-DD in both the Data Loader source and any REST request. Do not use slash-separated dates, locale-specific dates, date-time values, or a time-zone suffix for a date-only value | A request candidate or Data Loader source contains a date-only value |  |
| Calendar description | Accept as optional | Creating or updating a calendar |  |
| Calendar event type | Accept the Calendar-page selection provider value; use the documented default only when omitted | Adding events on a calendar | resolve_calendar_event_selector |
| Calendar event category | Require a selected category only when the selected event type exposes category filtering; use its resolved category code only for filtering the event picker | Adding events by event category | resolve_calendar_event_category_filter |
| Selected calendar events | Require one or more selections for an event-picker add action; allow multiple selections and retain each selected event as a distinct child record | Adding events on a calendar | resolve_calendar_events_for_calendar |
| Explicit clear or remove-value intent | Normalize an explicit request to clear or remove an existing field value to an explicit null (semantic clear) for that named field. Retain the field in the requested change set. For the existing Data Loader DAT route, pass the exact string #NULL as that field's source value so the generated DAT contains #NULL, without quote characters around the marker. Do not pass a language-level null that becomes a blank cell; do not omit the field or replace the clear with empty text, a default, false, zero, or the text null. A blank cell alone is not clear intent. Preserve the distinction between an omitted field, an explicit clear, empty text, an empty selection, false, and zero. | An existing field value is explicitly cleared or removed | |
| Clear marker validation | Treat #NULL as the transport encoding of an explicitly requested clear, not as a date, number, Boolean, lookup value, or ordinary replacement text. Apply required-field, conditional-required, editability, and scope checks to the semantic null before encoding. Use the marker only for explicitly cleared fields; do not insert it into omitted fields, ordinary updates, or record-deletion actions. This DAT encoding does not establish an encoding for another provider or authorize another route. | A Data Loader update explicitly clears a supported field | |
| Required and read-only field clearing | Validate explicit null against the same field's existing required, conditional-required, type, and editability checks. Reject clearing a required or read-only field or an out-of-scope edit; this contract does not make a protected field optional or editable. | An explicit null is requested | |
| Omitted update field | Retain the current value when a field is omitted from the requested update, except for the documented Allow shifts update default when Working Event is explicitly enabled and Allow shifts is omitted; never infer null from omission, a missing readback attribute, or a blank source cell without explicit clear intent. | An existing record is updated | |
| Field clear versus record removal | Treat removal of a field value as null. Treat deletion of a parent, child row, or membership as a distinct operation subject to the task's existing delete and relationship rules; do not encode a record deletion as null. Preserve separately documented empty-selection behavior. | A request uses clear, remove, delete, or an empty selection | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MCAL.ROUTE_SEARCH | decision | 2 | validate_input | search->MCAL.SEARCH_CANDIDATES;event_search->MCE.SEARCH_CANDIDATES;event_delete->MCE.VALIDATE_DELETE_INPUT;maintenance->MCE.VALIDATE_INPUT;invalid->MCE.HANDLE_ERROR | MCE.FEATURE_AVAILABILITY | stop | Read-only Calendar search/list takes search, Event search/list takes event_search, explicit deletion of the Event itself takes event_delete, and creation/update or explicit membership removal takes maintenance. Calendar deletion is not Event deletion and remains unsupported. Each object in a combined creation request must complete its own create-discovery branch before any related write. |
| MCE.VALIDATE_DELETE_INPUT | step | 10 | validate_input | valid->MCE.RESOLVE_DELETE_TARGET;invalid->MCE.HANDLE_ERROR | MCAL.ROUTE_SEARCH | stop | Validate explicit Event deletion intent and target selection only; bypass create/update required fields and defaults |
| MCE.VALIDATE_INPUT | step | 11 | validate_input | valid->MCE.ROUTE_FLOW;invalid->MCE.HANDLE_ERROR | none | stop | Evaluate applicable documented create defaults before flagging missing input; preserve explicit values and omitted update values except the documented Working Event-to-Allow shifts update default; lookup validation, design enforcement, preview, and mutation handoff remain required |
| MCE.ROUTE_FLOW | decision | 15 | evaluate_result | calendar_event->MCE.RESOLVE_CATEGORY;calendar->MCAL.VALIDATE_INPUT;invalid->MCE.HANDLE_ERROR | MCE.VALIDATE_INPUT | stop | A request identifies either Calendar Event maintenance or Calendar maintenance |
| MCAL.VALIDATE_INPUT | step | 110 | validate_input | valid->MCAL.VERIFY_UPDATE_CALENDAR_ID;invalid->MCE.HANDLE_ERROR | MCE.ROUTE_FLOW | stop | Creating or updating a calendar |
