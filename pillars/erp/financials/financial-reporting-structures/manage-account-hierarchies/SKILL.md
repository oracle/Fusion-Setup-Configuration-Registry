---
skill_id: "erp.financials.financial-reporting-structures.manage-account-hierarchies"
name: "Manage Account Hierarchies Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Account Hierarchies under the Financial Reporting Structures functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Financial Reporting Structures"
functional_area_code: "ORA_ASK_FIN_REPORTING_STRUCT"
task_code: "GL_MANAGE_ACCOUNT_HIERARCHIES"
task_name: "Manage Account Hierarchies"
parent_skill_id: "erp.financials.financial-reporting-structures"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FBDI"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "0.2.9"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "hierarchy_source"
  - "hierarchy_intake_mode"
  - "hierarchy_metadata"
  - "label_prefix"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "normalized_hierarchy_review"
  - "generated_hierarchy_csv_preview"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
uses_core:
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/financial-reporting-structures/manage-account-hierarchies/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/financial-reporting-structures/manage-account-hierarchies/current/"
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
  - "Creates a verified temporary hierarchy-only ZIP outside the repository/project; supplied source files and existing outputs are preserved."
required_privileges: []
---

# Manage Account Hierarchies Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Account Hierarchies` under `Financial Reporting Structures`.

## Setup Task Skill Contract

- task_code: `GL_MANAGE_ACCOUNT_HIERARCHIES`
- task_name: `Manage Account Hierarchies`
- parent_skill_id: `erp.financials.financial-reporting-structures`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Financial Reporting Structures`
- functional_area_code: `ORA_ASK_FIN_REPORTING_STRUCT`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FBDI`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Account Hierarchies` under `Financial Reporting Structures`.

## Setup Task Metadata

- Task name: `Manage Account Hierarchies`
- Task code: `GL_MANAGE_ACCOUNT_HIERARCHIES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FBDI`
- Business Object: ``

## FBDI Scope and Routing

This skill operates under **Financials** (`XLE_FINANCIALS_JUR`). When selected,
carry that offering into downstream project and Run Book context, subject to
the existing effective-catalog validation. If offering resolution occurs
before this skill is loaded, follow the router's existing clarification
process. Do not override an explicit offering or existing project scope.

Classify export requests separately from hierarchy preparation, validation,
and FBDI create or manage operations. For an explicitly requested setup export,
delegate to `shared.setup-export.task-level-export` with the exact task code
`GL_MANAGE_ACCOUNT_HIERARCHIES`. That skill owns catalog checks, authentication,
template/spec versus setup-data selection, execution gates, and persistence
under the current project's `exports/` folder. Do not run the hierarchy-import
rule graph for an export or treat an exported FSM package as native FBDI input.

For hierarchy preparation and imports, follow the FBDI contract below. This
route does not use FSM import. Validate setup data through
`shared.validation.setup-data-validator` and reference data through
`shared.validation.reference-data-validator`, using this task's declared rules.

Accept a headerless `GlSegmentHierInterface.csv`, a ZIP containing that
member, controlled hierarchy prose, a Markdown adjacency table, or a
hierarchy image or screenshot as a candidate. A ZIP may also contain
`GlSegmentValuesInterface.csv`, but this task ignores that member. It must
never create, package, or submit a values-interface member.

Route every import exclusively through `core.data-loader`, including its FBDI
support. That route owns immutable package preview, approval evidence,
approved-hash verification, upload, submission, and monitoring. Do not invoke
`core.data-loaders/fbdi-loader` or its scripts, FSM, the Fusion UI, UCM, ERP
Integrations, or ESS directly or indirectly from this skill.

## FBDI CSV Contract

Parse data rows without a header in this exact order:

| Position | Field |
|---|---|
| 1 | Value Set Code |
| 2 | Tree Code |
| 3 | Tree Version Name |
| 4 | Tree Version Start Date |
| 5 | Tree Version End Date |
| 6 | Value |
| 7 | Parent |
| 8 | Level |
| 9 | Label Short Name |
| 10 | Sort Order |

Positions 5, 9, and 10 may be empty. A final delimiter with an empty or
whitespace-only eleventh field is valid and must be discarded; populated
overflow fields are invalid. Generated dates are written as `YYYY/MM/DD`;
validate supplied dates without rewriting direct-input bytes. Keep the user
provided row order and any supplied sort order. The FBDI control file
supplies `STATUS_CODE=NEW`, `OBJECT_VERSION_NUMBER=1`, load-request, and audit
columns; never add them to the ten-field CSV.

Create the verified package only as:

```text
glsegmentvaluesandhierarchy.zip
└── GlSegmentHierInterface.csv
```

The approved execution binding is `JobName=oracle/apps/ess/financials/generalLedger/programs/masterData,LoadSegValAndHierData`, `DocumentAccount=fin$/generalLedger$/import$`, `ParameterList=#NULL`, and `JobOptions=#NULL`. Do not discover or alter these defaults through a failed live import.

## Native ZIP Preparation and Handoff

Use the standard-library helper `scripts/prepare_account_hierarchy.py` for
local review calculations, CSV generation and ZIP preparation. Read
`references/local-preparation.md` for its structured input, Python 3.10+
Windows/macOS invocation, dry-run, review binding, limits and failure contract.
The helper consumes existing exact lookup evidence; it performs no live calls
and never approves or submits a load. Do not invoke it again inside Core's
Task Hook; evaluate that session's captured sources and evidence instead.
For new packages, prefer `--output-dir` with an existing approved transient
parent readable by Data Loader. The helper creates the run directory with
inherited Windows access. Do not create a cross-process handoff directory with
Python `tempfile.mkdtemp` or `TemporaryDirectory`; their Windows creator-only
permissions can prevent Data Loader from reading the ZIP. Keep the same final
path through Core capture and approval; never alter permissions after approval.

This pillar workflow prepares the temporary hierarchy-only ZIP before Data
Loader validation and hands it to Data Loader as native input. Data Loader
owns capture, validation, approval, and submission; this skill must not
persist its session state or submission copies.

A standalone `GlSegmentHierInterface.csv` is an accepted
intake source, but must not be passed directly to the Data Loader session:
its FBDI route is selected by ZIP input.

1. Complete the source-contract and exact value lookups. For generated-source
   input, obtain confirmation of the complete tree and ordered review table,
   then generate the headerless CSV. For direct CSV input, preserve the supplied
   bytes without relabelling, reordering, or recalculating levels.
2. Create `glsegmentvaluesandhierarchy.zip` in a controlled transient location
   readable by the process that will run Data Loader. Include exactly one
   root-level member, `GlSegmentHierInterface.csv`. For supplied ZIP input,
   validate and reuse it unchanged when it is already hierarchy-only; if it
   also contains a values-interface member, prepare a hierarchy-only ZIP from
   the selected hierarchy member without altering that member's bytes.
3. Reopen the ZIP from the loader's process context and check archive safety,
   the exact member name, CSV field counts, row count, and byte equality with
   the validated CSV. Keep package integrity evidence transient. A local
   readability or permission failure blocks handoff before upload.
4. Pass the ZIP path to `core.data-loader` with the exact Run Book task context,
   task name, and sequence. Let its native-ZIP session capture the bytes,
   resolve live FBDI metadata, evaluate task rules, and produce its approval
   preview. Do not guess a business-object discriminator from the CSV filename.
   Task rules validate readiness before this preview exists. Their successful
   terminal means ready for Data Loader validation, not approved for upload or
   submission. Data Loader alone obtains and enforces its preview-bound approval;
   do not request a separate pillar approval or require approval in preflight.
5. After approval, use the retained Data Loader session and its exact preview
   ID. Do not rebuild the ZIP or start a separate submission. Changes require
   cancellation, fresh validation, and fresh approval under Data Loader rules.
6. On accepted initiation, return the helper's initiation Markdown verbatim as
   the complete final response, following the Accepted initiation disclosure
   rule in `ora-resource/ora_error_handling.md`. Showing it only in commentary
   does not satisfy this requirement. Do not poll until the user requests status.

Keep native input preparation separate from Data Loader's in-memory captured
state and submission copies. Do not persist the temporary ZIP, captured state,
hashes, or approval records in the project workspace. Retain any
permitted CSV/review deliverables under this skill's existing artifact policy.
Remove only a temporary package created by preparation (`zip_created=true`)
after session completion or cancellation; never remove a supplied source ZIP;
if validation needs a fresh session, keep it available until recapture.

## Hierarchy Intake and Review

Classify the supplied source before processing it. A direct FBDI CSV or ZIP is
the pass-through mode. Preserve its row order, every field value, the literal
`None` root marker when supplied, optional blank fields, and sort order. Do
not normalize, relabel, recalculate levels, or otherwise transform a direct
FBDI candidate.

For generated-source mode, accept exactly one of these representations plus
the required hierarchy metadata: Value Set Code, Tree Code, Tree Version Name,
Tree Version Start Date, and optional Tree Version End Date.

1. Controlled prose with explicit statements such as `4000 is root`, `4001
   reports to 4000`, `4001 and 5000 report to 4000`, and `4000 is labelled
   MyParent1`.
2. A Markdown adjacency table with `Node`, `Parent`, and optional `Label Short
   Name` columns.
3. An image or screenshot of an indented outline or spreadsheet grid with one
   hierarchy node per populated row. Headerless grids may have skipped columns
   or a fixed far-right column for detail values.

Do not guess from pronouns, group names, ranges, unreadable cells, crossed
arrows, or multiple populated nodes in one visual row. Ask for a correction
when the source cannot be normalized unambiguously. Treat every node as text
so leading zeroes are preserved.

Normalize generated-source input into ordered rows containing at least Source
Order, Source Reference, Node, Parent, Visual Depth, Label Short Name, Label
Source, Generation From Root, Height To Leaf, Root Starting Level, FBDI Level, and Template
Position. Preserve the user's sentence, table-row, or image-row order as
Source Order; never reorder the review by level, parent, or node value.

For headerless visual outlines and grids, use the active ancestor chain in
`ora-resource/ora_input_validation.md` to infer parents from row order and
relative column positions. Empty column gaps do not introduce hierarchy
generations or FBDI template positions. Derive Visual Depth and Generation
From Root from the resulting parent links, retain the source row/column in
Source Reference, and present the inferred tree for the existing review
confirmation. Require one parent at most per node; stop on a missing parent,
duplicate node, cycle, or a branch with more than 30 parent edges.

For a visual template with Parent columns, retain its explicit Template
Position: ParentN maps to `FBDI Level = 31 - N`, and Value maps to Level 31.
For other generated-source formats, preserve any supplied Level or Template
Position and apply the generated-level calculation in
`ora-resource/ora_defaulting_rules.md` after exact SummaryFlag lookups. A
summary value with no current children is valid and must not trigger a Level
question merely because it has no children. Calculate one starting level for
each root's tree from its deepest summary depth, reserving Level 31 for detail
values. Calculate every summary level from that starting level plus Generation
From Root, so summary siblings receive the same level even when their branches
have different heights. Do not calculate each node's level from its own Height
To Leaf. Show the results in the complete tree-and-table review. Calculated levels remain subject
to that review confirmation. Do not add placeholder children or change the
value's SummaryFlag. This calculation does not change the direct-input CSV Level
contract of 1 through 31 or authorize rewriting supplied artifacts.

After the exact Value Set lookup, resolve every distinct hierarchy Value through
the read-only child Values lookup. Keep a supplied label unchanged. When the
exact returned SummaryFlag is Y and a generated-source value has no supplied
label, suggest `{label_prefix}{31 - FBDI Level}` when a label prefix is
provided; otherwise suggest `Parent{31 - FBDI Level}`. This applies only to
Levels 1 through 30. When SummaryFlag is N, do not suggest a label. A summary
value may have no descendants; this must never reject it, reclassify it as a
detail value, or suppress its calculated Parent label. Label suggestions require user review and are never
silently treated as user-supplied labels.

Show the hierarchy as an indented tree in a fenced `text` block, immediately
followed by the ordered normalized review table, before creating a CSV. Derive
both views from the same normalized rows. The tree must include every node and
parent-child link, preserve root and sibling order from Source Order, and keep
node text and leading zeroes intact. Include summary nodes with no current
children as supplied; do not add placeholder children. Tree indentation shows
the relationships, not FBDI levels. Keep levels and labels in the table.

The table must show Source Order, Node, Parent, Visual Depth, FBDI Level,
Label Short Name, and Label Source. For example, a small review tree can be:

```text
1000
├── 1001
└── 2000
    └── 2001
```

Ask once for confirmation of both views together. A relationship, level, or
label correction requires a refreshed tree and table before confirmation.
The user must confirm this complete review before a generated-source CSV
preview is created. This confirmation is separate from live import approval.
Keep the later Data Loader approval screen in its prescribed format; do not
append the tree or table to the session's verbatim approval Markdown.

Leave generated-source Sort Order blank. Retain Source Order for a future
sibling-sort feature, but do not derive or populate Sort Order in this skill
revision. Use the read-only lookup only to prove exact value existence and
obtain SummaryFlag and EnabledFlag; do not create, update, or delete values.

If both a direct FBDI artifact and a generated-source representation are
supplied, do not choose one or replace either. Require the user to identify
the authoritative source.

## Read Order

The hierarchy rule graph applies to preparation and import requests only.
Initial input validation checks supplied shape and topology. Exact reference
lookups follow, then resolved-length validation, dependency evidence checks,
generated defaults, design/review checks, and the handoff-readiness gate.
Apply generated defaults only in generated-source mode; direct inputs pass
through unchanged. For a preparation-only request, return the reviewed local
deliverables without requiring a loader session or live-submission approval.

1. `ora-resource/ora_input_validation.md`
2. `ora-resource/ora_dependency_readiness.md`
3. `ora-resource/ora_reference_lookups.md`
4. `ora-resource/ora_defaulting_rules.md`
5. `ora-resource/ora_design_enforcement.md`
6. `ora-resource/ora_error_handling.md`




## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`
- `hierarchy_source`
- `hierarchy_intake_mode`
- `hierarchy_metadata`
- `label_prefix`

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `normalized_hierarchy_review`
- `generated_hierarchy_csv_preview`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the parent functional-area skill `erp.financials.financial-reporting-structures` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
