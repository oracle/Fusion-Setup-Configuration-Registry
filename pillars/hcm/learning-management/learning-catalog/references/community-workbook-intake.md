# Optional Community workbook intake

## Template presentation gate

Present the workbook in the first substantive response to Official Community,
Topic or Category create/update intake, new community project or CRUD Run Book
requests, and requests for setup details, required fields or creation/update
instructions. An initial progress message may precede delivery. A setup-details
follow-up must include the link even if an earlier response omitted it.

Before sending that response:

1. Read this delivery contract and run `write-spreadsheet --output-dir
   <new-private-directory> --dry-run`, then run the same command without
   `--dry-run`. Use the existing `scripts/community_workbook_workflow.py` relative
   to the Learning Catalog folder. Confirm `status: created` and the returned
   file exists; never edit or link the repository master as a working copy.
2. Include a clickable link to the returned absolute `.xlsx` path in the response.
   Explain that **Communities** takes one Create or Update per row and
   **Content Links** takes optional Add, Remove or Feature requests and **Members**
   takes individual Required, Voluntary or Manager additions. State that blanks
   on updates preserve current values and that chat input is also accepted.
3. Check the response has the usable link, not merely an offer to generate a
   template later. A text checklist may supplement the link, not replace it.

Use a generic offline copy by default, without `--project-root`; delivering the
blank template requires no Fusion login, metadata reads, new project, or Run Book.
Its values are validated against the target later. Do not delay delivery for
project-specific choices. When creating a Run Book, preserve the owner's required
unchanged dashboard and include the workbook link alongside it; delivery itself
must not start community preparation or submission.

Exceptions are explicit: if the user requests chat-only input or declines Excel,
continue with retained chat data without generating another workbook. If a
completed workbook is already supplied, use it rather than sending a blank one.
If a working copy was already delivered, verify it still exists and reuse its
link when setup details are requested; do not overwrite it. Pure read/status,
unsupported delete-only, conceptual, and skill-maintenance requests do not
trigger delivery unless the user also asks for setup intake or a template.

If delivery fails, report the concrete failure and continue authorized chat
intake; do not claim the template was delivered or provide a nonexistent link.
Classify validation failures as input validation and write failures as artifact
persistence. Existing files and repository destinations are rejected; choose a
new private destination without overwriting user data. Workbook use is optional,
while presentation (or an explicit exception/failure) is required.

## User flow

Use `write-spreadsheet` to publish an owner-only, atomic working copy of
`../assets/community-intake-template.xlsx`. `--dry-run` validates delivery
without creating files or performing metadata reads.

For a project-specific template, add `--project-root`, `--node-runtime` and
`--node-modules` using the configured artifact-tool runtime. After normal routed
read prerequisites, this obtains current visibility Describe/LOV/setup metadata
through the existing Community provider. Only active, supported Open/Closed/Secret
meanings are offered, with exact codes, binding, capture time and workbook hash
retained in a private `.options.json` sidecar. The sidecar is evidence, not approval;
editing it cannot authorize values or replace the current metadata checks.
Missing enabled-state evidence or ambiguous codes blocks generation. Generic
offline copies retain the basic choices; neither form authorizes execution.
Fixed actions, types and Yes/No choices stay local. Names and numbers are resolved
after intake rather than presenting an incomplete catalog as an exhaustive list.

```text
Choose chat or optional Excel
  → Fill Communities, Content Links and/or Members
  → Validate every populated input row
  → Resolve exact existing items in the selected project
  → Review the complete request and any errors
  → Prepare the selected Data Loader preview
  → Approve the exact preview using the existing core approval flow
  → Submit once and monitor the exact load
  → Verify the business result and map it back to the workbook rows
```

The workbook cannot select an environment, provide credentials, grant approval,
or submit a load. The project and active Run Book remain authoritative. A local
Community Ref connects request rows; it is not a Fusion number or an import key.
For combined creation, initialization generates and persists the existing
loader import key once. Reuse that initialized artifact after interruption.
Never initialize another key or replay a create to recover an uncertain load.

## Sheets and supported work

| Sheet | What to enter |
| --- | --- |
| Start Here | Read the instructions; keep the version marker in A1. |
| Communities | One Create or Update request per row. Give each a unique Community Ref. |
| Content Links | One Add, Remove or Feature per row. Use a Community Ref or exact existing-parent selection. |
| Members (v3) | One individual Add per row; select Required, Voluntary or Manager. |
| Member Groups (v4) | One existing User Group Add per row; select Required/Voluntary; omitted Required/Voluntary evaluation defaults to Continuous and omitted withdrawal to Yes. |
| Examples | Guidance only; these rows are never executed. |

| Parent type | Supported content |
| --- | --- |
| Official | Existing Course, Self-paced Learning or Learning Path/Specialization |
| Topic | Existing Course, Self-paced Learning, Learning Path/Specialization, Official Community or Self-service Community |
| Category | Existing Topic or Official Community |

Create requires a name. Blank creation visibility defaults through the existing
workflow to Open; contributions default to No for Official/Topic. Category
contributions must be blank. Update blanks preserve current values; clear/null
requests are not represented. On Create, omit a missing optional description. If the target requires it, use
the supplied title verbatim unless generation is disabled; disclose that value
in the final approval preview. Never invent business facts or default a PATCH field.

In the standard operational template, one new Community and its existing targets
form one combined-create unit when no feature dates or owner discovery are
requested and the target family has a qualified combined route. New Self-paced
Learning and Community child links (Category-to-Official and Topic-to-Official/Self-service) use parent-first staging, even without
dates. Resolve every child before creating any parent. The consultant Official
workbook uses the staged route below; other
staged requests retain their existing route. Updates to a parent must be verified
before dependent child work.
The v3 Members sheet can reference a new parent; additions wait for its verified
generated ID and number. Never substitute a title guess or recreate the parent.

Content numbers may be comma-separated. Each number becomes a separately tracked
row. Names remain one exact value per row, including commas. `Learning Item`
resolves an unknown type across supported owners using metadata-advertised
exact-number finders or qualified owner title searches, with complete result
pagination. Self-paced Learning includes existing Document/PDF and other owner
formats. Its title lookup reuses the qualified specialist catalog search and
exact owner reread; unavailable search requires an exact number/ID and never
proves absence. Generic title discovery must complete all owners before choosing
a unique match.
Specify the type when known to avoid the additional owner checks.
Ambiguous or missing matches require correction. Category accepts Topics or Official Communities.

Member selectors are Full Name, Person Number, Email, Username and Person ID.
The Learning Audience owner resolves each to one eligible person. Existing matching
active roles are no-ops. Required/Voluntary criteria and Managers use distinct
component sections within a compatible consolidated load. Additions support up
to 20 compatible rows per load.
The v4 Member Groups sheet accepts an existing processed group by exact Name or
Number, with Required or Voluntary membership. Blank Required/Voluntary evaluation defaults to Continuous; omitted Continuous
withdrawal defaults to Yes. Explicit Once/Continuous and Yes/No choices are preserved. The
environment must support those settings before a load preview is offered.
Compatible group criteria can share one session using the group batch adapter.
Each criterion retains its own participant snapshot and result checks.
Missing registration is reported explicitly, without changing the request.
Group managers/removals, individual membership removals/type changes, Community deletion/lifecycle, media,
clearing dates and creating target learning items remain outside this template.
Their existing supported chat routes are unaffected.

## Validation contract (versions 1, 2, 3 and 4)

- New templates use `FSCR Communities v4` with six sheets. Communities and
  Content Links retain their eleven columns; Members retains nine columns;
  Member Groups adds eleven columns. V3 retains its original five sheets.
  V1 (nine input columns) and v2 (eleven input columns) retain their original four
  sheets and behavior. Reject mixed versions, unknown headers and extra input columns.
- Literal text only, including numbers and YYYY-MM-DD dates. Up to 100 populated
  rows per input sheet and 100 expanded content links; blank gaps are allowed.
- Reject formulas, numeric identifiers, macros, embedded objects, external links,
  hidden inputs and merged input cells. Resource limits remain 10 MiB compressed,
  50 MiB expanded, 128 parts, 1,001 physical rows and 20,000 serialized cells.
- Preserve source sheet, row, cell and list position. Every error is reported;
  correct the workbook or explicitly revise its requested scope before preparing.
  No partial workbook is silently submitted. Filled inputs remain private.
- Resolve exact identities, reject duplicate targets/people after resolution, and
  refresh every included row against current metadata before the Core preview.
  No-op rows are accounted for without uploads. Batch success never substitutes
  for each requested relationship or role's independent readback.

### Consultant Community workbooks

The four-sheet Official format (`Start here`, `Official communities`,
`Community members`, `Community learning`, headers at row 5) also maps to the
same parent, content, individual-member and User Group workflows. Each populated
row retains its original sheet and row; sample rows are never silently dropped.

For this Official format, create and verify the parents first, including their
creator Manager roles. Resolve all requested learning items before offering a
parent preview. After creation, bind the generated Community numbers and prepare
compatible content and individual memberships together. User Group additions
retain their group session. One workbook contains the complete business request;
each dependent Data Loader batch has its own approval and result checks. No new
parent import key is needed for this route.

This avoids the backend permission failure when nested content is added before
the new parent has an established management context. It does not certify a
single-load parent-and-content transaction. Existing accepted receipts and older
initialized combined plans remain unchanged: reconcile them before choosing an
explicit staged recovery. Never silently replay a parent creation.

The existing five-sheet consultant format (`Start here`, `Categories`, `Topics`,
`Topic members`, `Topic learning`, headers at row 5) has an explicit adapter.
Category/Topic keys preserve hierarchy; the new-parent link waits for both verified
identities. The optional learning type is discovered when omitted. If both number
and title are supplied, they must agree. `Person` accepts an exact full name,
person number or email; other individual selector types have explicit labels.

`User group` selection retains its source row and resolves the supplied value
against exact accessible group names and numbers. Conflicting matches block
preparation; explicit Name/Number selectors in the standard template are unchanged. The
older consultant format lacks evaluation/withdrawal fields, so preparation defaults
to Continuous with withdrawal Yes and records the applied defaults. Use the Member Groups
fields or business input to select Once or withdrawal No explicitly.
Open, Closed and Secret are retained as business choices and resolved against
current enabled Fusion lookup values before a preview. Unknown values are never
converted to Open/Closed. Known headings may be reordered; case, whitespace and
required-field markers do not change their meaning. Duplicate or unknown
headings require an explicit mapping. PASS/FAIL annotations in the member sheet's
column E and the recognized footer are disclosed as non-executing input notes;
other populated unmapped cells are errors. This adapter does not change
the consultant's source workbook or infer approval from PASS/FAIL annotations.

## Maintainer and operator route

`scripts/community_workbook.py` reads XLSX using bounded standard-library ZIP/XML
parsing. `scripts/community_workbook_workflow.py` delegates domain work to the
existing parent, combined-create and association adapters. It provides no submit,
approve or REST mutation command.

```text
community_workbook_workflow.py write-spreadsheet
  --output-dir <private-directory> [--dry-run]
community_workbook_workflow.py write-spreadsheet
  --output-dir <private-directory> --project-root <project>
  --node-runtime <configured-node> --node-modules <configured-node-modules>
community_workbook_workflow.py plan
  --input <private-completed.xlsx> --output <private-plan.json>
community_workbook_workflow.py initialize
  --input <private-plan.json> --output <private-initialized.json>
community_workbook_workflow.py resolve
  --input <private-initialized.json> --project-root <project>
  --output <private-resolved.json> --summary <new-project-artifact/summary.json>
community_workbook_workflow.py verify
  --input <private-resolved.json> --project-root <project>
  --unit-id <manifest-unit-id> --output <private-readback.json>
  --preview <association-or-combined-preview.json>
```

Preparation and submission use the [current session adapters](community-workbook-sessions.md).
The former file-based `prepare` command is retired and must not be used.

For parent verification, use `--parent-id` and `--parent-number` from the exact
executor result instead of `--preview`. The result includes source row mapping,
business readback and its limits. Check the exact core load receipt separately;
business-state readback does not establish which load created a record.
For no-op units there is no load to submit; report the refreshed observed state.

Only run resolve/prepare/verify after the routed project has passed its normal
environment, identity, privilege and task-context prerequisites. This route
declares the existing authorized Community reads and Course, Self-paced Learning
and Learning Path owner Describe and collection GETs through the existing provider.
Lookup uses an advertised number finder or a queryable title attribute, then
exact-number owner verification. If older metadata advertises neither search,
the existing bounded complete-collection lookup remains available. Incomplete
pages or failed owner reads never establish a unique match. If the read budget
cannot establish completeness, provide the exact item type and number. Do not
substitute a browser or direct REST mutation. Association previews are Data
Loader only, even if another workflow permits a REST exception.

Plan and initialize are offline. Immutable new output paths are required. Each
prepared unit uses a current Core session preview and its approval; workbook
fingerprints do not replace that approval or permit saved approvals to resume. Preparation
refreshes association baselines between separately approved loads, allowing
preservation checks to include content added by earlier units.

Filled workbooks, plans, initialized requests, resolved manifests and readback
JSON are enforced outside the repository/project. Symlink aliases into the
repository are also rejected. Private output files are published atomically with
mode 0600 and never overwritten. The optional `--summary` writes only allowlisted
counts, status, hashes, error classes and sheet/row coordinates inside the project;
it excludes cell values, user-defined references, names and diagnostic messages.
Run records do not persist private intake paths. The current Core session owns
execution artifacts; the pillar stages only a private temporary input until Core
captures it. No customer or production-sensitive payload is a repository artifact.
Shared assets contain blank inputs and synthetic examples only.

## Featuring dates in v2

Both input sheets append **Feature Start Date** and **Feature End Date**.
Communities supports dates on standalone Create and Update. Content Links uses
**Feature** to update an existing supported learning association under Official/Topic or an
existing Topic/Official Community association under Category. At least one date is required for
Feature. Remove and existing-parent Add rows must leave both date columns blank.

Enter literal YYYY-MM-DD text. Blank date cells preserve existing values on
updates. Invalid calendar dates, clearing markers and reversed ranges block
intake. The owning resolver validates supplied dates against retained dates;
an end date requires a supplied or existing start. Matching values are no-ops.
Add rows referencing a new Community may include dates. The planner retains the
complete request and routes it through these separate Data Loader stages:

```text
Communities + Content Links (v1/v2/v3/v4 workbook)
  -> resolve parent and existing target identities
  -> create parent with its requested feature dates
  -> approve exact preview, load, check receipt, verify parent
  -> continue-stages: one date-free Add per child
  -> approve each preview, load, check receipt, verify association
  -> continue-stages: Feature for each child with requested dates
  -> approve each preview, load, check receipt, verify dates and identities
```

Date-free creation keeps the combined-create route. Combined creation with any
parent or child feature dates is blocked at preparation; metadata acceptance
alone does not establish that a nested create works. Existing-parent Add/Remove
still require blank dates. Clearing dates remains unsupported.

### Continue a staged request

New Add stages produced after verified parent creation explicitly select
`add_by=number`. Current writable-number metadata and the reviewed distinct
`ParentCommunityNumber`/LOCAL `learningItemNumber` mapping remain required;
an unsupported mapping blocks preparation. The subsequent Feature stage removes
this add-only selector and uses PATCH with `RangeMode=UPDATE`. Already-present
links remain no-ops and must pass exact identity readback before featuring.
Existing immutable previews and previously generated manifests are not rewritten.
Date-free combined creation and ordinary existing-parent intake keep their
existing routes. Live verification of the individual number-add and feature
adapters does not by itself certify end-to-end workbook resume behavior.

Keep filled intake and continuation manifests in private storage outside the
repository. Keep core previews in the selected project. After checking the exact
core load receipt, run:

```sh
python3 <catalog-scripts>/community_workbook_workflow.py continue-stages \
  --input <resolved-manifest.json> --output <new-private-continuation.json> \
  --project-root <project> --unit-id <community-unit-id> \
  --parent-id <verified-generated-id> --parent-number <verified-generated-number>
```

For an Add stage, use its unit ID and `--preview <association-preview.json>`
instead of the parent identity arguments. Continuation reads the exact edge;
an already-present edge needs no new upload. An Add that was already present at resolution needs no preview. Submitted Adds
require their original preview for baseline checks and pending-attempt reconciliation. Initialize and resolve the returned plan, then prepare each unit
through the usual workflow. An `empty` continuation means no child dates remain.
A Feature stage ends with the ordinary `verify` command.

#### Missing executor keys: explicit current-state continuation

New staged parent previews retain a complete pre-create exact-title/subtype
candidate baseline. Preparation checks that the baseline has not changed and
freezes it in the preview. Existing previews without this baseline cannot be
upgraded after creation.

If a successful single-parent load has no executor surrogate key, the workflow
can reconcile one new candidate against that approved baseline. Before calling
the unchanged core uploader, capture and persist the local submission binding:

```python
from community_parent_reconciliation import capture_submission_binding, complete_creation_receipt
binding = capture_submission_binding(prepared_preview)
# Persist binding before the approved core upload. The upload has its usual approval gate.
# initiation_result is the unmodified result returned by that core upload.
receipt = complete_creation_receipt(binding, initiation_result)
# Persist receipt in private storage; do not manufacture a success result.
```

The archive and preview hashes in this wrapper are local pre-upload evidence;
they are not server-echoed values. The actual core result supplies the request,
content and dataset names. Continue with the original preview and structured
receipt instead of executor ID/number arguments:

```sh
python3 <catalog-scripts>/community_workbook_workflow.py continue-stages \
  --input <resolved-manifest.json> --output <new-private-continuation.json> \
  --project-root <project> --unit-id <community-unit-id> \
  --preview <parent-preview.json> --creation-receipt <private-creation-receipt.json>
```

This read-only path uses the core paginating executor client and requires the
exact dataset to report one loaded parent, zero errors and one successful
logical row. A success label with failed rows never passes. The exact immutable
archive must contain only one parent POST row. The new candidate must match all
requested fields, dates, subtype, ID/number and creator-manager checks. Its pinned
identity is passed to the next Add stage. Failed/unknown loads, ambiguous
candidates, changed artifacts and missing baselines remain blocked without retry.

The result explicitly reports `load_correlation: unverified`: it verifies a
successful load and the new business state independently, without claiming that
the executor supplied the generated identity. The existing executor-key route
and all later per-artifact approval gates remain unchanged.

Each continuation preserves source cells, target IDs/numbers, project environment
and Run Book binding. It never recreates the parent or submits automatically.
Continue successful child units independently; retain blocked siblings for
correction. Repeating continuation can produce another plan, but current-state
resolution makes existing Adds and matching dates no-ops. Check uncertain load
outcomes before any further approval; readback does not prove load attribution.

### Verification scope

Verify requested parent and child dates independently after each approved load.
Successful date updates do not establish support for clearing dates.

### Optional membership rows

For the consultant Official and Category/Topic formats, both selection fields
may be empty. These rows are disclosed in `input_notes` as skipped optional
membership rows and generate no membership operation. A partially filled
selection remains an input error. Complete selections retain normal validation.
In the operational Members and Member Groups sheets, an unused row is also
skipped when Action and both selection fields are blank or whitespace. A parent
reference or role alone does not request membership. Skipped rows retain their
sheet and row in `input_notes`, receive no evaluation default, and create no
membership load or ESS follow-up. A workbook containing only unused rows is
reported as empty. Explicit Add operations and partly filled selections still
require complete inputs; they are never silently discarded. Explicit group
evaluation or withdrawal settings also keep the row subject to validation.

User Group Required/Voluntary additions default omitted evaluation to Continuous
and omitted Continuous withdrawal to Yes. Manager with Once uses a one-time snapshot of current active
group participants and prepares individual Manager additions. It does not create
a group-manager criterion or synchronize future group changes. Continuous Manager
evaluation and automatic withdrawal are unsupported. See the session guide for
snapshot handling, batching, approval and independent role verification.

See [membership intake defaults](community-membership-defaults.md) for the shared
Continuous/Yes policy, source evidence and Manager exception.
