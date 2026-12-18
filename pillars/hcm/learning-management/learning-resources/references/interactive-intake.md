# Interactive Learning Resources intake

Use the shared [editor](../assets/learning-resource-template.html) for suppliers,
classrooms and instructors. The editor is a local draft interface, not a server
client or a replacement for the existing prerequisite/approval gates.

## Conversation and template parity

After the pre-intake Security/DFF checks, offer **Fill the template**, **Guide me
through it in chat**, or the existing Excel options. Honor a mode already chosen.
Keep a single retained draft for both modes; never require re-entry of supplied
values. In chat, ask one missing required business question at a time. Offer all
remaining optional fields together once and persist `optionalOffer`. Do not ask
again for each omitted optional field. A supplied unresolved reference still needs
correction, explicit selection or removal.

Include Related Materials (files or URLs) in that grouped offer for all three
resource types, alongside the other information and the template link. Follow
[attachment intake](related-materials.md#collect-materials-during-resource-intake).
The text-only question pop-up can collect the choice or URLs; ask the user in chat
to attach selected files, never through the pop-up. When using Excel or the offline
editor, collect materials alongside it in chat; do not add technical attachment
columns to the resource workbook. Preserve materials under the owning draft row's
`materials` list, outside `values`, through mode changes and handoffs. Imported
materials remain visible in draft review. Collecting them does not upload them.

For reference fields, offer **List values / search** and **enter an identifier**.
For creation, offer Skip when optional. For updates, offer Keep current;
offer Clear only when the selected maintenance adapter has verified support.
On zero matches, say no accessible match was
returned for this query/account; do not assert the person does not exist. Offer a
different query/identifier or optional removal. On several matches, show names and
distinguishing supported identifiers and ask the user to select. Never infer Terry
means Terry Woods from a prior event. No automatic first-choice selection.

The browser dialogue mirrors this sequence and supports adding/removing rows.
Switching modes preserves values. Switching resource type keeps separate drafts
in the current tab; **save each resource type separately**. Closing the tab without
saving loses unsaved progress. Export/import restores values and resets reference
confirmations. Target changes clear the displayed principal and reference choices.

## Codex pop-up dialogue

For supported updates, follow [current-value display](update-current-values.md).
Include the selected field's verified **Current: ...** in the pop-up question
asking for its replacement. Preserve Keep as the default and retain volunteered
new values. The creation-only HTML editor does not become an update surface.

When guided chat/dialogue is selected, present missing business questions through
`functions.request_user_input_async` when available, rather than asking in ordinary
commentary or a final message. This is the Codex question pop-up; the HTML editor's
dialogue mode is a separate optional surface and does not replace it. Use concise,
self-contained questions, suggested choices for known options, and free text for
names or search terms. Use this tool for intake/preferences, not execution approval.
Wait for the answer before dependent work; do not infer an answer from silence.
If unavailable, explain the limitation and use a concise text question.

Offer List values/search on unresolved reference questions. Run the declared lookup
and return actual choices in the next pop-up (with distinguishing identifiers),
retaining pagination and ambiguity checks. For an optional creation reference offer
Leave blank. An explicit blank clears only the creation draft value and resolution
evidence. During updates, blank input is not a clear instruction: retain the current
value, or clarify an ambiguous answer. Explicit clear intent remains blocked when
its adapter lacks support. Preserve
all other answers and do not ask completed questions again. If intake is complete,
continue validation/preparation without manufacturing another intake question.
Keep the existing exact-artifact execution approval separate and authoritative.

## Readable question layout (all Learning Resources)

Apply this presentation contract to instructors, classrooms and training suppliers
for creation intake and every supported update or related-material operation.
Use it on direct child entry as well as parent-guided intake.

- Present one focused question at a time. Do not combine the full baseline,
  replacement fields, capability restrictions and execution instructions into a
  single question title. Put the full current-values table and relevant limits
  in chat before opening the question.
- Use actual line breaks in the pop-up title: the field/question first, the
  resource name/number and environment on the next line, then a short
  `Current: ...` line for updates, followed by the requested action. Separate
  context and action with a blank line. Do not depend on Markdown tables,
  headings or bold rendering inside the pop-up.
- For a general update, first ask which field or supported related-material
  operation to change using concise suggested options. After selection, ask only
  for that field's replacement with its verified current value in the same
  question. After retaining an answer, offer another change or review; do not
  march through every unchanged field.
- For known actions, use short separate choices such as `Keep current`,
  `Enter replacement`, or `Search / list values`. Keep is the default for a
  replacement question. Free-text input may directly supply the new value.
  Only offer clear/remove when that exact operation is supported. A UI selection
  is never a substitute for exact-artifact execution approval.
- In creation flows, preserve the existing one-time grouped optional-field offer;
  list those options on separate lines instead of repeatedly asking about each
  omitted field. Preserve supplied values and decisions across turns and modes.
- If a current description or label is lengthy, keep it out of the choice labels.
  Show its full verified text in chat and the same current value in a dedicated
  replacement question; never truncate away the value needed for a decision.
- Instructor updates follow [their maintenance extension](instructor-maintenance.md).
  Offer only Training Supplier replacement and verified reactivation; never offer
  person/name changes or other blocked operations. Creation and related-material
  routes retain their own prerequisite and capability gates.

Example layout (synthetic values; substitute verified current data):

```text
What should the classroom title be?
Example Classroom (OLC123) | TEST
Current: Example Classroom

Enter a replacement, or keep the current title.
```

Suggested option: `Keep current`. The user can type a replacement directly.

### Update dialogue by resource

Use only fields supported for this selected record; metadata and foundation checks
still apply. The choices below are capability guidance, not prefilled tenant data.

| Resource | Field choices | Replacement question behavior |
| --- | --- | --- |
| Classroom | Title, Description, Capacity, Contact, Training Supplier and Status | Repeat the selected current value. Capacity accepts a whole number at least the current capacity; unknown prior capacity blocks. Contact/supplier offer search or list values. |
| Training Supplier | Name, Description, Contact and Status | Repeat the current value. Contact offers search or list values. Do not offer clearing: its tested encoding is rejected. |
| Instructor | Training Supplier and Status | Start from existing Active instructors for general updates. Supplier offers search or list Active suppliers. Person/name is read-only. |

All three resources accept explicit Active/Inactive intent, subject to live
validation and [guarded inactivation](resource-inactivation.md). Show current and
proposed status, verified dependencies and preservation scope before the existing
load approval. Unknown dependency impact requires the resource-specific warning and
Fusion validation; known unsupported usage remains blocked. Instructor
reactivation requires ACTIVE employment; inactivation retains person visibility
without requiring ACTIVE employment.

After each retained change, offer Add another change or Review changes. If the
user already asked to review or supplied all changes, proceed to preparation.
Show Current to Proposed for each effective change, identify preserved fields,
and request ordinary affirmative approval once for the exact prepared artifact.
After submission, follow the job through terminal status and independent readback;
report loaded/failed counts and distinguish a failed verification from a failed load.
These instructions govern guided chat. The HTML editor remains creation-only.

## Training Supplier listing and selection

For listing suppliers or selecting a supplier for update/inactivation, use dialogue
by default. If no target is supplied, ask “How would you like to find the Training
Supplier?” with **List Training Suppliers**, **Search by name or number**, and
**Cancel**. A request to list suppliers immediately opens page 1; do not ask the
same routing question again or require an Excel download. Preserve any already
supplied operation, environment, target and proposed changes.

After the existing project, authentication, principal, access and applicable
Set/DFF checks, use the existing GET-only supplier collection provider:
`supplier_maintenance.Services.collection(supplier_search.API, {})` for listing,
or `supplier_search.query` for a supplied selector. It owns complete bounded
paging through `supplier_search.read_pages`; failed or incomplete reads are not
an empty directory. Retain only the permitted directory fields and the complete
result in the approved private runtime, bound to the environment, principal and
observation time. Listing does not require the populated-workbook export or item
snapshots of every supplier; it does not establish update eligibility.

Sort the complete result consistently by supplier title (case-insensitive), then
supplier number. Present **10 suppliers per page**, or the remaining smaller
count on the last page. Use selectable options in the question tool, each showing
the actual **supplier number — name — current status**. Include the environment
and “Page P of N — suppliers A–B of T” in the question. Keep inactive suppliers
visible with their returned status; do not infer status from a name. Distinct
suppliers with the same name remain separate choices.

Offer **Next** only when more records remain, **Previous** after page 1, and
**Search by name or number** and **Cancel**. Next advances by 10 without changing
the selected operation or requiring approval. Keep page ordering and the result
binding stable across navigation. A new search starts at page 1. If the
environment, authenticated principal or directory result changes, refresh the
listing and invalidate old page selections; do not apply a choice to a different
result. Never dump the full directory into a single dialogue or auto-select a
supplier, including a sole search match.

Accept either a displayed option or an exact supplier number typed directly,
including a number from another page. Resolve it uniquely using the existing
supplier selector, then read that item's current values before update intake or
preparation. Ambiguous names require explicit selection; a failed item read
retains the selection and reports that blocker. **Cancel** ends selection without
a load. Selecting a supplier does not approve a change. For inactivation, retain
the selected target and apply [guarded inactivation](resource-inactivation.md);
unknown supplier dependency impact requires the explicit warning and exact load
approval; verified unsupported usage remains a blocker.

Use [the populated workbook workflow](bulk-update-workflow.md) when the user
explicitly requests Excel/export or bulk editing. The dialogue does not replace
its trusted baseline, template delivery, warning, approval or readback gates.

## Inactivation selection for all Learning Resources

Use the same [10-per-page dialogue and navigation](#training-supplier-listing-and-selection)
for Training Supplier, Classroom and Instructor inactivation. This takes precedence
over list-all workbook routing and the general Update Instructor target question.
An explicit Excel/export or bulk-edit request retains the workbook workflow.

If the resource type is missing, ask which Learning Resource to inactivate. For
a known type with no target, offer **List Training Suppliers**, **List Classrooms**
or **List Instructors**, as appropriate, together with **Search by name or number**
and **Cancel**. An explicit list request opens page 1 directly. Retain a supplied
resource number and resolve it directly without asking the user to select again.

After the existing project, login, resource access and applicable Set/DFF gates,
use the existing complete bounded resource collection. For Classrooms and
Instructors, `bulk_update_workflow.bounded_collection(service, API)` reuses the
bounded GET reader with that resource's maintenance `Services` and `API`; it
does not run the populated-workbook export or snapshot every item. Supplier
listing uses its declared provider above. Apply a name search to the returned
resource titles/display names, and an exact number to the existing resource
selector. Do not substitute a person LOV for existing instructor records.

| Resource | Option contents | Selected-item resolution |
| --- | --- | --- |
| Training Supplier | Supplier number, trainingSupplierTitle, trainingSupplierStatus | Existing supplier selector, verified ID/number and item snapshot |
| Classroom | Classroom number, classroomTitle, classroomStatus; returned location when available | Existing classroom selector, verified ID/number and item snapshot |
| Instructor | Instructor number, personDisplayName, instructorStatus; returned person number when available | Existing instructor selector, verified ID/number/personId and item/DFF snapshot |

Present **10 resource choices per page**, with **Next** only when more remain,
**Previous** after the first page, **Search by name or number**, and **Cancel**.
Show the environment and page/range/total, retain stable ordering and the bound
directory across navigation, and invalidate choices after a context/result change.
Keep returned inactive records visible and label status explicitly; selecting
an already-inactive record with no other changes produces **No changes needed**.
The Active-only instructor `browse` route is not the all-status inactivation
directory. Inactivation retains person visibility without requiring ACTIVE
employment; reactivation still requires an ACTIVE worker assignment.

After an explicit selection, refresh that resource's item, current status and
required visibility before [guarded inactivation](resource-inactivation.md).
Missing item/Set/person access retains the target and pending intent with a
specific blocker. Unknown dependency impact for any of the three resources
requires the explicit resource-specific unverified-impact warning and exact load
approval. Verified unsupported usage still blocks. Do not ask for unrelated field changes
or optional VILT modifications during status-only inactivation. Selection and
page navigation never approve a load: retain the live capability/dependency
assessment, explicit impact warning, exact Core approval, single submission and
status/preservation readback for every resource.

## Instructor update selection

For Instructor updates, first use the [Active instructor directory](instructor-maintenance.md#active-instructor-directory-default-update-selection).
Explicit inactivation instead follows [the all-resource inactivation dialogue](#inactivation-selection-for-all-learning-resources).
Show actual Active instructor records, up to 10 choices, with name, instructor
number, person number and current supplier when available. A name query filters
this directory; it does not start a workersLov person picker. Offer Next 10 only
when returned, keep its query/nextOffset, and reset paging on a refined query.
Require an explicit version-bound instructor selection before current-value
replacement questions. Then verify that instructor's exact linked person.
Exact instructor-number entry and explicit reactivation retain their direct
existing-target route; no match never offers automatic creation.

## Generate a per-run editor

```bash
python scripts/resource_intake.py render --input retained-draft.json --output resource-intake.html
```

Optional `--conditional-fields` uses the existing template contract: a canonical
`resource` and `fields` with keys, labels, target attributes, types, resolvers and
`requiredWhenApplicable`. Supply only fields supported by fresh tenant evidence;
instructor conditional Set/DFF inputs are labelled mapping pending and cannot authorize a load. Re-render after
configuration changes. A standalone preview is explicitly unvalidated and cannot
be reported as a passed Security/DFF or template-delivery gate.

Draft shape:

```json
{
  "schemaVersion": "1.0",
  "operation": "create",
  "resourceType": "supplier",
  "context": {"environment": "FAAS4", "principal": ""},
  "optionalOffer": "pending",
  "rows": [{"id": "row-1", "values": {"supplierName": "User supplied name"}, "references": {}}]
}
```

Never put credentials in this artifact. Context strings are not authentication.
Person/reference selections remain business input, even when labelled selected.

## Live List values bridge

The local editor cannot access Fusion. **List values** prepares a structured chat
request containing resource, row, field, resolver, query and context. The user can
copy it into chat. The assistant executes the declared resolver from the selected
task's `ora-resource/ora_reference_lookups.md` only after existing prerequisites
permit it. Preserve errors as errors, never empty results. For contacts, use `scripts/contact_search.py` with the selected environment,
origin, properties and token cache. It searches free text across DisplayName,
PersonNumber and WorkEmailAddress, quoting finder literals so punctuation cannot
introduce finder variables. Use `--offset 0` initially and display up to 10
matches in server relevance order; never call the old bare SearchTerms finder.
Do not interpret fuzzy server matches as exact-name identity proof.

In chat, show names and person numbers (email when useful) in a table, then offer
selection, **Next 10** only when `hasMore=true`, another search and optional
**Leave Contact blank**. A Next answer calls the same query using `nextOffset`;
never treat it as a selected person. A new string resets the offset to zero.
No implicit first selection, full-roster scan, or automatic page aggregation.
Explicit PersonId resolution remains a fresh row-specific lookup, separate from
this text search. Errors remain errors, never an empty match list.

The HTML **Next 10** button prepares the same offset-bound assistant request;
the offline editor never calls Fusion. Import each returned page with its offset,
pageSize and nextOffset, preserving account, environment, resource and row binding.

Return a small JSON file for **Import lookup results**, not invented sample people:

```json
{
  "schemaVersion": "1.0",
  "context": {"environment": "FAAS4", "principal": "verified account"},
  "resourceType": "supplier",
  "results": [{
    "rowId": "row-1", "field": "contact", "query": "user search",
    "observedAt": "actual ISO-8601 timestamp", "evidenceRef": "actual provider artifact reference",
    "offset": 0, "pageSize": 10, "hasMore": false, "nextOffset": null,
    "options": [{"value": "resolved identifier", "label": "returned display name", "detail": "returned distinguishing identifier"}]
  }]
}
```

The editor rejects mismatched context/resource, unknown fields/rows, missing evidence
and results older than one hour or future-dated. It hides explicitly inactive or
inaccessible options. It displays results only for the matching query, requires a
click to select, and invalidates selection when the value changes. These are UX
checks, not proof of provider authenticity. Revalidate all retained choices through
the existing host workflow before execution.

## Handoff to existing execution

```bash
python scripts/resource_intake.py normalize --input retained-draft.json --output intake-handoff.json
```

This returns a **resource-intake-handoff**, not the existing normalized-XLSX schema
and not a loader payload. Its `rows[].values` uses the same business keys and value
conversion as the Excel parser. Feed those values into the existing inline-intake
workflow, retaining the original draft and reference selection evidence alongside
it. The handoff's `relatedMaterials` retains each material list with `rowId` and
`rowNumber`, separate from the parent loader `rows[].values`; its status remains
pending parent readback and exact-material approval. Bind each list to that row's
verified server parent key only after successful creation. Never copy material
fields into the loader or silently drop them when converting the handoff.
Every supplied reference is marked for fresh live validation, regardless of
browser selection state. Missing required values and unsupported fields fail
normalization; incomplete drafts may still be saved and resumed.

Generate and deliver the tenant-validated business XLSX with supplied values
preserved through the existing template workflow. Keep the Security/DFF, duplicate,
scope, required conditional fields, delivery receipt and exact-artifact Data Loader
approval checks. Do not interpret **Review draft** or **Save draft** as upload approval.
All three resources retain `core.data-loader`; this change adds no direct POST,
browser creation, login bypass or automatic upload/retry. No new server mutation is
performed by this editor or its renderer/normalizer.
