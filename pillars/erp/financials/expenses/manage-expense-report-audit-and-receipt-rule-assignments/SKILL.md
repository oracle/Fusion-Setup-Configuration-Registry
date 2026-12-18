---
skill_id: "erp.financials.expenses.manage-expense-report-audit-and-receipt-rule-assignments"
name: "Manage Expense Report Audit and Receipt Rule Assignments"
description: "Routes Business Unit assignments of expense audit selection, audit list, receipt/notification and expense template/type rules from business intent, record types and BuName, Name/RuleName, RuleSetType and effective-date headers. Supports CSV/XLSX/table intake, live-evidence workbook generation and Create/end-date Edit through the four owning FSM packages and governed Data Loader. Requires current-request verified UI/export reference evidence."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Expenses"
functional_area_code: "FIN_EXPENSES_DEPLOYED"
task_code: "EXM_MANAGE_EXPENSE_AUDIT_RULE_ASSIGNMENTS"
task_name: "Manage Expense Report Audit and Receipt Rule Assignments"
parent_skill_id: "erp.financials.expenses"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "hybrid"
owner_team: "ERP financials pillar team"
version: "0.2.8"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
uses_core:
  - "core.auth.fusion-oauth-authentication"
  - "core.fusion-api.rest-api-client"
  - "core.project-mgmt.artifact-version-manager"
  - "core.project-mgmt.artifact-registry-manager"
  - "core.project-mgmt.project-state-manager"
persists_project_state: true
token_usage_tracking:
  enabled: true
  granularity: "per_skill_run"
  artifact_type: "token_usage_record"
  default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
  estimation_method: "chars/4 estimate unless exact tokenizer or API accounting is available"
  required_fields:
    - "activity_start_time"
    - "skill_id"
    - "task"
    - "trigger"
    - "artifacts_written"
    - "files_read"
    - "estimated_input_tokens"
    - "estimated_output_tokens"
    - "estimated_total_tokens"
    - "estimation_method"
    - "notes"
state_updates:
  - "setup_task_sequence"
  - "configuration_blueprints"
  - "validation_results"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/expenses/manage-expense-report-audit-and-receipt-rule-assignments/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/expenses/manage-expense-report-audit-and-receipt-rule-assignments/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
applicability:
  industries:
    - "All"
  countries:
    - "All"
  fusion_releases:
    - "Current Oracle Fusion Cloud release"
side_effects:
  - "Delegates active-BU reads, setup exports and approved imports to governed core/shared services."
  - "Assesses live assignment history and temporarily exposes selectors without saving; Cancel/readback is mandatory."
required_privileges:
  - "Live history requires EXM_MANAGE_EXPENSE_AUDIT_RULE_ASSIGNMENT_PRIV and access to the selected Business Unit."
  - "Receipt exports require FSM CSV export access and EXM_MANAGE_RECEIPTS_AND_NOTIFICATIONS_RULE_PRIV service access."
  - "FSM imports require the submitting user's UCM check-in access to the FSM import account selected by core.data-loader; task access and Data Loader metadata visibility do not establish upload authorization."
---

# Manage Expense Report Audit and Receipt Rule Assignments Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Expense Report Audit and Receipt Rule Assignments` under `Expenses`.

## Setup Task Skill Contract

- task_code: `EXM_MANAGE_EXPENSE_AUDIT_RULE_ASSIGNMENTS`
- task_name: `Manage Expense Report Audit and Receipt Rule Assignments`
- parent_skill_id: `erp.financials.expenses`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Expenses`
- functional_area_code: `FIN_EXPENSES_DEPLOYED`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Expense Report Audit and Receipt Rule Assignments` under `Expenses`.

## Setup Task Metadata

- Task name: `Manage Expense Report Audit and Receipt Rule Assignments`
- Task code: `EXM_MANAGE_EXPENSE_AUDIT_RULE_ASSIGNMENTS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported; field and operation qualification required`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

The live exact-name setupTasks lookup confirms CSVExportImportSupportedFlag=Y
for this task. Route setup data work through these skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `Expenses`
- Setup task name: `Manage Expense Report Audit and Receipt Rule Assignments`
- Setup task code: `EXM_MANAGE_EXPENSE_AUDIT_RULE_ASSIGNMENTS`




## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the parent functional-area skill `erp.financials.expenses` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Development readiness and supported scope

The requested scope is create and edit for every assignment family exposed by
this exact FSM task. Rule definitions and their criteria are preservation
targets, not requested mutations. No deletion is supported.

This skill maps CSV/spreadsheet input, prepares customer workbooks and routes
Create and end-date Edit through each family's owning native FSM package.
The declared hybrid reference workflow supplies current-request verified UI
history and rule choices, Core active-BU identity and fresh native snapshots as
named local task context. These sources must be captured and reconciled for
every request; never reuse earlier customer decisions or the development waiver.

All four families passed governed live Create/Edit, UI readback and native
post-import preservation checks on releases listed in
[qualification](references/live-qualification.json). Other releases require
qualification before import; matching headers alone is not acceptance evidence.
The helper outputs remain preparation artifacts, with import readiness false
until shared validation and Core's final approval workflow complete.

For customer CSV or spreadsheet intake, inspect headers and record types as
data, without asking the customer to choose EBS or Fusion. Route assignment
intent here, but stop before mapping unsupported or unqualified fields. Retain
source-only fields in project evidence; do not request answers for them. Ask all
missing supported business mappings together, using open-ended questions.
Never invent business defaults or reuse decisions from prior requests.

Before implementing an import adapter, verify both package and entity matching
keys, parent relationships and every assignment family against direct source.
Preserve unrelated roots, children, identifiers and metadata; blank Edit values
preserve baseline values. Clearing is unavailable until explicitly qualified.

Use the declared task export workflow for the exact task template and fresh
setup baseline, and the shared setup-data validator for artifact validation.
Data Loader owns final immutable preview, subsequent approval, submission and
monitoring under an active same-environment Run Book. No direct REST mutation
or browser-import fallback is permitted. A valid ZIP is not import success;
verify saved values and preservation in the FSM UI after completed jobs.

Persist diagnostics and usage records in the active project. Classify input,
catalog, authentication/authorization, transport/environment, Fusion API,
process timeout/failure, persistence and approval failures separately. HTTP 500
does not establish invalid business input. Delegate retries to core services;
never replay an uncertain submission. Retrieve available process failure logs,
redact secrets and sensitive payloads, and report whether upload/import occurred.

Treat required permissions as customer environment prerequisites. Provisioning
roles or privileges and running security synchronization are separate environment
administration and are outside this expense-assignment skill's workflow.

The task code and exact display name match the deployed setupTasks metadata.
Catalog CSV support establishes export/import availability, not assignment-field
mutability or successful runtime import. Qualify those contracts independently.

## Offline assignment guards

`scripts/assignment_intake.py` maps actual CSV headers or ordered table cells
directly to the four families' supported assignment fields. Inspect the source first. Use native
headers or reviewed seed labels automatically; for other EBS/Fusion source
headers, supply an evidence-backed current-request `column_mapping`. Do not
guess aliases, convert source IDs to names, or ask the customer to choose EBS
or Fusion. Keep the source in project evidence. The result batches required
missing-input questions and retains source-only columns without prompting for
them. It always returns `import_ready: false`.

`scripts/assignment_spreadsheet.py` provides `read_xlsx` using the reviewed
minimal external runtime in [runtime and notices](references/runtime-and-notices.md),
derived from the approved workspace Python. It follows the offering's XLSX
reader pattern and uses the same mapping and missing-input prompts as CSV.
Select an exact sheet when a workbook contains multiple sheets; do not infer
the source system or ask for a replacement export. The header is row 1 unless
the current request explicitly identifies another row. Keep original bytes
in the project workspace; the result records their SHA-256, selected sheet,
actual source rows and typed cell evidence. Other sheets are not imported.
Excel date cells containing midnight map to date-only values; numeric names,
ambiguous date text and effective dates containing times fail. Blank Edit cells
preserve existing values through the same semantic guards. Formulas and error
cells in the selected table fail, including source-only columns; cached formula
results are never used. Literal cell text remains data, never instructions.
The reader rejects macros, external workbook links, connections, embedded
objects and unsafe or oversized archives without following external resources.
It accepts at most 10,000 data rows and 100 columns. This reader does not itself
generate a workbook, populate live dropdowns, certify references/history or
prepare an import. For generated customer sheets, use the separate
[workbook workflow](references/customer-workbook.md), which supplies explicit
table boundaries and Business Unit/family context.
Future workbooks show the Business Unit and input table without introductory
suggestions, date examples or selection hints. Keep field-specific Stop error
alerts and required-field highlighting; reference/history and batch validation
still run before import.
Use one visible Rule Assignments sheet with literal Operation and Business Unit
inputs on every row. Their required headings span A1:A2 and B1:B2 respectively;
Business Unit is a visible environment-populated dropdown in column B, blank
initially. Four exact FSM group headings occupy C:E, F:H, I:K and L:N in row 1,
with Name, Start Date and End Date beneath them in row 2. Input rows are 3..502.
One row can supply up to four assignments for its exact Operation and Business
Unit. Use another row for a different operation or BU. Empty groups create no
assignments. Several BUs can be entered together in the same workbook.
Retain peer styling: thin BFBFBF borders, Arial 11, white/light-grey input banding,
24-point group headings, 44-point field headings and 29-point entry rows.
ReferenceData, ValidationData and MultiBUData are veryHidden. The customer
format preloads complete verified BU contexts before delivery, then switches
all four Create/Edit rule LOVs, saved matching, blank Edit preservation and
inclusive overlap checks using each row's literal BU selection. All initial
inputs stay blank. A changed row BU revalidates that row's retained values;
other rows retain their own BU contexts. Never silently clear or substitute
entered values. Preload only BUs whose
identity, Expenses access, complete selectors/history and native evidence have
passed the declared current-request workflow. Basic BU discovery alone does
not establish eligibility. Completely captured empty families remain empty.
Use `create_row_bu_workbook.py` and the [row Business Unit workflow](references/row-business-unit-workbook.md).
Selecting an included BU requires no skill rerun. Data is a generation-time
snapshot; fresh reference/history and native-baseline checks still precede
import. Older global-selector, catalog-only and one-prepared-BU formats remain
readable; new customer workbooks use the per-row layout.
Use roomier base widths: Operation 12, Business Unit 28, each Name 32 and each
date 14. Keep unused columns O:XFD hidden, and freeze the first two rows and
context columns A:B. Fit A1:N2 with native Excel Zoom to Selection when
preparing the opening view; save the measured view rather than requiring a
fixed zoom percentage. This command refits on demand. A saved XLSX zoom does
not automatically adapt when the window is resized.
Earlier flat, stacked single-sheet, separate-BU-tab and four-tab customer files remain readable.
Generation retains up to 500 supplied assignments per family without truncation.
Mark Operation, Business Unit and each group's Name and Start Date with an asterisk;
use peer yellow fill for missing required inputs and brown-red text with peach
fill for actual invalid nonblank values. Keep feedback specific to the affected
field: valid Operation, Business Unit and Name values remain neutral when dates
conflict. Start Date carries identity, duplicate, overlap and current-date
failures; an optional blank End Date stays neutral. Native entry controls,
complete-history checks and intake validation retain their existing rules.
Create Name choices use the current selector; Edit choices use complete verified
history. Bind each group's choices to its family and the row's exact Operation
and Business Unit; an unprepared unit or invalid operation exposes no Name choices.
Each row can select any completely preloaded BU without rerunning the skill.
Overlap and duplicate-key comparisons include BU and family, so equal periods
in different BUs are allowed. A BU outside the prepared set needs fresh preparation.
Keep date guidance in formats and short fixed field-specific Excel error alerts,
following the peer Expenses workbook pattern. Skill intake returns an ordinary
validation error with a concise explanation of the actual conflicting periods
and shared dates. Retain the existing layout and highlighting; native alerts
provide fixed guidance.
Legacy unmarked workbooks remain readable.
Use the [validation coverage matrix](references/validation-coverage.md) when
explaining the implemented workbook rules. Complete verified history is retained
in a hash- and evidence-bound validation context. The default classic_ui mode
checks Create dates against today, existing Edit identities, locked ended rows,
duplicates and inclusive cross-row/history overlaps; fsm_migration is an explicit
historical-date mode. Preserve blank Edit End Dates, including a saved finite end.
Automatic previous-row closing remains an explicit reviewed Edit plus Create;
never infer a closing date.
Excel Stop alerts support entry sequencing; field-specific highlights and intake
checks still catch pasted/deleted values and incomplete or overlapping rows.
The reader accepts only exact owned ValidationData formulas and their AV references; input
and ReferenceData formulas remain rejected, and caches never become input data.
TODAY uses the Excel/local runtime date. Source review and local/native tests do
not certify current target clock behavior or every deployed Classic UI rule.

The native receipt child parent column identifies the RECEIPT family. The other
three native child signatures require the parent name, RuleSetType and
EffectiveStartDate headers; their `Name` maps to normalized RuleName. Their
definition children are not assignment input. Generic tables must identify their
family explicitly. Operations must come from the
current request or an explicit Create/Edit column. Conflicting values, wrong
datatypes, ambiguous date spellings and unsupported families fail before any
partial intake result. Blank Edit end dates remain absent and preserve setup;
no clearing token is supported. Parent reference columns and MigrationFlag stay
in source evidence and never become extra business prompts or arbitrary writable
inputs. Resolve the template/type composite parent BU and rule name from that
evidence and the target before package writing; normalized RuleName alone does
not disambiguate same-name roots. All families still require their qualified
reference/history and import preparation gates.

Read `references/package-contract.json` for the native receipt export structure.
`scripts/fsm_snapshot.py` validates the exact root files, CSV headers, metadata
task/environment/release, parent-child paths and relationships, and native
YYYY/MM/DD dates. `read_snapshot` requires a compatible header-only template and
current-data package. It retains audit/source fields separately from normalized
assignment inputs. Its output explicitly has `complete_history: false` and
`import_ready: false`; it is a reader, not a package writer or approval receipt.
Native files must be regular files without symlink components or traversal;
the reader bounds reads to 20 MB before parsing. The workflow still selects
approved exports inside the active project. `include_baseline_bytes=True`
retains the exact inspected baseline bytes for offline candidate preparation;
leave it off for JSON evidence. Never serialize retained setup bytes into logs.

Read [source boundaries](references/source-boundaries.md) before using
`scripts/assignment_semantics.py`. The tested helpers validate normalized
references for all four shared-entity types, canonical dates, inclusive overlap and blank
Edit preservation. They do not authorize imports or establish complete task
coverage. Never call these helpers a completed intake or package adapter.

For already mapped RECEIPT rows, `missing_input_questions` collects missing
Business Unit, receipt rule and start date across the entire request. Present
those open-ended questions together. Source-only fields and optional end dates
do not generate questions. Explicitly unsupported families stop the whole batch
before receipt-specific questions. An absent family in otherwise recognized
assignment data joins all other missing supported input questions; never infer it.
Reuse only answers supplied for this
request; the helper stores no decisions between calls.

Empty batches and records without named fields fail before customer questions.
The overlap guard requires an explicit Boolean completeness marker; text such
as `"false"` cannot satisfy it. That local marker does not replace the qualified
history lookup and its provenance.

`match_operation` checks an explicit Create or Edit against normalized BU/type
history after target-tenant reference resolution. Reject duplicate matches,
Create collisions, unmatched edits and same-key rule conflicts. It does not
verify baseline freshness, history completeness or CSV/package keys. Keep those
workflow gates before execution.

`package_identity` separately exposes the receipt seed child key (Business Unit,
start date, parent rule). It rejects other families; use their native composite
parent contracts. The entity key excludes the rule, so a different rule can
have a different package key while still conflicting with an existing entity.
Never use package-key absence alone to authorize creation or reassignment.

For an offline combined preview, `reconcile_assignments` accepts explicit
operation/assignment changes and qualified complete history for every requested
Business Unit/type. It
replaces edited rows once, preserves retained identifiers and unrelated fields,
rejects duplicate targets and source-only inputs, and checks the final batch for
overlap. Closing an existing interval and creating its successor can appear in
either input order. No partial result is returned on failure. Its proposed
inventory is not an FSM CSV, import package or live verification result.

`scripts/reference_checks.py` evaluates only Core-captured basic Business Unit
identity responses. It requires matching environment provenance, complete
pagination, one exact name, a positive integer ID (including its canonical
decimal-string representation returned by Fusion) and a Boolean active flag.
It distinguishes authentication, transport and server failures from invalid
input; HTTP 500 never means an invalid BU. Discovery results with similar names
are not current-request choices. This check does not establish Expenses
eligibility, tenant-wide visibility or complete assignment history.

`reference_checks.crosscheck_rule_choices` separately checks all four
workflow-captured BU-specific Name selectors against validated native parents,
including the template/type composite BU and name key. Follow the separate
uncommitted selector assessment in `references/assignment-routes.md`; cancel
and verify preservation after capture. Keep raw UI provenance and baseline
hashes in the project. This helper returns labels rather than UI option indexes
and leaves import readiness false. It does not fill the unresolved composite
workflow-origin or final import-approval requirements by itself.

`reference_checks.crosscheck_assignment_history` checks workflow-captured history
against validated native evidence. For reference reads only, audit-selection
and template/type may use either qualified shared package when the complete
native inventory and parent/assignment contracts match. Retain the export's
actual task identity and hash; never relabel it as another task's export.
Candidate preparation still requires its exact owning-task template and fresh
baseline. Refresh shared-package evidence after an import before the next
candidate; this does not qualify a public history provider or expand scope.

It compares the four family inventories with the captured history. Follow the capture contract in
`references/assignment-routes.md`. It rejects another request, environment or
BU, stale/future observations, unbound UI bytes, missing/partial/filtered tables,
duplicate identities and disagreement with retained native assignments. Ended
rows omitted by exports remain in the captured history. The result returns a
copy of those records and their evidence hashes, with `import_ready: false`.
This local consistency check does not authenticate receipt origin, fetch history,
authenticate reference evidence or authorize import. The governing
workflow must verify the actual UI capture before using its enumeration claim.

Read [export authorization](references/export-authorization.md) when the receipt
service denies export. Successful FSM job submission alone does not establish
authorization to invoke the business object's service.

## Review-only native candidate preparation

`scripts/assignment_package.py::prepare_candidate` returns ZIP bytes and a
preservation manifest for one declared family. It does not write files, contact
Fusion or authorize import. Pass the owning task's exact compatible template
and baseline, explicit Create/Edit changes, and complete normalized history for
the requested BU/type scope. The workflow must verify freshness, history
provenance and selectable target rule references first; a caller completeness
Boolean alone supplies none of those external checks.

The helper checks native/history agreement, exact create/edit identities and
inclusive overlap through the semantic guards. It preserves every other member,
including metadata, definitions and related assignment families, byte for byte.
Preparation uses the same immutable baseline bytes that passed inspection;
it does not reopen the source path after validation.
Existing edited rows retain every native cell except an explicitly supplied
end date. Blank edits preserve the existing end date. An edit omitted from the
filtered native export is rejected rather than reconstructed from UI labels.
New rows retain exact parent keys, including the template/type parent BU.

New-row audit cells are left blank as in the template. Fusion populates them
on the qualified releases in references/live-qualification.json; EXPENSE_TYPE
also defaults MigrationFlag to true. These are server-owned values, never
customer questions or guessed audit identities. An unqualified release blocks
normal import until its behavior is separately verified. Candidate metadata remains original export provenance,
not an import-success receipt. The result always has `import_ready: false` and
lists outstanding qualifications. Use the declared project artifact workflow to
persist candidate bytes without overwriting sources, then complete shared
validation and the governed Data Loader workflow. The helper itself neither submits an import nor proves its success.

## Resource read order and readiness

Read [assignment family routes](references/assignment-routes.md) for the four
source-qualified owning tasks and the explicitly selected read-only BU detail
history assessment. Run that assessment only after its identity checks; do not
mark history verified until the deployed UI has been completely enumerated and
reconciled. `references/assignment-family-contracts.json` records native archive
structures from completed header-only templates for all four routes.
`scripts/assignment_routes.py` partitions explicitly typed requests by owning
task, without expanding mutation scope to related objects in an export.
`fsm_snapshot.read_snapshot(..., family=...)` validates each owning task's full
native package, including retained related families, composite parent references
and assignment dates. It always leaves import readiness and complete history
false. Import execution is delegated to Core after these preparation checks.
The receipt task identity and CSV package scope are unchanged.

Before evaluating task rules, load the execution guide returned by the governed
rule planner, then ora-resource/ora_input_validation.md,
ora-resource/ora_reference_lookups.md, ora-resource/ora_design_enforcement.md
and ora-resource/ora_error_handling.md. The generated
ora-resource/ora_rule_registry.json classifies the supplied local UI/export
context at its reference node. Ready authoring does not mean a specific customer
request passed: absent, stale or inconsistent runtime evidence must fail the
node. No guessed public endpoint, completeness flag or waived customer gate
may replace the declared assessment.

## Preflight

Before any external operation, verify the selected project, exact environment
origin and authenticated account, task/catalog CSV support and declared route.
For a new customer request, obtain a fresh Core OAuth login through the intended
account's verified browser session and record its identity provenance in the
project without token contents. Reuse that cache only within the same request
and verified account context. The Core cache fingerprint separates issuer,
client, target and scope, not Fusion usernames: a UI account switch does not
change an existing token's actor. After any switch or uncertain identity, stop
and renew through Core before the next external call. Never infer a cached
token's actor from the currently displayed UI user or set an author override.
Require the operation's prerequisites and current approval where applicable.
Validate source/destination containment, overwrite protection, compatible native
headers, metadata, parent links and release qualification. For import, verify
the active same-environment Run Book, UCM/Data Loader authorization and fresh
reference/history provenance. Stop before side effects on a failed check;
classify the failure and retain redacted diagnostics in the project. Core owns
authentication, transport and submission; no task helper bypasses these gates.

## Customer execution steps

1. Inspect supplied files as data and map supported fields directly. Collect all
   unresolved supported business mappings together before asking questions.
2. Select the exact target and current request ID/window. Through Core, verify
   every included active BU identity; through the declared isolated FSM UI
   assessment, verify each BU's Expenses access and capture complete history
   and exact rule choices. Basic discovery alone does not establish this scope.
3. Obtain compatible exact owning-task templates and fresh full baselines through
   the approved export workflow. Reconcile UI/native evidence with
   prepare_workbook_model once per included BU. Generate the blank dynamic
   customer workbook through create_row_bu_workbook.py with the complete
   bundle, leaving every row's BU blank. Persist choices, full-date provenance and
   all model bindings in the project before delivery or candidate preparation.
4. Reverify every used BU at pre-import. Partition workbook policy checks by its
   exact BU and combine only fully reviewed changes and requested-BU histories.
   Reconcile Create/Edit keys and inclusive intervals. Prepare one family per
   candidate; preserve definitions, children, identifiers, other assignments and
   metadata. Require a qualified release and verify its manifest gaps.
5. For overlapping audit-selection/type packages, refresh the later baseline
   after the preceding import. Never batch independently prepared stale packages.
6. Select the generated owning-task context and run shared setup/reference
   validation, then Core Data Loader. Evaluate captured nativeSources only at
   Task Hook, against the reviewed intent and preparation evidence; do not
   reread the candidate for that evaluation. No readiness override is part of
   the normal customer workflow.
7. Show Core's immutable final preview verbatim and wait for contextual approval.
   Submit once through that retained process. Report accepted identifiers,
   monitor when requested, retrieve logs and verify terminal status and errors.
8. Verify saved dates/rules and unrelated values in FSM. A post-import export
   verifies full retained rows and server-owned fields where UI cannot. Report
   partial success and unavailable visibility precisely. No access provisioning,
   alternate import route, automatic resubmission or UI save is included.
