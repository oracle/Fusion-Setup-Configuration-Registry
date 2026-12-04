---
skill_id: "erp.financials.collections.manage-collections-scoring"
name: "Manage Collections Scoring Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Collections Scoring under the Collections functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Collections"
functional_area_code: "FIN_COLLECTIONS_DEPLOYED"
task_code: "ORA_IEX_MANAGE_COLLECTIONS_SCORING"
task_name: "Manage Collections Scoring"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/collections/manage-collections-scoring/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/collections/manage-collections-scoring/current/"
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
  - "Creates new offline candidate and evidence files through its task-local adapter; no Fusion call."
required_privileges: []
---

# Manage Collections Scoring Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Collections Scoring` under `Collections`.

## Setup Task Skill Contract

- task_code: `ORA_IEX_MANAGE_COLLECTIONS_SCORING`
- task_name: `Manage Collections Scoring`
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

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Collections Scoring` under `Collections`.

## Setup Task Metadata

- Task name: `Manage Collections Scoring`
- Task code: `ORA_IEX_MANAGE_COLLECTIONS_SCORING`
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
- Setup task name: `Manage Collections Scoring`
- Setup task code: `ORA_IEX_MANAGE_COLLECTIONS_SCORING`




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


## Scoring Operation and Evidence Contract



<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: ORA_COLLECTIONS_SCORING_COMPONENTS::EnabledFlag, ORA_COLLECTIONS_SCORING_COMPONENTS::ORA_IEX_SCORE.ScoreName, ORA_COLLECTIONS_SCORING_COMPONENTS::ScoreCompName, ORA_COLLECTIONS_SCORING_COMPONENTS::ScoreCompWeight, ORA_COLLECTIONS_SCORING_OBJECT_FILTER::ActiveFlag, ORA_COLLECTIONS_SCORING_OBJECT_FILTER::EntityName, ORA_COLLECTIONS_SCORING_OBJECT_FILTER::ORA_IEX_SCORE.ScoreName, ORA_COLLECTIONS_SCORING_OBJECT_FILTER::ObjectFilterName, ORA_COLLECTIONS_SCORING_OBJECT_FILTER::ObjectFilterType, ORA_COLLECTIONS_SCORING_OBJECT_FILTER::SelectColumn, ORA_IEX_SCORE::EnabledFlag, ORA_IEX_SCORE::JtfObjectCode, ORA_IEX_SCORE::OutOfRangeRule, ORA_IEX_SCORE::ScoreDescription, ORA_IEX_SCORE::ScoreName, ORA_IEX_SCORE::ScoreRangeHigh, ORA_IEX_SCORE::ScoreRangeLow, ORA_IEX_SCORE::ValidFromDt, ORA_IEX_SCORE::ValidToDt, ORA_IEX_SCORE::WeightRequired, ORA_IEX_SCORE_COMPONENT_DTL::NewValue, ORA_IEX_SCORE_COMPONENT_DTL::ORA_COLLECTIONS_SCORING_COMPONENTS.ScoreCompName, ORA_IEX_SCORE_COMPONENT_DTL::ORA_COLLECTIONS_SCORING_COMPONENTS.ScoreCompWeight, ORA_IEX_SCORE_COMPONENT_DTL::ORA_IEX_SCORE.ScoreName, ORA_IEX_SCORE_COMPONENT_DTL::RangeHigh, ORA_IEX_SCORE_COMPONENT_DTL::RangeLow, ORA_IEX_SCORE_COMPONENT_DTL::Value, ORA_IEX_SCORE_COMP_PARAM::Code, ORA_IEX_SCORE_COMP_PARAM::Description, ORA_IEX_SCORE_COMP_PARAM::ORA_COLLECTIONS_SCORING_COMPONENTS.ScoreCompName, ORA_IEX_SCORE_COMP_PARAM::ORA_COLLECTIONS_SCORING_COMPONENTS.ScoreCompWeight, ORA_IEX_SCORE_COMP_PARAM::ORA_IEX_SCORE.ScoreName, ORA_IEX_SCORE_STATUS::DelStatus, ORA_IEX_SCORE_STATUS::ORA_IEX_SCORE.ScoreName, ORA_IEX_SCORE_STATUS::ScoreValueHigh, ORA_IEX_SCORE_STATUS::ScoreValueLow -->
<!-- fscr-update-fields: ORA_IEX_SCORE::EnabledFlag, ORA_IEX_SCORE::ScoreDescription, ORA_IEX_SCORE::WeightRequired -->

## Source-Backed Task Behavior

- Create and update are supported task operations. The markers above declare field input roles supported by the reviewed 26D importer, declared keys and ADF write path. They do not qualify every value, default, clear request, seeded/shared target or cross-release outcome. Preserve explicit unsupported versus unresolved field classifications. Do not describe this task as create-only or limit ordinary operations for test convenience.

- Use the six task-owned resources in this order: ora_input_validation.md, ora_reference_lookups.md, ora_dependency_readiness.md, ora_defaulting_rules.md, ora_design_enforcement.md, ora_error_handling.md. Compile and validate ora_rule_registry.json before a governed Data Loader handoff. Reachable TBD contracts stop affected execution; do not override them merely because a descriptor or ZIP exists.

- The task owns formula configuration and its component selections, details, parameters, object filter and transaction-status rows as one scoped aggregate. Existing component definitions are references; changes to their SQL/functions/metadata belong to Manage Collections Scoring Data Points and require that task's own scope. Do not accept arbitrary executable expressions or a direct database write as a substitute task route. Unknown capabilities remain unresolved rather than becoming product prohibitions.

- Resolve the exact formula and full child hierarchy. A supplied CSV blank is not omission. For a narrow update, bind a fresh baseline and preserve unchanged values/rows. Component weight participates in CSV parent references even though backend component identity excludes weight; preserve identical serialized tuples throughout descendants. Do not infer numeric-ID identity, rename, physical delete, arbitrary child replacement or package-wide rollback.

- Root EnabledFlag and WeightRequired have fixed Y/N value contracts. Reference preflight may use explicitly authorized local setup, lookup and metadata snapshots for the selected environment. Match exact transported identities, scoped codes and view/column pairs, preserving language/application/set or metadata-owner context. Require fresh evidence before import; an unobserved value requires fresh or expanded evidence rather than a permanent invalid-value verdict. Do not invent a public endpoint, freeze customizable lookups to observed examples, or require customer database access. Operation-specific defaults, clearing and other unevidenced field behavior remain restricted. A non-key business field with an explicitly unresolved update contract can use only the active governed application-validation journey: disclose the exact unknown, obtain field/operation-bound informed acceptance, run known checks, and retain fresh baseline/design/candidate approvals. Key, audit, ownership and known-invalid controls cannot be waived. An unlisted create field remains blocked until its field contract is established. Sources: SRC-USER-SCORING-SNAPSHOT-AUTHORITY-20261119; SRC-USER-SCORING-LOOKUP-SNAPSHOT-AUTHORITY-20261119.

- Parameter-bearing scoring creation/update requests and component-specific Parameter Code/Value qualification are deferred for this commit by explicit user decision. They remain future qualification work. Their semantics remain unresolved; retain the runtime rejection of unqualified parameter writes and do not invent parameter codes, values or a lookup. This deferral is not a claim that Oracle prohibits parameters. A request with no parameter change continues through every other applicable gate. Header-only parameter members and unchanged carried-forward parameter rows remain part of package integrity and preservation. Field allowlists and ownership are unchanged. The two historical parameter-only BLOCKED campaign outcomes remain unchanged and are recorded as deferred work for this commit, not converted to PASS or N/A. Sources: SRC-USER-SCORING-PARAMETER-BLOCKING-SCOPE-20261119; explicit user decision to defer parameters for the current commit, superseding the earlier out-of-scope disposition.

- Run Book owns task input/orchestration; core.data-loader owns payload/package processing, preview, approval and Fusion writes. This task's offline runtime is not an import client. Route exports through shared.setup-export.task-level-export and validation through the declared shared validators. No read-only endpoint or public resolver is invented from an internal class name.

- The available migration evidence is 27A-marked and structurally maps to the reviewed 26D model; it does not establish deployed behavioral parity or native 26D qualification. Production score execution is distinct from saving/migrating a formula: component eligibility, effective dates, BU policy context, object universe and applicable feature path require independent verification. Do not claim a business score from the UI sample or synthetic arithmetic.

- Child create inputs additionally include component ScoreCompWeight; status ScoreValueLow and ScoreValueHigh; detail Value and NewValue; parameter Description. Weight, both status bounds and NewValue are required on supplied child creation. Validate the declared weight interval 0.01 to 1 and status low <= high; numeric detail mappings are the qualified expression subset. Detail Value and parameter Description are optional model inputs. Required omission, optional omission and excluded metadata are distinct tests. Parent/reference readiness and clearing/default contracts remain separate. Source: SRC-26D-CHILD-CREATE-FIELD-TRACE.

- Before writing a candidate ZIP and during independent candidate validation, check the supplied CSV parent closure. Root references must match an included ScoreName; detail/parameter component references must match the included component's exact serialized formula name, component name and weight. Reject missing/duplicate parents and numeric spelling mismatches. The converter concatenates strings; this task additionally rejects distinct tuple aliases that could bind to the wrong parent. That conservative preflight guard is not a claim that Oracle detects every collision. The guard adds no parent rows or business values, and a child-only candidate lacking its required parent closure is blocked. Source: SRC-BIN-26D-CSV-PARENT-LINKS; SRC-LOCAL-SCORING-PARENT-PREFLIGHT. Complete target/reference and live lifecycle qualification remain separate.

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
`scripts/guarded_task_export.py --task-code ORA_IEX_MANAGE_COLLECTIONS_SCORING --project-id <project_id>
--expected-username <selected-account> <normal Shared export arguments>` and
`scripts/guarded_data_loader.py --task-code ORA_IEX_MANAGE_COLLECTIONS_SCORING --project-id <project_id>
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
