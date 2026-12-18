# Check-In Template approval preview

Present every Check-In Template preview directly in the generated response using
clear lists or Markdown tables. Choose the format that makes the proposed
configuration or changes easiest to review. Use the exact labels and role/section
context in [UI labels](ui-labels.md). This applies to business-design reviews, standalone samples and each template
in a bulk request. The final live Data Loader approval is different: display
its session Markdown verbatim, including its validation table and approval
question. Do not replace that output with this design-review format.

Do not recreate the UI with text boxes, checkbox or switch symbols, select
indicators, aligned role columns, or a fenced form. UI field order is not a
presentation requirement. Do not generate an HTML preview or separate
presentation file unless the user explicitly requests it. Live preview/approval
state and execution hashes remain in core session memory;
do not generate or retain file-based approval evidence.

Use this business-design review before the final live approval in the
[Check-In workflow](../SKILL.md#pillar-owned-import-gate). It is not load
authorization and does not add another approval gate. Clearly label sample-only
previews as illustrative; demonstrating the format requires no Fusion operation
or approval.

## Prepare the review

- Complete requirement interpretation, reference resolution, prerequisite
  checks, defaulting, dependent resets, archive construction, and validation
  before presenting an approval-ready review. Preparing local data is allowed;
  creating or updating the actual template waits for the required approval.
- For an update, resolve the exact existing template and obtain its current
  configuration through the selected workflow's export/readback route. A
  comparable template or old screenshot is not that record's current state.
- Derive proposed values from the actual validated final data and verified
  native mappings. Combine verified current values with the update semantics
  to establish the resulting configuration. Do not interpret an omitted field
  as empty, false, or unchanged without verifying the import behavior.
- Resolve selections to verified display names, including questionnaires,
  review periods, manager types, and eligibility profiles. Keep technical IDs
  in the bound artifacts unless needed to distinguish names or answer a
  technical question.
- Reconcile the summary after all normalization. Disclose automatic defaults,
  clearing, and dependent resets. Every changed field must appear in the review.

## Response format and coverage

Begin an actual confirmation with **Create** or **Update**, the exact template
**Name**, and the selected target environment. Identify an existing record
unambiguously. State that the values are proposed and have not yet been applied.
Give each template its own summary.

For **Create**, use grouped lists or a **Setting | Proposed value | Notes** table.
Include all settings being created or explicitly defaulted, including false or
blank values where they help the user assess the configuration. Group settings
by purpose, such as general settings, Role actions, questionnaire settings,
Discussion topics, and eligibility. Qualify repeated labels with their exact
role or section. Do not invent fields from UI labels or fill unknowns with false.

For **Update**, prefer a **Setting | Current value | Proposed value | Reason**
table. Include every changed field, association, clearing, and dependent reset.
Summarize relevant unchanged settings separately; a full inventory of unchanged
controls is not required. Explicitly identify added, removed, and retained
eligibility profiles or questionnaire associations when applicable. If the user
asks for the complete configuration, include verified unchanged settings too.

Use ordinary words for values: **Selected / Not selected** for checkbox settings,
**On / Off** for switches, exact text or selection names, unambiguous dates, and
**Blank / No selection** for verified empty values. Use **Not verified** for
unknowns. Preserve literal template and questionnaire names.

Mention disabled, read-only, hidden, or inapplicable settings only when relevant
to the requested changes, a dependency, or understanding the outcome. Describe
availability separately from value: a disabled checkbox can be selected and a
false flag does not establish that the UI disables it. Apply confirmed Template
Type differences from [UI labels](ui-labels.md#template-type-rendering), without
requiring a UI replica. Disclose any changed or reset hidden stored value.
**Cancel**, **Submit**, and **Add Eligibility Profile** are UI actions, not stored
configuration fields to include in the summary.

### Update illustration

This synthetic example shows the response format only; it does not establish
business defaults, current target values, or approval for a live operation.

**Update: Sample Check-In Template** — illustrative values, not applied.

| Setting | Current value | Proposed value | Reason |
|---|---|---|---|
| Discussion topics > Goals > Development goals | Not selected | Selected | Requested change |
| Role actions > Worker > Close check-in | Not selected | Selected | Requested permission |

Relevant unchanged settings: **Template Type** is **Touchpoints**; **Manager
Types** is **All Manager Types**.

## Unknown values and readiness

Resolve unknowns affecting requested changes, required dependencies, or fields
that the import could overwrite before calling the review ready for approval.
Uncertainty about visual editability of an otherwise verified value can remain
disclosed; it does not itself require another approval gate. If only a draft
can be prepared, label it as a draft and explain the blocker rather than asking
for approval of unresolved values or invalid data.

Summarize relevant prerequisites and related work separately, including calendar
readiness, Skills availability, and questionnaire reuse or creation when
applicable. Keep those actions within their existing provider workflows. Infer
from requirements, documented defaults, and declared lookups rather than asking
the user to supply every field; disclose material inferred choices.

## Approval binding

After the business-design review, start the Check-In interactive session.
Evaluate the captured task rules, send preview, and display the returned core
Markdown verbatim. Only a later contextual user approval permits sending approve
with the exact pending previewId on that same live connection. Do not save
preview/approval files or hashes. Customer-specific reviews do not belong in
this reusable reference or tracked repository files.

The approval request must refer to the displayed changes and bound final data.
If requested values, requirements, evidence, or source selection change, cancel
the session, correct the inputs and obtain fresh session validation/approval.
Disk edits alone do not alter the already captured load.
Do not submit an archive that differs from what the user reviewed. A preview
is not a claim that the template has been created, updated, or verified in Fusion.
