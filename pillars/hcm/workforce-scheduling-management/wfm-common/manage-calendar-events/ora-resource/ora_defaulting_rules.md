# Manage Calendar Events Defaulting Rules

## Source Basis

- User-requested Calendar Event default-first intake, 2026-10-16: use documented defaults when no explicit value is provided.
- Manage Calender Events Test Technical Design Document for FSCIR, Confluence page 21472672490, version 3
- calendar-events-ui-rest-mapping.md, developer-provided attachment
- Working Event and Allow shifts behavior, user-provided clarification
- Calendar Events payload date-time example, user-provided clarification
- Calendar flow UI and payload, user-provided request
- Calendar ID DAT-only derivation, user-provided clarification

## Intake Default Precedence

For create intake, evaluate documented defaults before treating an omitted field
as missing. Use an applicable default without a separate selection or confirmation
question; preserve every explicit user value, including false. An omitted category
uses Public Holiday (PH) as the candidate for the existing category-provider lookup
before required-field validation rejects it. This candidate is not verified until
the provider resolves one active selectable value. The later defaulting node
retains the verified value and records the applied default.

Ask only when a required value has no applicable default, a default depends on
unresolved context, or provider validation fails. Do not invent a replacement
after a lookup failure. Show actually applied defaults in Defaults Applied and
retain the normal provider-owned load approval. On update, omitted fields retain
saved values, except for the documented Allow shifts update default when Working Event is explicitly enabled and Allow shifts is omitted; other create defaults must not reset them.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| AllDayFlag | true | Creating a calendar event and All Day is not explicitly selected | No; preserve an explicit user-provided boolean |  |
| CategoryCode | PH | Creating a calendar event and no category has been selected | No; use Public Holiday without prompting when omitted, then verify through the category lookup | resolve_calendar_event_category |
| AllowShiftFlag | true | Creating a calendar event with Working Event selected, or updating an event with an explicit request to enable Working Event; Allow shifts has not been explicitly set | No; preserve an explicit user selection, including Not selected |  |
| Calendar event type | Event | Adding calendar events and no type is explicitly selected | No; preserve an explicit user selection | resolve_calendar_event_selector |
| Calendar event category | Public Holiday | The selected Calendar-page event type exposes Event Category and no category is explicitly selected | No; preserve an explicit user selection | resolve_calendar_event_category_filter |
| Calendar ID | A unique numeric DAT-only correlation value of no more than 18 digits | Creating a calendar through Data Loader | No; derive it internally and use the same value in the related parent and child DAT records |  |
| Any explicitly cleared field | No default; retain the explicit null defined in ora_input_validation.md | An update explicitly clears a field value; run existing validation rather than filling it from a current value or a create default | No | |

## Defaulting Boundaries

| Situation | What Must Happen |
|---|---|
| Omitted create value with a documented default | Apply the Standard Defaults row only when its condition holds. Do not ask the user to select or separately confirm that default. Resolve lookup-backed defaults through their named resolver before accepting them; disclose applied business defaults in Defaults Applied and retain provider-owned execution approval. |
| Explicit value, including false, null, or empty text | Do not treat an explicit value as omitted or replace it with a default. Validate it under the input contract; clarify an invalid value or an ambiguous clearing request instead. |
| No documented default or unresolved condition | Do not invent defaults for Working Event, half-day treatment, names, codes, dates, or other unlisted fields. Ask only for unresolved required facts or material treatment ambiguity; leave optional values unspecified when permitted. |
| Existing event update, search, reuse, or deletion | Do not apply create defaults to existing configuration or read-only search criteria. Preserve saved values for omitted update fields, except for the documented Allow shifts update default when Working Event is explicitly enabled and Allow shifts is omitted; reuse and deletion do not authorize configuration changes. |
| All-day event dates | Users may select a multi-day range. Send the selected start date at 00:00:00 and the selected end date at 23:59:59 in YYYY-MM-DDTHH:mm:ss format without a time-zone suffix. Preserve the supplied date-time values without conversion. |
| Working event and Allow shifts | On create or an explicit update enabling Working Event, default omitted Allow shifts to Selected. Apply this even when Working Event is already selected in the saved record. Preserve any explicit Allow shifts value, including Not selected or a clear request subject to validation. An unrelated update with Working Event omitted, or an update disabling Working Event, retains omitted Allow shifts. On update, apply this rule after reading the verified baseline and before impact assessment; include AllowShiftFlag=true in the proposed change set and provider handoff when it changes the saved value. Show an applied default in Defaults Applied and its before/after value in the update impact assessment; retain normal provider approval. If both flags already equal the requested/defaulted values, submit no change unless another field changes. |
| Calendar event category visibility | The Calendar-page Event Category selector is used only when the selected event type exposes category filtering. Its documented default is Public Holiday; do not apply a category filter when that selector is not in use. |
| Calendar ID for create | Derive the value only for DAT parent-child correlation. Keep it private, use it consistently for the calendar and its related events, and do not include it in the REST payload or Complete Summary. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MCE.APPLY_DEFAULTS | step | 30 | apply_default | applied->MCE.ROUTE_CREATE_CHECK;blocked->MCE.HANDLE_ERROR | MCE.RESOLVE_CATEGORY | stop | Retain verified intake defaults and apply only eligible omitted create values without separate questions; preserve explicit values and omitted update fields except the documented Working Event-to-Allow shifts update default applied during update-state construction, record applied defaults, and compare effective defaulted values before creation |
| MCAL.APPLY_DEFAULTS | step | 120 | apply_default | applied->MCAL.RESOLVE_EVENT_SELECTOR;blocked->MCE.HANDLE_ERROR | MCAL.VERIFY_UPDATE_CALENDAR_ID | stop | Creating a calendar or opening its event picker |
