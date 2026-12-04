---
skill_id: "erp.project-financial-management.project-foundation.manage-reporting-resource-breakdown-structures"
name: "Manage Reporting Resource Breakdown Structures Setup Task Guidance"
description: "Prepares governed native FSM inputs for single or bulk working reporting RBS creation and supported header-description or version Job Set updates; preserves unrelated setup and verifies saved state."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Foundation"
functional_area_code: "ORA_PJF_PROJECT_FOUNDATION_FA"
task_code: "PJF_MANAGE_REPORTING_RESOURCE_BREAKDOWN_STRUCTURES"
task_name: "Manage Reporting Resource Breakdown Structures"
parent_skill_id: "erp.project-financial-management.project-foundation"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP project financial management pillar team"
version: "0.4.8"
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
  - "configuration_blueprints"
  - "validation_results"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/manage-reporting-resource-breakdown-structures/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/manage-reporting-resource-breakdown-structures/current/"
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
    - "26.10 maintenance"
side_effects:
  - "Reads authorized current task exports and prepares a native FSM CSV archive."
  - "Creates absent working reporting hierarchies and updates supported existing header descriptions or version Job Sets, singly or in bulk, only through core.data-loader after its immutable validation and approval; staged Job Set changes require their own fresh validation and approval."
required_privileges:
  - "Access to the selected Fusion sandbox and authorized setup-task export privileges."
  - "Applicable FSM import, Data Loader upload and initiation privileges only for approved execution."
---

# Manage Reporting Resource Breakdown Structures Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Reporting Resource Breakdown Structures` under `Project Foundation`.

## Supported Scope

Create absent global REPORTING structures with version 1 in WORKING state and one root with zero or more expenditure-category, Resource Class, person, organization, job, nonlabor or expenditure-type children. Omitted children mean a root-only working structure. Category reporting class is optional: omission leaves both native class cells empty, as in the task UI. Resolve and preserve a class only when explicitly selected; never infer it from the category name. A Resource Class child is a distinct resource type, not an expenditure category with a class. Every child requires independently resolved same-target reference evidence; unresolved or ambiguous identities block the entire request.

Person lookup resolves an exact name to one canonical PersonId and PersonNumber, then verifies the worker's current primary email through the documented workers resource and a complete expanded emails collection, or its returned child-emails link when expansion is absent. A supplied candidate must match that primary email. Identity-only or unverified evidence cannot prepare a person row. Ask for a proper primary address when missing or ambiguous; do not request HR correction. The user's eligibility policy requires a unique proper primary address; visible lookup results do not prove global uniqueness. Native import detects absent or duplicate email matches, and any import requires independent PersonNumber and UI readback and partial-write handling. This implementation is draft and has no new live acceptance result.

Job creation is explicitly staged: require a supplied JobSetName and independently resolved Job references in that same set. Stage 1 creates the header and requested children while the native initialized version Job Set remains blank, so business completion is PENDING. Before capture prepare a separate business-only follow-up intent with `operation=update_job_set`, target, Name and JobSetName. After terminal Stage 1 success and an independent complete export proving the expected single working version, root, children and protected rows, prepare Stage 2 from the actual saved version and use a fresh Loader validation, preview and contextual approval. Stage 2 must preserve dates and all other state. Full completion requires Stage 2 terminal success plus independent native and UI readback. Never automatically submit or retry either stage. This staged contract requires live proof; a child JobCode/SetCode alone does not set version Job Set.

Update an exact existing reporting header's explicitly supplied nonblank Description while preserving every other header value, all versions and graph rows. Source-language header translations follow the header description; independently verify their saved values. A complete identical requested state is a no-change result. A differing create identity is a conflict, not permission to update it.

For an explicit `update_job_set` request, independently resolve the supplied JobSetName, preserve the existing header and version except the version SetCode, and require complete post-import preservation readback. The operation is a controlled candidate, not an established target result. For same-day dates preserve and verify the exact existing start and end values; never extend or reorder them to obtain success.

Positive bulk accepts distinct names for creates and existing-description and/or Job Set updates against one target and complete baseline. Validate every request, reference, default and shape before generating any original ZIP; one invalid or ambiguous request blocks the package. No name may appear twice. A combined update changes only the explicitly requested header description and version SetCode with their prescribed translation preservation. Each staged Job create remains pending until its separately gated follow-up completes; partial or uncertain outcomes are never reported as complete.

User Defined groups, repeated resource dimensions on one ancestor path, rules, other updates, rename, clearing, deletion, replay, custom values and user-authored translations are outside this version. Freeze, project assignment, allocation activation and performance summarization require separate reviewed tasks. Working creation does not activate reporting.

## Resource Read Order

Load core/data-loader/references/task-rule-registry-execution.md, this manifest and ora-resource/ora_rule_registry.json through the selected Task Hook rule plan. Require exact task identity and registry readiness ready without an override. Read the six task-local resources: ora_input_validation.md, ora_defaulting_rules.md, ora_reference_lookups.md, ora_dependency_readiness.md, ora_design_enforcement.md and ora_error_handling.md. Follow the registry transitions rather than inferring order from headings. A ready rule plan is not an execution receipt.

## Runtime Contract

Resolve the selected task through its manifest identity and the existing manage-reporting-resource-breakdown-structures folder. Do not create a code-slugged duplicate. The active workflow supplies exact task code/name, skill path, task-context sequence and project/Run Book binding to core.data-loader. Task Hook resolves the packaged registry and source rules through the release-supported execution guide above.

1. Obtain current native schema and complete baseline through shared.setup-export.task-level-export. The task export can contain planning rows as well as reporting rows. Apply the task's discriminator and protection rules.
2. Validate supplied values, the selected operation and exact target state through the task resources. Use independent pre-existing reference data for new choices; manual acceptance counterpart rows and UI-resolved values are comparison evidence, not lookup answers. For person names and an explicit Job Set update, use the declared live lookup in ora_reference_lookups.md before Loader capture, subject to its target, privilege, coverage and cardinality gates. Preserve omitted classes as blank and preserve unspecified existing fields on update.
3. Before Loader validation, use scripts/prepare_original_input.py to prepare the task-owned original input from verified current template/state exports and an independent reference baseline. Normalize only supplied business values into its request JSON. Use --dry-run first; require the selected project and safe project artifact destination when writing the original ZIP. It creates no target configuration and cannot authorize a load. Return ALREADY_CONFIGURED or validate-only findings without starting a load. For create, supply one header, an explicit root and requested children, but keep the VERSION member header-only. Native header insertion initializes working version 1 and its root; its version initializer sets start before end. The element importer requires the root in its XML parent map and resolves the already-created root by key. Do not emit an additional explicit version or omit the parent root. For a description update copy the exact existing header and consistent source-language header translations; other members are header-only. For a Job Set update copy the exact header and version and change only version SetCode; other members are header-only. Retain all six CSVs and unchanged ASM. The caller owns receipts, freshness, environment binding and reference provenance; file checks alone do not establish them.
4. Persist the prepared original input only under the selected project. During the installed Loader's Task Hook before preview, validate its exact final native artifact against independently resolved references and task rules. The Loader owns protected artifact/envelope persistence, integrity, preview and single artifact-specific approval; no retained process is required. After approval, follow its saved-artifact and context verification without rereading original sources or rerunning task rules.
5. Hand the reviewed task-owned native package, exact task and target,
requested changes, validation findings and reference evidence to
`core.data-loader`. Use its documented workflow. Data Loader owns source
validation, preview, approval, artifact integrity, submission and status.
This task performs no upload or import and does not prescribe Loader internals.
Preserve all task-specific scope, reference and no-op checks before handoff.

### Preparation and execution hosts

Preparation may supply original artifact references and completed read-only
receipts to the selected execution host. Resolve business references from current
evidence; another actor's resolved native answers or UI counterpart values are
not lookup inputs. Hand the reviewed package and task evidence to Data Loader
on that host. Its workflow owns validation and execution; do not transfer or
reconstruct approval. Reconcile uncertain prior submissions before resuming,
and never change hosts to evade an approval denial.

## Error and Recovery Contract

Classify input validation, catalog mismatch, auth/authz, transport/environment, Fusion API, process timeout, process failure, artifact persistence and approval failures. Check exact target/task/catalog flags, native ZIP paths/member headers, artifact integrity, reference cardinality and project artifact destinations before side effects. Redact credentials, OAuth codes, tokens and client secrets.

Header/version and element processing can persist separately. Report partial components and actual diagnostics; never assume rollback or automatically replay, delete or repair. Reconcile original known process identities through the owning status workflow when requested. Use its documented polling bounds and stop with last status and safe next action on timeout. Read-only authentication follows the owning service's policy; uploads and initiation are attempted once, with no automatic retry even after authentication or Run Book parameter rejection. Business completion remains pending until independent readback agrees.

## Planning Preconditions and Persistence

The active implementation workflow supplies an initialized project and exact target/task binding. Validate that context, catalog flags, input/reference evidence, intended destinations, privileges and write conflicts before preparation. Missing or conflicting context stops the task; return it to the owning workflow rather than create a parallel project or change its sequence. This task never owns cross-task ordering.

For planning outputs, use core.project-mgmt.artifact-version-manager for comparison and confirmed versioning, core.project-mgmt.artifact-registry-manager with schemas/project-artifact.schema.json for registration, and core.project-mgmt.project-state-manager for supported task-owned state updates. Use this manifest's task artifact directory, project decisions directory, append-only run directory and shared token log. Record producing skill, actual status and artifact references in schemas/skill-run.schema.json; retain completed no-change planning runs. Block unsafe paths, escaping symlinks and unapproved replacements. Stop on persistence failure, preserve completed local work and report the failed stage without replay.

These planning records do not override the installed Data Loader's artifact policy. Let that owner persist and verify its protected upload, preflight/Task Hook envelopes and approval evidence; do not construct substitutes or copy protected state into task records. Return its prescribed report after initiation. Later explicitly requested business verification follows the owning workflow's artifact policy. Never copy credentials, token-cache contents or authorization material into project records.

## Reviewer Handoff

Require the responsible PPM Pillar Lead or SME, an FSCR A-Team/core reviewer and applicable QA review before merge. A reported happy-path success covers only that executed case; broader task-specific unit and negative-case evidence must be supplied or explicitly deferred by the reviewer.

## Simple Happy Path

Create a uniquely named reporting RBS with an explicit start date and one existing expenditure category. Omit category class and optional fields to exercise UI defaults; test an explicitly selected class separately. Verify terminal processing, complete saved native values and reopened UI. Also test root-only, Resource Class and description-update flows independently. These are specifications until executed and read back; retain test records unless cleanup is separately authorized.

Public lifecycle guidance: [Oracle Reporting Resource Breakdown Structure Versions](https://docs.oracle.com/en/cloud/saas/project-management/26d/oapfm/reporting-resource-breakdown-structure-versions.html).

Native package rules: [Oracle 26D CSV setup export/import](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/export-and-import-csv-file-packages.html). The product landing page selected 26D when checked on 5 November 2026; the test export reports ProcessRelease 11.13.27.01.0. Public documentation does not prove task-specific date validation or update preservation on that target. Equal dates remain valid business inputs and must never be silently changed; a failing native import is an execution failure requiring diagnosis, not a passing validation result.

## Setup Task Skill Contract

- task_code: `PJF_MANAGE_REPORTING_RESOURCE_BREAKDOWN_STRUCTURES`
- task_name: `Manage Reporting Resource Breakdown Structures`
- parent_skill_id: `erp.project-financial-management.project-foundation`
- pillar: `ERP`
- offering: `Project Financial Management`
- functional_area: `Project Foundation`
- functional_area_code: `ORA_PJF_PROJECT_FOUNDATION_FA`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Reporting Resource Breakdown Structures` under `Project Foundation`.

## Setup Task Metadata

- Task name: `Manage Reporting Resource Breakdown Structures`
- Task code: `PJF_MANAGE_REPORTING_RESOURCE_BREAKDOWN_STRUCTURES`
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

- Offering: `Project Financial Management`
- Functional area / Setup Object: `Project Foundation`
- Setup task name: `Manage Reporting Resource Breakdown Structures`
- Setup task code: `PJF_MANAGE_REPORTING_RESOURCE_BREAKDOWN_STRUCTURES`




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

Use the parent functional-area skill `erp.project-financial-management.project-foundation` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Nested reporting resources

Use ordered resources with nested children arrays, or a flat resources array with explicit dotted OutlineNumber values. For example a Resource Class Labor at 1 may contain a Named Person at 1.1, alongside an Expenditure Type at 2; the generated version root is 0. Normalize Named Person to type=person and resolve its primary email through the declared worker resolver. Preserve supplied outlines, inherit native ancestor identity fields, derive sibling order, level and parent/leaf flags. Never write fabricated ParentElementIds. Reject missing/duplicate/conflicting outlines, a repeated resource dimension in one path and more than ten total levels; these physical columns cannot represent repeated dimensions. A missing reference at any depth blocks the whole package. Independent readback must establish every requested resource combination, outline, parent relationship and all unchanged baseline rows. Package preparation alone proves no target behavior. See [Oracle 26D reporting hierarchy guidance](https://docs.oracle.com/en/cloud/saas/project-management/26d/oapfm/reporting-resource-breakdown-structure-versions.html), checked 2026-11-25.
