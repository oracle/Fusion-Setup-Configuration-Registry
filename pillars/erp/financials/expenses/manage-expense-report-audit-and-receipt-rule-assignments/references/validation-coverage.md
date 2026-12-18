# Assignment validation coverage

The workbook implements the applicable reviewed rules below for all four
assignment families. This is not an exhaustive certification of every current
deployed Classic UI rule. Retained Code Search evidence is indexed under
FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64; exact excerpts, URLs and lines remain in
project source registers. Local/native testing does not establish release or
Fusion server-clock equivalence. These saved-history rules require a prepared
BU context. The dynamic customer workbook preloads complete verified contexts
and switches the Create/Edit lists and saved history for each row's exact BU.
Several BUs can be populated together. Duplicate and overlap comparisons include
BU and family, allowing the same period in different BUs. Legacy global-selector
files still apply their one selected context to the whole input grid.
Blank/unknown selections expose no prepared context. Earlier catalog-only
selection handouts have AV_READY=0 and do not gain rule/history clearance.

| Reviewed rule | Workbook implementation | Recheck and limits |
|---|---|---|
| Required Operation, Business Unit, rule Name and Start Date | Required markers and yellow missing-value highlights for each populated group and its shared context. Empty groups remain optional. | Intake collects missing inputs; semantic/reference checks reject unresolved values. |
| Whole dates and End Date on/after Start Date | Stop controls and field-specific invalid-value highlights. Optional blank End Date stays neutral; helper formulas preserve the saved finite or open End Date when Edit input is blank. | Canonical dates/order rechecked. Entry begins at 1900-03-01, an Excel intake limit. |
| Inclusive overlap for the same BU/family | Owned helpers compare entered rows with each other and with complete saved history. Start Date highlights interval conflicts. Native date alerts provide short fixed guidance. Edits replace their own matched row in the proposed inventory; same-day boundaries and open ends conflict. | An ordinary skill validation error concisely explains the actual conflicting periods and shared dates. Full-batch reconciliation uses fresh complete target history; filtered exports alone are insufficient. |
| Unique BU/family/start identity | Start Date highlights duplicate identities and existing Create identities; applicable date-entry controls reject them. | Duplicate request/baseline identities and ambiguous targets fail. The entity key excludes the rule ID. |
| Existing Edit identity and exact rule Name | Helpers require an existing start-key match with the exact saved rule; Create membership uses exact selectable text. Name highlights its own choice error, while Start Date carries identity failures. Native Name dropdowns remain available. | Intake and fresh reference checks repeat exact BU/rule resolution. Native list acceptance alone is insufficient because Excel lists are case-insensitive. |
| Blank Edit preservation and key restrictions | Blank End Date preserves its saved value, including a finite end. Name/Start identify the Edit target; reassignment, key mutation, clearing and deletion are not supported changes. | The qualified Edit scope remains End Date only. |
| Classic Create Start Date on/after today | Enforced in default classic_ui mode for all four families. Historical Edit identities remain usable. | Explicit fsm_migration mode preserves historical-date support because the reviewed EO condition depends on MigrationFlag. |
| Classic saved-row End Date lock | In classic_ui mode, all four families reject changing a saved End Date that is today or earlier. Blank preservation and unchanged-value no-ops remain valid. | Uses the matched saved baseline, not an entered date as a substitute for history. This implements the applicable validation; cells are not dynamically protected UI widgets. |
| Classic minimum-today End Date | classic_ui mode enforces this for a new or changed nonblank audit-selection End Date only. | The retained JSFF specifies the minimum for audit selection, not the other three groups. Preserved historical values are not retroactively rejected. |
| Classic automatic closing of a previous assignment | No automatic date mutation. A conflicting open assignment remains invalid until an explicit reviewed Edit plus Create resolves it. | Automatic closing is UI behavior, not an input validation or permission to invent a closing date. |

Feedback follows the peer Expenses workbooks: missing required input uses yellow;
actual invalid nonblank input uses brown-red text with peach fill. A valid
Operation, Business Unit or Name stays neutral when another field fails. A
blank optional End Date remains neutral while interval conflicts remain visible
at Start Date. These presentation rules retain the reviewed Classic rules,
complete history checks, overlap guards, native entry and intake validation.
Excel alerts use short fixed guidance following peer Expenses workbooks. Skill
intake uses an ordinary validation error to explain the actual conflicting
periods and shared dates, including resolved saved ends. There is no dedicated
conflict-report schema, multi-conflict panel or dynamic Excel message. The visible
assignment groups and all date validation rules remain unchanged. No closing date is invented
to resolve an overlap.

`scripts/assignment_row_bu_workbook.py` owns the current per-row ValidationData
graph, BU-aware history ranges, native Stop controls and conditional formatting.
It reuses the reviewed field guidance and prepared-model contracts. The older
single-BU graph is owned by `scripts/assignment_excel_validation.py`, with
`scripts/assignment_horizontal_workbook.py` binding its controls. The prepared model
retains complete history with canonical content and raw-evidence hashes, exact
BU/environment/request bindings, capture times and owning-baseline digests.
Legacy models and the neutral blank asset have no verified saved-history
clearance; AV_READY=0 must never be replaced by fabricated or stale data.

Stop alerts support normal entry sequencing rather than acting as a whole-row
transaction. A valid Create Start Date can be entered before its optional
finite End Date; an initially open-ended overlap remains visible at Start Date
until resolved. Pasted or deleted values can bypass Stop alerts. Field-specific
highlights identify missing or invalid inputs, and intake plus pre-import
reconciliation must still recheck the complete batch.

The reader accepts only the exact owned ValidationData formulas and AV
references, allowing optional quotes around that sheet name. It rejects
formula/error cells in visible inputs and ReferenceData, unknown calculation
cells, and altered formulas. It strips verified helpers before data-only
intake, retains the original submitted source hash, and never uses caches as
business values or proof of readiness. Guarded owned-formula archives allow
20 MB compressed and 64 MB expanded; stripped normal data retains its 20 MB
limit. The inline selector reader validates the literal Business Unit field
at Rule Assignments D1, its catalog, the exact two-row offset and translated
owned formulas before delegating to the shared-selector reader. The earlier
separate-tab reader remains supported. Both verify exact named ranges and the only permitted hidden-B
formula, `AR_SELECTED_BU`. It materializes the literal selected BU only on
populated rows, so a selection creates no empty assignments. Changed prepared
BU context requires refresh in legacy single-prepared-BU files; cached formula
values never override the literal selection. The earlier global dynamic reader additionally
validates all retained models, hidden source tables, named ranges and owned
active formulas, including unselected BUs, then materializes the selected
literal context for the same intake guards. Switching a prepared BU requires
no skill rerun. A returned workbook remains a snapshot requiring fresh
pre-import checks; delayed intake does not renew evidence timestamps.
New row-BU files use `assignment_row_bu_reader.py` before those legacy adapters.
It verifies the entire owned graph and all retained models, then privately
partitions literal row BUs at unchanged physical coordinates for existing policy
checks. It returns used BUs and explicit per-BU contexts; a scalar caller BU is
an assertion and cannot fill missing cells or filter a mixed-BU batch.

Classic date comparisons use TODAY in Excel and the corresponding local
runtime date during intake. These clocks are not fresh qualification of Fusion
server date/timezone behavior. Tests cover all four families' Create/Edit,
inclusive/open-ended and saved-history overlaps, self-Edit replacement,
duplicate/missing targets, exact names, blank finite-end preservation, date
boundaries and the family-specific Classic restrictions. Keep native workbook
results, offline results and deployed release qualification distinct.
