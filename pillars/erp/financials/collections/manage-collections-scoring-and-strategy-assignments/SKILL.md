---
skill_id: "erp.financials.collections.manage-collections-scoring-and-strategy-assignments"
name: "Manage Collections Scoring and Strategy Assignments Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Collections Scoring and Strategy Assignments under the Collections functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Collections"
functional_area_code: "FIN_COLLECTIONS_DEPLOYED"
task_code: "ORA_IEX_MANAGE_COLLECTIONS_SCORING_AND_STRATEGIES_ASSIGNMENTS"
task_name: "Manage Collections Scoring and Strategy Assignments"
parent_skill_id: "erp.financials.collections"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "1.1.0"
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
  - "erp.financials.collections"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/collections/manage-collections-scoring-and-strategy-assignments/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/collections/manage-collections-scoring-and-strategy-assignments/current/"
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
side_effects: []
required_privileges: []
---

# Manage Collections Scoring and Strategy Assignments Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Collections Scoring and Strategy Assignments` under `Collections`.

Local adapter output creation requires directory-relative `open` and `mkdir`,
`O_DIRECTORY`, and `O_NOFOLLOW`. Platforms without these protections stop before
creating output files or directories; there is no portable path-based fallback.
Use a supported runtime for reports and candidate ZIP generation. Existing files,
linked paths, and parent traversal are rejected.

## Setup Task Skill Contract

- task_code: `ORA_IEX_MANAGE_COLLECTIONS_SCORING_AND_STRATEGIES_ASSIGNMENTS`
- task_name: `Manage Collections Scoring and Strategy Assignments`
- parent_skill_id: `erp.financials.collections`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Collections`
- functional_area_code: `FIN_COLLECTIONS_DEPLOYED`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Collections Scoring and Strategy Assignments` under `Collections`.

## Setup Task Metadata

- Task name: `Manage Collections Scoring and Strategy Assignments`
- Task code: `ORA_IEX_MANAGE_COLLECTIONS_SCORING_AND_STRATEGIES_ASSIGNMENTS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `Collections`
- Setup task name: `Manage Collections Scoring and Strategy Assignments`
- Setup task code: `ORA_IEX_MANAGE_COLLECTIONS_SCORING_AND_STRATEGIES_ASSIGNMENTS`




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

Use the parent functional-area skill `erp.financials.collections` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.


## Source-Backed Task Behavior

Apply [Assignment UI parity and recovery](references/assignment-ui-parity-contract.md)
for changed EndDate calendar context, enabled business-scope duplicate checks,
evidence-backed predelinquent currency omission, and verified-state reverse
updates. These offline checks do not establish a prior import's SQL cause or
an unknown rollback's live outcome.

The mandatory EO BuId, ProfileClassId, ScoreFormulaId and StrategyGroupId map
through the import hook to Name, Name1, ScoreName and GroupName. New portable
create input must supply these four names as well as the existing key, business
level and start date. Predelinquent intent retains its additional conditional
requirements. UI-only defaults or synthetic identities are not inferred for an
omitted import reference. Existing rows may retain blank exported reference names
on unrelated updates; do not populate or reinterpret them as new master data.

For supplied references and BU/profile/business-level/date/predelinquent-context
changes, enforce the effective-row proof contract in ora_reference_lookups.md.
Renew affected retained-reference checks and bind evidence to exact field, value,
operation, environment, baseline and context. A source-mapped date predicate is
verified by the owner; no formula-date-spans-assignment restriction is invented.
Unrelated EnabledFlag or DFF-only updates preserve unrequested references.

Before assignment preview, load [dependency readiness](ora-resource/ora_dependency_readiness.md)
and [reference lookups](ora-resource/ora_reference_lookups.md), then evaluate
ASSIGN-DEPENDENCIES in the compiled task plan. Verified missing scoring formulas,
strategy groups or profile classes return an exact catalog-task handoff to the
active durable workflow; unavailable or ambiguous checks return an evidence blocker.
Keep the complete parent request for continuation after verified prerequisite
completion. Assignment approval does not authorize prerequisite creation. The
automated owning skill must be available, collect its required design inputs, and
use its applicable approval and Core execution workflow. Customer Profile Classes
creation is an explicit manual user step when requested: guide the user to Manage
Receivables Customer Profile Classes, retain the parent request, and wait for
manual completion plus fresh exact-profile existence and eligibility verification.
No automated Profile Classes package is required for that manual route. A user
completion statement alone does not make the dependency ready. Resume with fresh assignment
and reference evidence and fresh candidate approvals. This task does not implement
a prerequisite creator or execute another task from a terminal node.

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::BusinessLevelCode, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::EnabledFlag, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::EndDate, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::GroupName, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::GroupName1, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::GroupName2, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::GroupName3, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::HighSegmentAmount, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::HighSegmentCurrencyCode, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::LowSegmentAmount, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::LowSegmentCurrencyCode, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Name, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Name1, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::PredelinqAmount, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::PredelinqCurrencyCode, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::PredelinqDays, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::PredelinqFlag, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::ScoreName, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::StartDate, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::StrategyAssignMatrixName, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::AttributeCategory, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute1, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute2, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute3, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute4, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute5, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute6, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute7, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute8, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute9, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute10, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute11, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute12, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute13, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute14, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute15 -->
<!-- fscr-update-fields: ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::BusinessLevelCode, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::EnabledFlag, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::EndDate, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::GroupName, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::GroupName1, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::GroupName2, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::GroupName3, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::HighSegmentAmount, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::HighSegmentCurrencyCode, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::LowSegmentAmount, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::LowSegmentCurrencyCode, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Name, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Name1, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::PredelinqAmount, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::PredelinqCurrencyCode, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::PredelinqDays, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::PredelinqFlag, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::ScoreName, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::StartDate, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::AttributeCategory, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute1, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute2, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute3, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute4, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute5, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute6, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute7, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute8, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute9, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute10, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute11, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute12, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute13, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute14, ORA_IEX_STRATEGY_ASSIGNMENT_MATRIX::Attribute15 -->

Evidence: refreshed PT source label FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261102.1801.S; deliverable 26.10. Target export observed 27A; deployed compatibility remains unverified. SRC-ADE-REFRESH-VERIFIED and SRC-DEVELOPER-HELPER-CONFIRMATION establish source applicability and trusted framework results; helper internals were not independently reviewed.

- Create and update target the primary assignment matrix entity through the FSM import hook; the portable AltKey is StrategyAssignMatrixName. Preserve that key and fields outside approved update intent. Physical delete is unverified. Sources: SRC-VIEW-MANAGESEGMENTSERVICEAMIMPL-JAVA and SRC-VIEW-STRATEGYASSIGNMENTMATRIXEO-XML.
- BusinessLevelCode uses the task UI choices PARTY (Customer), IEX_ACCOUNT (Account), and IEX_BILLTO (Site). Transaction is outside that task UI choice set; the import hook has no independently reviewed enumeration rejection. Sources: SRC-VIEW-BUSINESSLEVELVVO-XML and SRC-VIEW-IEXLOOKUPTYPESD-XML.
- BU, profile class, scoring formula and strategy group names map to internal IDs through trusted framework lookup results. Verify target existence and eligibility separately; do not infer enabled/date/category/level/BU-set eligibility from master-name resolution. Sources: SRC-VIEW-MANAGESEGMENTSERVICEAMIMPL-JAVA and SRC-DEVELOPER-HELPER-CONFIRMATION.
- Supplied low/high segment amounts must be positive, paired with their groups, and ordered high greater than low. StartDate must not exceed EndDate when both are supplied. Sources: SRC-VIEW-STRATEGYASSIGNMENTMATRIXEOIMPL-JAVA.
- PredelinqFlag Y requires a non-sentinel BU, positive predelinquent amount and days, and a predelinquent strategy group. Days use the source decimal type without an invented integer-only restriction. Sources: SRC-VIEW-STRATEGYASSIGNMENTMATRIXEOIMPL-JAVA and SRC-VIEW-STRATEGYASSIGNMENTMATRIXEO-XML.
- EnabledFlag has EO default N, but blank CSV default application is unverified. PredelinqFlag defaults and -1 sentinel IDs are UI-specific evidence; do not inject them into FSM inputs. Sources: SRC-VIEW-STRATEGYASSIGNMENTMATRIXEO-XML and SRC-VIEW-PREDELINQSTRATEGYASSIGNMENTMATRIXUIVO-XML.
- The UI derives segment currencies from the BU primary ledger; the FSM hook does not. Serialize approved, verified currency intent explicitly. Source: SRC-VIEW-SECUREDBUSINESSUNITVVO-XML.
- AttributeCategory and Attribute1 through Attribute15 are conditional mapped create/update columns with raw precision150. Supplied DFF intent requires exact assignment DFF/environment/effective context-to-column evidence. Global-only values use verified global columns without an invented context. Omitted DFFs preserve existing values on unrelated updates. Requiredness, value-set and blank/clear eligibility remain separate; retain the exact governed update-validation option without relabeling it verified. Sources: SRC-VIEW-STRATEGYASSIGNMENTMATRIXEO-XML and SRC-VIEW-DESCRIPTIVEFLEXFIELDSD-XML.
- UI duplicate/date/disabled-state checks are not independently established FSM restrictions. The duplicate date predicate includes OR; expose that uncertainty without inventing general overlap or precedence rules. Source: SRC-VIEW-MANAGESEGMENTMATRIXBEAN-JAVA.
- Use the six ora-resource files and their compiled graph before design preview. Exact feature activation, target references and predelinquent processing prerequisites require environment verification. No source snapshot proves deployed qualification. Sources: SRC-ADE-REFRESH-VERIFIED and SRC-HELP-SEGMENTS-26D.

## Standalone offline runtime

Version 1.1.0 packages the offline runtime within this Collections task. No
additional package-runtime installation is required. CLI flags, task-specific
field/operation and reference/DFF rules remain in force. Existing files and
linked output paths are rejected; platforms without safe directory-relative
no-follow creation stop before output processing. Already-satisfied build and
determinism requests return successful NO_OP without a candidate ZIP.
This packaging change grants no live execution or qualification authority.

## Required Collections consumer boundary

The Collections parent supplies the task-bound consumer helpers in
`../scripts/consumer_security.py` and `../scripts/consumer_security_support/`.
Ship/install that declared parent dependency with this task; missing or linked
helpers stop the workflow. This is consumer policy, not an authentication,
transport, package-processing or approval service.

For the selected existing project, use `scripts/guarded_fsm_adapter.py
--project-id <project_id> -- <normal offline adapter arguments>` for manifest,
normalize, build, validate, determinism, rollback and reconcile. The underlying
`fsm_task_adapter.py` remains the unchanged business/package implementation,
not the workflow entry point. Explicit source files may be external but must be
canonical single-link regular files. Outputs stay in fresh pinned directories
under that project's artifacts/exports; retain the returned guarded artifact
paths. Unsupported safe-directory platforms stop without fallback.

After the normal router/Run Book selection and approvals, use
`scripts/guarded_task_export.py --task-code ORA_IEX_MANAGE_COLLECTIONS_SCORING_AND_STRATEGIES_ASSIGNMENTS --project-id <project_id>
--expected-username <selected-account> <normal Shared export arguments>` and
`scripts/guarded_data_loader.py --task-code ORA_IEX_MANAGE_COLLECTIONS_SCORING_AND_STRATEGIES_ASSIGNMENTS --project-id <project_id>
--expected-username <selected-account> <native-command> -- <native arguments>`.
The native commands are validate_data_load_file, upload_and_initiate and
get_data_load_info. No tokens are accepted on the CLI. Every in-memory token,
including refreshes, must resolve through the public Core identity boundary to
the selected account before protected business calls. Native preflight and
Task Hook approval still bind the exact artifact, task, actor and target.
Do not call the unrestricted exporter/loader as a fallback.

These guards do not enable a blocked operation, qualify unresolved fields or
dependencies, bypass native validation, add a retry or authorize an import.
Core retains the token cache: effective-user cache binding remains a separate,
open dependency qualification. No global Core cache guarantee is inferred.
