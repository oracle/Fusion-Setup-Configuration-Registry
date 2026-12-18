# Availability, intent and field handling

## Navigation and supported scope

Recognize these seven optional areas and their legacy aliases: Evaluations;
Comment/Conversations Defaults; Catalog/Assignments and Catalog Defaults; Alerts;
Learner Defaults; Self-Service; Background Processing. No area is mandatory.
Redwood consolidates defaults into Assignments, Cover Art, Conversations,
Notifications, Learner Invite Template and Instructor Invite Template tabs;
Background Processing remains separate. External Providers is outside this skill.
Do not present the seven intents as seven separate Redwood pages.

Each task's fields.json separates API wire metadata from update scope.
Configure Evaluation properties (the exact `evaluation` prefix) are the excluded
configuration family: omit them entirely from generated templates and
reject requested updates, including direct input and older submitted workbooks.
The server-owned `catalogManagerPrerequisiteEvaluationType` is also omitted
from editable templates and rejected on change because PATCH disallows it.
All other cataloged properties are supported editable settings, including those
previously labeled pending, internal, migration-only or excluded for UI placement.
Do not turn missing Redwood placement into a View Only restriction.
Configuration identity remains read-only context, not a setting.

Current metadata, wire types, live lookup codes, numeric ranges and dependent
values still govern valid changes. Use confirmed numeric maxima where available;
otherwise validate positive whole counts without inventing a neighboring limit
or requiring applicability evidence merely to offer the field. Keep actual
reference resolution and authorization checks. Template editability does not
claim that every property has a dedicated UI control.

## Four handling categories

1. Required business choice/reference with no usable baseline/default: ask for
   the missing value; do not invent it.
2. Workload/policy-based recommendation: label its basis and include it for
   acceptance or editing in the single reviewed change set. Never claim a tuning
   suggestion is a delivered default. Generated learner-visible notes also need
   review when requested.
3. Existing valid value or verified applicable product default: preserve the
   baseline. Use a default only where actually missing and required/applicable;
   disclose meaningful defaults together, without per-setting confirmations.
4. Optional: omit initially/preserve on update. Explicit invalid optional input
   needs correction or an explicit omission choice; it cannot be silently dropped.

These categories do not permit Configure Evaluation updates.
## Conversation intent

For an unqualified "Enable social conversations", propose all applicable types,
stages and audiences with the master switch, current/proposed values and automatic
reconciliation effect. This is a proposal, not authorization. List unresolved
legacy video/learning-journey and standalone controls explicitly; do not silently
omit them or claim full completion. Request clarification only for genuinely
ambiguous scoped intent. When types/stages/exclusions/master-only intent are
supplied, honor that scope and preserve everything else. Explicit enablement
means Y without a separate Boolean clarification.

Standalone Event catalog, Event enrollee, Self-Paced Learning catalog and
Self-Paced Learning enrollee are four independent controls needing actual API
bindings. Do not substitute Course or Self-Paced offering flags. No speculative
attribute names are registered by this skill. The master being off makes learner
participation ineffective; warn and include any needed master change in the
reviewed proposal, never silently enable it. Preserve subordinate saved choices
unless the verified product contract requires clearing. For an otherwise
unspecified new community-audience proposal, include Members and Managers;
existing audience broadening must be reviewed.

## Other contracts and validation

Instructor reminder days are whole numbers >=0: zero means same-day; a verified
explicit null disables the interval. Blank spreadsheet cells mean unchanged,
not disablement. Never conflate zero, false, absent, empty and null. Resolve the
reminder switch's actual relationship before offering enablement. Organizer
email must be valid; primary coordinator preference is separate from fallback
email. A settings save does not send messages or edit alert templates.

Legacy learning completion certificates are a retained Assignments concept:
resolve a usable BI Publisher template by Name and show read-only description/
preview. Execution remains blocked until the certificate configuration mapping
is available. Course/Path certificate business rules are not inferred editable
switches. Template authoring belongs elsewhere.

Cover Art uses the uploaded-image library and desktop intake, supporting upload
unassigned, default assignment/reassignment, replacement and eligible deletion.
Deprecated Content Area selection and fabricated learning-item IDs are not an
implementation route. Before any library operation resolve its actual contract,
references, generic fallback, permissions and deletion protections. Explain
cancellation/failure outcomes; preserve referenced/default artwork until verified
replacement. No library write route is declared by the present BO mapping;
report this capability gap rather than invoking direct REST or a browser fallback.

Learner prerequisite enablement uses the current string `YES_NO` wire contract.
Show Yes/No in the dropdown and send Y/N through Data Loader. Do not send JSON
Booleans, numeric flags or the internal DEFERRED/NOT_DEFERRED persistence values.
If a target reports a different wire type, resolve the mismatch before updating
that field; do not silently coerce it or reclassify unrelated fields.

## Proposal and verification

Before the Core approval preview, explain a versioned proposal by requested area:
UI label, current/proposed value, handling category/origin, source row, dependencies,
warnings and save boundary. Retain valid extracted rows from supported readable
attachments when another portion is unreadable. Resolve conflicting duplicate
values rather than last-row-wins. Only an explicitly selected independent subset
may proceed; dependency clusters stay together.

One approved loader root record maps to one sparse PATCH. Any invalid supplied
field must reject that PATCH atomically; do not promise rollback across records
or separate saves. A positive six-field load does not prove atomic rejection.
The negative live acceptance test must use an authorized isolated test target,
an explicitly reviewed invalid field and a fresh baseline, and verify that every
attempted field is unchanged. Never run a deliberate invalid production update.
The local helper rejects an invalid partition before returning any combined delta.

Recheck material baseline/reference/security changes before approval. After load
completion, read every attempted field, required canonicalization and relevant
untouched areas of the singleton; report Confirmed saved, Failed or Outcome unknown
per save boundary. A configuration readback does not certify reconciliation,
notifications, learner changes or job completion. No uncertain update/job retry.
