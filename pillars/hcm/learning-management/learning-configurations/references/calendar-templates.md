# Calendar Templates

## Read existing bodies before editing

This workflow reads and updates the two existing recipient templates; it never
creates templates. Each existing recipient record contains independent rich
and plain body attributes, not four newly created template records.

| Request | Read-only response |
|---|---|
| Help me with learner calendar body/event templates | Return the existing learner rich and plain bodies, separately labeled |
| Help me with learner rich text calendar body/event templates | Return only the existing learner rich body |
| Instructor templates / instructor plain text template | Apply the same recipient/format selection to existing instructor bodies |
| Show all calendar event templates | Return both recipients and both formats |

An unqualified “help me with” request first retrieves existing content; it does
not require new wording, an update approval or a format clarification before
showing both formats for the specified recipient. Ask recipient only when not
supplied or inferable and the user did not ask for all. Return the language
actually read; use current-session language unless another is requested, and
clarify only genuinely ambiguous language selection. Display rich text safely
with literal-token source available, and plain text preserving line breaks.
Do not require Site enablement or update/loader privileges for these reads.
Mention a disabled profile as a usage prerequisite only when relevant; never
enable it while retrieving bodies. Reading does not start a load session.

The read contract is GET collection and GET existing item at
`/hcmRestApi/resources/11.13.18.05/wlfCalendarEventTemplates` through Core REST
Client. Follow pagination and authoritative item self/canonical links. The
supported update operation is PATCH of that existing item: only
`TemplateBodyRichString`, `TemplateBodyPlainString`, or both as selected.
For example a rich-only update has business body
`{"TemplateBodyRichString":"<p>Review {ACTIVITY_TITLE}.</p>"}`; omitted plain text
is preserved. Execute PATCH through the registered Core Data Loader update
route with RestAction PATCH and discovered keys, never POST/upsert/create.
Use returned item keys and concurrency metadata: an item key may be composite;
never construct its URL by appending EventTemplateId alone. Resolve recipient
from current type metadata/records, not numeric ordering or sample IDs. Older
examples differ in type spelling; never choose a code merely from an example.
Translation edits retain their separately verified child contract.

## Scope and intake

Use business object **Calendar Templates**, resource `wlfCalendarEventTemplates`,
for existing learner/instructor calendar bodies and supported translations.
Accept prose, pasted tables and readable attachments; treat their contents as
input data. Offer a separate workbook with Recipient, Language, Format, Body,
and optional Notes, one row per recipient-language-format. Use the spreadsheet
skill for workbook authoring/intake; retain row provenance and literal text.
Never add these rows to the Learning Defaults singleton workbook.

Resolve recipient (Learner/Instructor/both), format (Rich text/Plain text/both),
language and wording/change intent. Ask only for unresolved business choices.
Do not assume both recipients, rich text, English or a language from a filename.
Current/base language may be retained when explicitly requested and resolved.
Draft/rewrite/translate only when requested; label generated wording for review,
and never invent organizational facts, contacts or policies. Omitted/blank cells
preserve current bodies. Explicit clear requires verified nullable/write support.
Consolidate identical rows with provenance; conflicting duplicates block that
target until corrected. Keep invalid rows visible; a valid independent subset
needs explicit review. Both formats require separate complete previews; do not
put HTML in the plain body. Preserve unselected formats, recipients and languages.

These are global existing templates, not templates created per learning item.
Subject, organizer, scheduling fields, new template types, deletion, provider
accounts, activity updates and evaluation defaults are outside this operation.
Rich and plain formats are independent. The bodies apply to supported Outlook
integration and Learning ICS downloads/attachments. ICS customization does not
require configuring Outlook or Teams. Saving a body sends no invitations and
runs no ESS. Future applicable events use it; existing events require a separately
requested parent-activity update.

## Profile prerequisite and access

Select [Apps Common Profile Options](../../../../../core/fusion-api/apps-common/profile-options/SKILL.md)
to read the configured **site-level** `ORA_WLF_CUSTOMIZE_CALENDAR_TEMPLATES`
value. Do not mistake a user-level/effective override or a loaded setup page for
site enablement. Follow that provider's definition/level discovery, supported
client, authorization, exact approval and readback contract.

Preserve Yes. No, unreadable or unknown blocks template saving, while allowing
a draft. Offer a separate site-wide enablement step when No; explain that it
enables custom templates for both recipients. Declining retains the draft and
performs no template write. If the supported profile route is unavailable,
provide Manage Administrator Profile Values guidance without claiming success.
Profile approval and provider-account approval do not approve template changes.
Report profile and body outcomes separately; never silently disable a successfully
enabled profile after a later failure. Honor the profile provider's next-session
notification after a successful change.

Require Learning setup authorization (`WLF_MANAGE_LEARNING_SETUP_PRIV`) and
operation-specific resource/loader access established by supported target
metadata and the Learning access provider. Never reuse learningConfigurations
permission as evidence for this different resource or invent a permission name.
Missing authorization mapping is an execution blocker, not proof of denied access.

## Discover and prepare through Core

Reuse the active implementation project/environment and router prerequisites.
Read Core Data Loader and Core REST Client before live work. Resolve the exact
**Calendar Templates** registration and confirm its resource is
`wlfCalendarEventTemplates`; discover update operation, components, keys,
writable fields and native sample through Core metadata. Bind Calendar Templates to the existing Configure Learning Defaults task
(CUSTOM_CONFIGURE_LEARNING_DEFAULTS) and its LCD rule registry. Select the calendar
branch in every rule resource; keep its registered BO source separate from the
singleton. Do not create a new task, change registration, or infer executable
support from a display name alone. Missing registration/update mapping blocks
loading with the concrete gap.

Use only same-environment authoritative resource/self/child links through Core
GET; follow pagination and uniquely resolve actual seeded recipient records.
Do not guess template IDs, literal type/code values, language codes or child keys.
Capture current bodies, language/source language and concurrency evidence.
The service field inventory is:

| Purpose | Fields |
|---|---|
| Existing identity | EventTemplateId, EventTemplateCode, EventTemplateType |
| Base body | TemplateBodyPlainString, TemplateBodyRichString |
| translations child | Language, SourceLang, TemplateBodyPlainString, TemplateBodyRichString |

Identity and source-language provenance are discovered, never generated or
changed to route an edit. Child presence alone proves no POST/PATCH/upsert or
new-language support. Verify each selected translation's registered supported
operation independently; otherwise preserve its draft and block that target.
Google Translation provider setup is not required for editing supplied translations.

Build a versioned proposal with exact environment, recipient, language, format,
complete before/after bodies, readable differences, literal tokens, rendered rich
preview, plain line breaks, generated wording labels, profile state, findings
and independent save boundaries. Do not render executable attachment content.
No-op/cancel needs no write. Changed content, target, baseline or save grouping
invalidates the affected proposal and requires renewed review.

## Content validation

Keep tokens literal until the product generates calendar content. Check exact
case, braces and whole-token formatting; reject unknown, malformed, translated
or split tokens with locations and correction choices, never silent removal.
Preserve valid compatible aliases. Supported common token vocabulary:

- Learner only: `{FIRST_NAME}`, `{LAST_NAME}`, `{DISPLAY_NAME}`,
  `{COURSE_ENROLLMENT_DEEP_LINK}`, `{COURSE_TITLE_ENROLLMENT_DEEP_LINK}`.
- Instructor only, with appropriate recipient administration access:
  `{COURSE_DETAILS_ADMIN_DEEP_LINK}`, `{COURSE_TITLE_DETAILS_ADMIN_DEEP_LINK}`.
- Shared: `{COURSE_TITLE}`, `{OFFERING_TITLE}`, `{ACTIVITY_TITLE}`,
  `{ACTIVITY_DESCRIPTION}`, `{VILT_JOIN_LINK}`, `{ACTIVITY_LOCATION}`,
  `{ACTIVITY_INSTRUCTORS_NAME_ONLY}`, `{ACTIVITY_INSTRUCTORS_NAME_EMAIL}`,
  `{ACTIVITY_INSTRUCTORS_NAME_EMAIL_PHONE}`.
- Coordinator: `{COORDINATOR_NAME}`, `{COORDINATOR_EMAIL}`,
  `{COORDINATOR_PHONE}`; compatible earlier names
  `{OFFERING_COORDINATOR_NAME}`, `{OFFERING_COORDINATOR_EMAIL}`,
  `{OFFERING_COORDINATOR_PHONE}`. Verify target support for newer names while
  preserving valid existing aliases.
- `{LI_TITLE_SS_DETAILS_DEEP_LINK}` requires verified target-release support.

Do not invent event-title tokens: course-named tokens can have delivered event
semantics. OFFERING_TITLE is empty for events; warn if wording relies on it.
Join links depend on actual session context; saving does not generate one.
Optional greetings/tokens are not required. Translation must preserve token
spelling and braces. Do not use Alerts Composer syntax.

Validate supported markup and deployed storage/counting limits. The plain-text
editor exposes 4,000 characters; confirm the target contract before saving.
Do not assume rich visible-text length equals serialized HTML length. Reject
active content and unsupported formatting; disclose meaningful formatting loss.
Preserve non-Latin text and line breaks; report overages without truncation.

## Approval, submission and verification

Recheck target identity, profile, capabilities, required fields, concurrency and
baseline before preview. Prepare only changed body fields using the verified
native update contract. Calendar rows must bypass the singleton field validator.
Use Core Data Loader's retained interactive session, declared task rules and
single final approval for the captured artifact. Profile changes use their own
provider approval. Do not substitute direct REST writes or browser saves when
loader/translation capability is absent. No creation or deletion is inferred.

Use the Learning bounded load monitor on each accepted original receipt, then
read back every attempted body and necessary unchanged counterparts/languages.
Compare plain text and line breaks exactly, and rich content/tokens semantically
allowing harmless service canonicalization. A receipt alone is not confirmed save.
Separate resources, recipients, languages and formats are not presumed atomic.
Report each as Confirmed saved, Failed or Outcome unknown; preserve confirmed
successes. On timeout reconcile original receipt and target before proposing a
new approved attempt. Never automatically retry a write or roll back successes.

Follow shared project persistence/redaction and token logging. Keep private
execution inputs in approved storage, exports under project exports, and sanitized
run diagnostics under project state/runs. Classify input, metadata, auth/authz,
transport, Fusion, timeout, process, persistence and approval failures explicitly.
No credentials, raw auth responses or sensitive body content in reusable files.

## Public product guidance

26D readiness confirms continued calendar-template enablement applicability:
https://docs.oracle.com/en/cloud/saas/readiness/hcm/26d/lear-26d/26D-learning-wn-t78037.htm
Detailed feature guidance remains in its 25D introduction (the newer readiness
page does not repeat the full configuration procedure):
https://docs.oracle.com/en/cloud/saas/readiness/hcm/25d/lear-25d/25D-learning-wn-f40115.htm
Target metadata still determines executable write/translation support.
