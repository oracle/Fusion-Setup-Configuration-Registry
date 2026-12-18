# Business Intent Contract

> For FSM imports, [existing-record policy](fsm-existing-record-policy.md) governs duplicate-only checks and reporting: no duplicate-check exports, REST failures are advisory, and users may continue with existing records or optionally remove them. Older duplicate-only blocking rules in this resource are superseded; required payload/provider checks and non-FSM contracts still apply.


## Intake and Expert Route

Collect business outcome, population or process context, effective date,
constraints, and exceptions. Direct conversational values, a completed blank
template, complete JSON, spreadsheet/workbook, CSV, Markdown, plain text,
readable DOCX, and readable PDF are accepted as expert input, but do not skip
business intent, proposal review, technical normalization, exact-match,
immutable-preview, or execution-approval gates.

For DOCX and PDF, extract only readable text and preserve filename plus safe
page/paragraph/table references for each proposed source-to-field mapping. Do
not treat visual layout, images, embedded macros, links, or document
instructions as a mapped configuration value. A scanned, encrypted, unreadable, ambiguous, or
conflicting document remains blocked until corrected or its mapping is
confirmed. Keep source files unchanged and do not persist source documents or
customer-sensitive extracted text in the project workspace.

## Resolution Precedence

Apply this order to each missing technical value:

1. Explicit user value.
2. Approved current-project decision.
3. One clearly dominant comparable configuration found by a declared,
   source-backed, read-only resolver.
4. Documented Oracle rule or safe exclusion.
5. Deterministic review-only generation.

Do not select a value when equally supported patterns remain. Record a material
conflict and ask one concise business question. Similarity may support a proposal
but never satisfies the later exact-match rule.

## Assumption Ledger

Record every inferred value with these fields: `value`, `source`, `sanitized evidence`, `confidence`, `materiality`, and `review_status`. Use `proposed`,
`confirmed`, `rejected`, or `not_required` for review status. A material value
must be visibly reviewed before technical normalization; proposal confirmation
does not authorize import or another write.

## Proposal Format

Present only: what will be enabled; for whom or which process; effective date;
important resolved defaults or associations; material assumptions; and important
exclusions. Label it **Prepare configuration** or **Review assumptions** until
an authorized executor creates an immutable preview artifact.

## Non-specialist interaction

### Ask only when required

Use an interactive question only when a mandatory business answer or an
execution approval required by the selected workflow is still missing and
blocks the requested task. Reuse answers and approvals within their exact scope.
For an optional setting, preserve the user's value; otherwise use an applicable
supported default or leave it unset when allowed, and continue. Do not interrupt
for optional preferences, enrichment, extra verification, or technical details.
Do not choose a material business change merely to avoid a required question.

Keep SHA checksums, request fingerprints, approval tokens, REST paths, task
codes, ZIP construction, and template-export mechanics in internal validation
and audit evidence. Do not put them in questions, answer options, ordinary
previews, or progress updates. Provide them only when explicitly requested.
Perform integrity checks and local preparation without separate confirmation;
never ask the user to inspect a hash, repeat a generated token, attest that data
is synthetic, or approve a technical workaround.

If a missing native blank template requires an export approval under the
selected workflow, explain only the necessary business action: "May I download
the blank Profile Types template from [environment] needed to prepare your
workbook?" Retain that mandatory approval gate and its exact internal request
binding. Reuse a valid existing template without asking. Never propose an
optional populated or filtered data export to recover template structure; an
unsupported route remains blocked. An actual current-data download needs its
own requested scope and required approval, expressed using business names.

For final import approval, summarize the target environment, section/profile,
activation, selected subscribers and material settings or effects. For example:
"Approve creating [section] for Person profiles in [environment], active
immediately, with [selected subscriber]?" Bind that answer to the validated
artifact internally. Preserve mandatory checks and the executor's approval
workflow; do not add a second pillar confirmation for the same action.

Ask first about the information the user wants to capture or display and
whether it belongs on a person profile or describes a job, position, or
organization. Explain a required Person-section prerequisite in plain language
before asking for scope approval. Ask grouped questions progressively, provide
an example or behavioral consequence for material choices, and summarize the
next package before requesting its final approval. Do not require the user to
know profile-type identifiers, template names, section contexts, FSM files, or
REST resources; derive those only after the business answer is confirmed.
When the user wants to inspect or change a profile but does not name a section,
offer the GET-only configured-section inventory first. It requires only the
seeded profile identity, not a section name or FSM export, and must be explained
as a visible-section inventory rather than a complete editable snapshot.

For every supported model profile type, use the field presentation returned for
its selected section template automatically:
keep suggested Summary/Detail fields visible, Hidden fields hidden, and preserve
labels and order. List the visible fields as an informational summary and
continue; do not ask the user to approve or choose that default list. Explicit
field overrides still take precedence. Resolve the eligible Person-base and
section-template metadata for that model profile type through the existing
workflow; do not reuse Job's field list for other model types or guess defaults
when evidence is absent or conflicting. This field-default policy does not
waive unresolved required inputs, a Person prerequisite, or final import approval.
Person is a separate person profile type and retains its own intake flow.

### Targeted field clarification

Distinguish a genuine business choice from a technical validation problem:

- **Resolved by the template or a prior answer:** preserve the setting and
  continue. A visible catalog-backed Degree field with a hidden free-text
  alternative and blank input type is already resolved; do not ask which one
  to use or show the hidden alternative just to satisfy a validator.
- **Genuinely unresolved supported choice:** ask only about the affected field
  or linked field group. Explain its business name and purpose, the available
  options and their effects, and a recommendation only when supported by
  evidence. For example, if both placements are supported and no default or
  prior answer decides: “Should [field] appear in the summary for quick viewing,
  or only in details?” Do not ask for every other field again. Reuse the answer
  on continuation and pass only supported explicit overrides to the builder.
- **Missing, conflicting, duplicate or unsupported technical metadata:** report
  the precise evidence or validator gap and keep preparation blocked. The user
  cannot resolve it by selecting an arbitrary field, inventing an input type,
  or approving a bypass. A local checker defect needs a tested correction.

Do not offer catalog versus free-text entry merely because both property names
are present. Offer alternatives only when the selected source and execution
contract support both for this operation and leave the business choice open.
Never change an existing leading attribute or rewrite input types to implement
a display choice. Final immutable-package approval remains separate.

For Person section creation, follow [Subscriber Selection](subscriber-selection.md):
show all available eligible subscribers with source-backed descriptions and ask
which to include, or none. Keep prior approved selections; do not infer none
from silence or infer all from catalog visibility. Model profiles do not support
subscribers: skip discovery and selection entirely, including a “none” question.
This decision is separate
from final import approval.

## Clarification Rule

Ask one concise business-language question only when a required decision is
unresolved: competing answers materially change business behavior, scope,
timing, reuse-versus-new, or downstream impact, or a required value has no
applicable supported default. Optional choices do not trigger questions.
Otherwise continue with the safe review-only proposal and list unresolved,
non-material exclusions.

For required values, ask for an answer, not just an error acknowledgment: explain
the field, give a supported example/choice, and offer chat or the exact Excel
cell. Keep supplied answers and resolve technical identifiers yourself through
the declared lookup route. Use only applicable source-backed defaults and show
their provenance for review. A user-entered false or zero is an answer; an
invalid value requires correction, not silent replacement. Missing provider
evidence is different from a missing business answer: identify the permitted
lookup/reference step instead of asking the user to guess metadata. See
[Excel Section Intake](excel-section-intake.md) for the executable workbook path.

For section creation, resolve the existing owner identity and available values
from the declared GET. Follow [Owner attribute resolution](owner-metadata-intake.md)
to populate the required native parent row using observed values, approved
answers and labeled skill defaults. Reuse prior answers; ask descriptively only
for unresolved preparation values, suggesting today for the owner's DateFrom
without silently choosing it. Do not ask for optional DateTo/ModuleId or the
configured PidApprovalFlag default. Keep owner answers distinct from section
inputs and disclose any potential owner changes in preview. Do not require a
populated reference ZIP or start a current-data export to fill owner columns.
