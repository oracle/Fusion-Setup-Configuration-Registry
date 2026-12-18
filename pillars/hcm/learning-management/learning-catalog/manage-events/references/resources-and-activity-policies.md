# Resource, activity policy and enrollment requirements

Apply these requirements during dialogue, template qualification, preflight and
readback. This is a business contract, not proof that a backend mapping exists.
Retain every supplied selection; unknown mappings block the affected operation.

## LOV dialogue, including optional fields

For Event instruction languages, use
`event_reference_choices.EventReferenceReads(project, properties=...)` and
`instruction_languages`. This declares read-only Describe and collection GET on
`/fscmRestApi/resources/11.13.18.05/naturalLanguagesLOV`, using
`EnabledLanguageFinder`, `orderBy=Name` and `onlyData=true`. The captured previously observed target
Event `layout.json` languagesSDP binds this service; the layout's custom filter
adds a name search only when search text is supplied. Display only enabled,
complete choices with retained selection numbers; accept multiple language names
or codes and resolve each exactly before upload. These are instruction languages,
independent of the UI locale used for AI generation. Core owns authentication and
transport; never enable a language while listing choices.

For each applicable LOV field, ask: “For [field] ([required/optional]), do you
know the value, or would you like to see the available values?” Use
`event_guided_intake.lov_question` for this prompt. Offer “I know the value”,
“Show available values”, and, only for a genuinely optional field, “Leave
unspecified”. Group a few related prompts to avoid an overwhelming questionnaire.
Do not ask again for a value already supplied; validate it through its owner.
Reassess requiredness when an earlier choice activates a dependency.

If the user knows the value, accept a readable label or supported stable code,
number or ID, then resolve it uniquely. If they want the list (or cannot supply
a value), retrieve it through the current field/resource owner's declared read
route. Display readable labels with stable identifiers where useful. For true
static business choices use the current rule list; for configured LOVs use the
target environment's enabled/effective values. Apply scope/access filters and
event dates. For a large list, ask for a search term and paginate; do not imply
a partial result is the full LOV. Report zero or multiple matches explicitly.

Optional does not mean hidden or silently defaulted: offer the list and an
explicit omission choice. If omitted, disclose any known backend default in
final review. Never substitute a default for an invalid supplied value. A newly
required dependent field cannot remain skipped. Keep earlier answers on lookup
or validation failure. Do not expose technical enum codes as the only labels.

If the lookup or mutation mapping is unsupported, state which capability is
blocked. The user knowing a code does not qualify a backend mapping. Preserve
the selection for resolution; do not invent LOV values or silently drop it.
This applies to visibility, delivery/meeting choices, completion rules, attendance
units/processing/outcomes, joining rules, and all other applicable optional LOVs.
Classrooms, instructors, providers, suppliers and groups use owner-backed resource
search with the same dialogue pattern, not a static fabricated dropdown.

Before proposing execution explain support separately: implemented and live
verified; implemented/offline-tested; or captured but execution blocked. Listing
a value or accepting an answer never proves the corresponding mutation is supported.

## Delivery and resource resolution

- In-person activities resolve to accessible active Learning classrooms, or an
  explicitly supported location model with verified registration. A free-text
  location does not substitute for a classroom identity.
- Webinar/virtual activities use a supported online meeting type and a validated
  joining URL or enabled provider account. Validate all required instructor/provider
  associations, including effective dates. External activities may use supported
  external details URLs; distinguish a details URL from a joining URL.
- Accept exact names or stable numbers/IDs for instructors, classrooms and
  training suppliers where the owning lookup supports them. Resolve through that
  owner before building a loader request; never send a name into a numeric-key
  field. Report zero matches or multiple candidates and retain the user's input.
  Do not select the first match. Confirm access, active/enabled state and coverage
  of the complete event/activity date range.
- Disclose known schedule conflicts and classroom/event capacity mismatches with
  the selected resource and affected dates. Never substitute another resource.
  Keep availability/capacity failures blocking. Undefined is not Available and
  cannot be accepted as a substitute; use the qualified finder time format.

## Activity policy intake and template qualification

When applicable, offer and preserve activity description, expected effort and
unit, completion type/rule, minimum attendance and unit, attendance processing,
learner status for nonattendance and insufficient attendance, attendance
confirmation and breakout rooms. Obtain current field metadata, owner business
rules and configured LOVs; do not invent labels, enum codes, units or defaults.
Resolve conditional requirements together: attendance threshold/unit and completion
rule, provider attendance support, and permitted learner outcomes. A missing
mandatory dependency blocks execution. An invalid optional value requires
correction or explicit removal, never silent omission.

During cache qualification, compare every applicable field above with current
registration/Describe and owner rules. Add supported fields to the reviewed
spec, reader, semantic validator and source mapping together. Preserve unsupported
requests outside the upload with exact field/owner blockers. Do not mark them as
implemented just because the template collects them. Read back persisted policy
values and effects after a successful qualified load.

## Capacity, waitlists and joining rules

Minimum capacity cannot exceed maximum capacity; enabled capacity requires a
positive maximum and nonnegative minimum. A waitlist limit requires waitlisting
and the limit switch enabled, plus a nonnegative configured maximum. An inactive
persisted zero is not an enabled limit; do not treat it as an effective maximum.
Do not carry a positive maximum while either switch is disabled. An update that
disables a switch must reconcile any existing positive maximum rather than leave
contradictory settings. Preserve omitted values when evaluating the merged state.

The rule allowing learners, managers or both to join must resolve to a currently
configured enabled/effective value from the owner lookup. Never infer a wire code
from these display labels. Include this lookup and policy rules in template-cache
fingerprints; revalidate on returned input and before load approval.

## Current implementation boundary

Qualified: in-person creation with exact classroom numbers, active state,
schedule-aware availability and capacity; schedule/timezone checks; basic
capacity/waitlist consistency. Name/ID resolution for all resources, alternate
locations, virtual/provider relationships, external delivery, the full activity
policy set and joining-rule mappings require their respective owner adapters
and live contract qualification. These remain incomplete, not silently supported.
