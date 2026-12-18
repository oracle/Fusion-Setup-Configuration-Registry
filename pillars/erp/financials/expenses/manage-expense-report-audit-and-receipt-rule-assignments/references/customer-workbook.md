# Customer workbook

Use original CSV/XLSX data directly when supplied. A workbook is optional intake,
not a requirement to re-enter the source. Keep source-only fields in project
evidence and resolve all missing supported mappings together before generation.

The customer workflow shows one visible Rule Assignments sheet, with a required
Business Unit dropdown on each input row in visible column B. Operation is in
column A. Both start blank. Use the [row Business Unit workflow](row-business-unit-workbook.md):
preload each included BU's verified identity, Expenses access, four-family rule
choices and complete saved history before delivery. Then changing BU switches
that row's Create/Edit LOVs and saved-history validations inside Excel, without
rerunning the skill. Several BUs can be entered together on different rows.
Never insert a sample BU, free-text substitute or default selection.
Basic active-BU discovery alone does not prove Expenses eligibility or history.
Keep entered values after a row BU change and validate them against its new
context. Other rows keep their own selected BU and rule/history context.
The preload is a snapshot; fresh checks remain required before import. Older
global-selector, catalog-only and one-prepared-BU formats remain legacy intake.
The selector preserves literal catalog whitespace. The existing populated
assignment/prepared-model contract still rejects control characters in BU names;
do not strip or substitute such a selected name to bypass that limit.

The Rule Assignments input sheet retains all four UI
group headings side by side in row 1: Expense Report Audit Selection Rule,
Expense Template and Type Selection Rule, Audit List Rule, and Receipt and
Notification Rule. Operation * spans A1:A2 and Business Unit * spans B1:B2;
there is no redundant Assignment heading or global BU selector. The four
groups occupy C:E, F:H, I:K and L:N; each has Name, Start Date and End Date
below its heading in row 2. Data starts in row 3. Each Name list belongs to
that heading's family and the same row's Business Unit and Operation.
One row can contain up to four assignments. The shared Operation and Business
Unit apply only to populated groups; an entirely blank group creates no
assignment and needs no values. Use a separate row for a different operation.
Context values without any group data create no guessed assignments. Internal family
codes are never customer input fields.
The workbook contains no criteria, rule definitions, security maintenance,
environment banner or Selected columns. Blank rows are ignored. Each family
supports at most 500 supplied rows; no records are truncated.
Follow the Expense Audit List Rules workbook's compact input style: Arial 11,
grey column headers, alternating white/light-grey entry rows, thin BFBFBF
borders and wrapped input cells. Use 24-point group-heading rows, 44-point
field-header rows and 29-point entry rows. Retain centered UI group headings,
then each group's three field labels. Freeze the first four rows and columns A:B so the
shared context remains visible while moving across the groups.
Use roomier base widths: Operation 12, each Name 32 and each date 14, with
physical B hidden and Arial 11 wrapped cells. Keep unused columns O:XFD
hidden so the working area ends at the assignment groups. Use native Excel
Zoom to Selection on A1:N4 to fit the available window, then save that opening
view. The fitted percentage varies with the window; do not require a fixed
85% zoom. Zoom to Selection refits on demand, while the saved XLSX zoom remains
fixed when a window is resized. Verify labels and dates in native Excel after
changing widths or fitting the view; do not describe an untested fit as verified.
The blank grid has 500 entry rows; generation grows to fit the full reviewed
batch, retaining up to 500 rows per family (2,000 total) without truncation.
The shipped template owns these styles. Keep one shared Business Unit field,
the four horizontal UI groups, and one visible row-level Operation field on
the same sheet. Do not add a separate customer selector tab.
Do not add introductory suggestions, date examples, title banners, environment
headings, extra input columns or selection/input hints on Rule Assignments.
Display field-specific
Stop error alerts for invalid entered values and
retain required-field highlighting. The horizontal workbook generator defines the alert text;
selection alone displays no message. Follow the peer Expenses workbook pattern
with short fixed date guidance. The alert does not calculate a message containing
the current conflicting rows. Create with a blank End Date stays open-ended;
blank Edit preserves its saved end.
Workbook controls do not
replace reference/history or batch checks before import.
Mark Operation, Business Unit and each group's Name and Start Date with an asterisk.
Use the peer workbook feedback colors: yellow fill for missing required values,
and brown-red text with peach fill for invalid nonblank values, including pasted
values that bypass Excel's Stop validation. Apply each highlight to its affected
field. Valid Operation, Business Unit and Name values stay neutral when dates
conflict. Start Date marks date, identity, duplicate, current-date and overlap
failures. End Date is colored
only for an invalid nonblank end value; its optional blank state stays neutral
for both Create and Edit. Required-field and semantic highlights apply only to
populated groups and their shared context. No introductory legend is needed.
Rule names preserve the exact deployed text, including significant surrounding
spaces, in dropdowns, entered values and subsequent intake. No trimming or
approximate matching is allowed; current target reference checks remain required.

For Edit, Name and Start Date identify the existing assignment. Only End Date
can change. Blank End Date preserves the saved value; clearing, renaming,
reassignment and deletion are unsupported. Create requires Name and Start Date,
with an optional End Date. Dates are whole Excel dates displayed as YYYY-MM-DD;
End Date must be on or after Start Date. Workbook dates before 1900-03-01 are
unsupported; use reviewed direct intake for those values. Missing required cells
are highlighted and collected as questions during intake. Stop validations
restrict operations, selectable names, dates and applicable semantic rules.
Owned helpers also check exact rule membership, existing Edit identities,
duplicate BU/family/start identities, and inclusive overlaps between entered
rows and the complete proposed saved inventory. Edit rows replace their own
matched history row before overlap checks; a blank Edit End Date retains its
saved value, including a finite end. Same-day interval boundaries overlap;
different families remain independent. Missing or ambiguous saved Edit targets
and existing identities with a different rule are invalid.

The default workbook validation mode is classic_ui. Create Start Dates must be
on or after today. For all four families, a changed End Date is rejected when
the matched saved assignment ended today or earlier; blank preservation and
an unchanged saved End Date remain valid. Only audit-selection has the reviewed
Classic UI minimum-today rule for a new or changed nonblank End Date. The
explicit fsm_migration mode retains historical-date support instead of applying
these interactive-UI date restrictions. Neither mode changes the qualified
End Date-only Edit scope. TODAY uses the Excel/local runtime date; it is not
fresh qualification of the Fusion server date or timezone.

Stop alerts are not a transaction-wide gate. During Create entry, a valid Start
Date may be entered before an optional finite End Date, avoiding an entry
deadlock when an initially open interval would overlap a later assignment.
Missing required fields remain yellow while a group is incomplete. An interval
conflict is shown at its Start Date, including when its optional End Date is blank.
Paste and deletion can bypass Stop alerts. The reader and current-request
reference/history reconciliation therefore recheck the whole batch before
package preparation. A previous open assignment is never automatically closed;
provide an explicit reviewed Edit plus Create when that is the intended change.
Any closing date must come from reviewed business input.
On an overlap, follow the other Expenses skills' ordinary validation error
pattern. Give a concise explanation of the actual conflicting periods and their
shared date or range, resolving a blank Edit End Date against its saved value.
An open-ended conflict can continue with no end date. Keep this explanation in
normal skill validation feedback; do not add a dedicated conflict-report schema,
multi-conflict panel or workbook message area. Retain the single visible input
layout, existing highlighting and all date/history checks.
Each group's Name dropdown follows the row's Operation and Business Unit:
Create uses current selectable rules;
Edit uses names from complete verified assignment history, including rules no
longer selectable for Create. End Date can be blank for Edit preservation.
Native Excel lists are case-insensitive; owned semantic helpers, intake and
reference/history checks require exact deployed Name text. Earlier unmarked workbooks remain
supported; required markers are explicit known labels, never arbitrary stripping.
Each row's Business Unit dropdown switches among all completely preloaded
contexts without rerunning the skill. Overlap and duplicate checks compare
only the same BU and family; identical periods in different BUs are valid.
Name choices are unavailable for an unprepared unit or invalid Operation.
A BU outside the prepared set requires fresh reference/history preparation and
a new workbook. The older single-BU layout retains its exact-context restriction.
The neutral blank asset has
no Business Unit or tenant choices and makes no live-reference/readiness claim;
do not fill it with stale or invented values when the target is unavailable.

## Generate through the declared workflow

Use `create_row_bu_workbook.py` and the complete current-request prepared-model
bundle for the customer workbook. Follow the [row Business Unit workflow](row-business-unit-workbook.md).
The steps below document the older single-BU/capture preparation route, which
is reused once per BU for the preload. Its selection-only file is not the final
dynamic customer workbook.

For the initial customer selection, capture every page of active BU discovery
through Core as declared in ora_reference_lookups.md. Verify the current actor,
selected environment and raw-page bindings. Retain a current-request capture
with `complete`, `identity_verified`, exact environment/origin/request/capture
time, `business_units`, record/active/page counts and `raw_pages_sha256`
(`path` and SHA-256 for each regular project-local response page). The catalog
contains the actual BusinessUnitId, BusinessUnitName and ActiveFlag values.
Run `scripts/create_shared_bu_workbook.py --help`, then `--catalog <capture.json>
--environment <target> --request-id <current-id> --project-root <active-project>
--output <new-workbook.xlsx> --dry-run`; remove `--dry-run` to create the
initial blank selection workbook. This stage requires no FSM export and
does not claim prepared rule choices/history or import readiness.

Read the customer's selected Rule Assignments D1 with `read_customer_workbook`.
A blank selection produces one required-input question; a populated selection
must exactly match the retained catalog. Continue with the following steps to
prepare assignment entry for that explicit selection:

1. Complete the reference/history workflow in
   [assignment routes](assignment-routes.md). Obtain Core's exact active BU
   identity response, completely enumerated four-family Name selectors and
   history, raw UI evidence and validated fresh owning-task snapshots. Capture
   origin and baseline freshness are workflow responsibilities; a JSON marker
   does not establish them. Do not use SQL, old exports or saved test choices as
   substitute reference data. These verified observations are the named local task-context authority;
   missing or unverified observations block generation and import.
2. Call `scripts/assignment_workbook.py::prepare_workbook_model` with these
   captures, the current request ID/window and only the current request's mapped
   changes. It reuses the reference guards, checks current-request timestamps,
   cross-checks native parents/history and reconciles the entire proposed batch.
   Its validation_mode defaults to classic_ui; use fsm_migration explicitly
   for the migration workflow's historical-date rules. The prepared model retains
   complete normalized history and its canonical content hash, bound to the BU,
   environment, request, capture times, raw UI digest and owning-baseline digests.
   The generator rechecks those exact bindings; a completeness marker alone
   never establishes reference authority.
   No changes means blank tables with live choices, not guessed business defaults.
   Captures must be no more than one hour old. Persist captures, provenance and
   the model in the active project's artifacts directory; never commit them.
3. Use the approved Python runtime. Following the audit-list peer, the shipped
   generator populates an original blank XLSX template with Python's standard
   library. It needs no spreadsheet authoring package, Node runtime or package
   installation. Use `create_shared_bu_workbook.py` with the fresh BU catalog,
   `--prepared-model <model.json>` and `--selected-business-unit <explicit-answer>`
   plus the same environment/request/project/output flags. The model must have
   blank assignment rows and its BU must exactly match the explicit selection.
   Include `--project-root <active-project>`; all inputs and output must be
   inside that existing project. Symlink/traversal paths and existing outputs
   are rejected before reading the model or writing a workbook.
   The output must be new; existing files are never overwritten. The generator
   rechecks model scope, evidence bindings and capture freshness before writing.
   `create_workbook.py` and its one-visible-sheet format remain supported for
   existing reviewed models and legacy file compatibility; the shared-selector
   workflow defaults to the inline customer format. `--layout separate-tab`
   remains available only for compatibility with the previous two-visible-tab
   format, which is also still readable.
4. The inline workbook has three sheets: Rule Assignments is visible; ReferenceData
   and ValidationData are veryHidden. ReferenceData contains the prepared BU, exact UI family
   labels, per-family Create/Edit lists and named-range mappings. AR_BU and
   family-specific names bind each group's dropdowns; AR_BUS binds the live
   catalog and AR_SELECTED_BU binds Rule Assignments D1. AR_EMPTY is the empty
   fallback. Retain AR_TYPES/AR_MAP as literal compatibility metadata. New models bind
   Edit choices to complete verified history. ValidationData retains literal
   history/context and owned scalar formulas for matching, effective End Date,
   uniqueness, policy and overlap checks. AV named references expose those
   helpers to native entry controls and error highlighting. Legacy prepared
   models without this context remain unverified; they do not gain saved-history
   clearance. The neutral asset has AV_READY=0 and cannot verify saved-history
   overlaps or existing Edit targets. Do not substitute stale or invented
   history to make it appear ready.
   Use an approved development renderer to review the input grid and inspect the
   saved file's dropdowns, date controls, formatting, hidden choices and intake
   round trip. Check worksheet element order, relationships and saved formulas;
   conditionalFormatting must follow mergeCells and precede dataValidations.
   Generation or rendering success alone is not native Excel testing.
   Register the final workbook and evidence in the active project. Copy the
   customer workbook to Desktop only when requested through the artifact workflow.

Call `read_customer_sheet` for an explicitly selected family, or
`read_customer_workbook` to validate/combine the complete grid and its questions.
Pass the exact current Business Unit. The horizontal grouped sheet, previous
six-column grid, stacked single-sheet layout and four-tab files remain readable. Exact
headings determine the contract; unknown columns, hidden input/header fields,
mixed layouts and unsupported values fail closed. Each exact group heading
determines its declared family. Original source rows/group coordinates and blank Edit
behavior are retained; selecting one family never hides invalid data in another.
The reader supplies parent context to the same mapper. Hidden backing choices
stay evidence, not an import field. Formula/error cells in Rule Assignments
and ReferenceData always fail. Only the exact owned ValidationData formulas and
their AV references are whitelisted; optional quoting of that sheet name is
accepted. Unknown, altered or relocated formulas fail. The reader verifies
and removes the owned calculation sheet before the ordinary data-only intake,
preserving the original submitted workbook hash in source evidence. Formula
caches are never used as business values or proof of readiness. Owned-formula
archives are limited to 20 MB compressed and 64 MB expanded; the stripped normal
data workbook retains its 20 MB limit. Missing supported values become one
batch of open-ended questions. Reuse only current-request answers and revalidate
references, history, overlap and keys after changes. The reader, model and
generator all leave `import_ready: false`. Import remains subject to fresh
baseline qualification, shared validation and Data Loader's immutable final
preview and subsequent approval.
