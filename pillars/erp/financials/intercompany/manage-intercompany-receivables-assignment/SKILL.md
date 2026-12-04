---
skill_id: "erp.financials.intercompany.manage-intercompany-receivables-assignment"
name: "Manage Intercompany Receivables Assignment Setup Task Guidance"
description: "Plans Intercompany Receivables Assignment setup and FSM CSV migration using verified assignment identity, current-export comparison and reference contracts; discloses delegated native eligibility before Core approval."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Intercompany"
functional_area_code: "FIN_INTERCOMPANY_DEPLOYED"
task_code: "FUN_MANAGE_INTERCOMPANY_RECEIVABLES_ASSIGNMENT"
task_name: "Manage Intercompany Receivables Assignment"
parent_skill_id: "erp.financials.intercompany"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "0.5.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "fusion_environment_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "core.auth.fusion-oauth-authentication"
  - "core.fusion-api.rest-api-client"
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
  - "core.data-loader.task-hook"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/intercompany/manage-intercompany-receivables-assignment/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/intercompany/manage-intercompany-receivables-assignment/current/"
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
  - "Writes project configuration blueprints, validation results, run records and token-usage records through declared Core project services."
  - "Updates declared project state and artifact registration through Core; reusable task guidance never stores tenant setup rows."
  - "Delegates authorized exports and imports to shared/Core workflows only after their prerequisites and approval gates; does not submit Fusion changes itself."
required_privileges: []
---

# Manage Intercompany Receivables Assignment Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Intercompany Receivables Assignment` under `Intercompany`.

## Setup Task Skill Contract

- task_code: `FUN_MANAGE_INTERCOMPANY_RECEIVABLES_ASSIGNMENT`
- task_name: `Manage Intercompany Receivables Assignment`
- parent_skill_id: `erp.financials.intercompany`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Intercompany`
- functional_area_code: `FIN_INTERCOMPANY_DEPLOYED`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Branch Execution Contract

Use [the Intercompany Data Loader handoff](../references/data-loader-handoff.md)
for preflight, rule evaluation, preview, approval-envelope persistence and
immutable-artifact submission on this branch. Task resources own domain rules;
Core owns execution and approval. These tasks use native FSM packages and GET
reference reads, with no ApplCore write operation.

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Intercompany Receivables Assignment` under `Intercompany`.

## Setup Task Metadata

- Task name: `Manage Intercompany Receivables Assignment`
- Task code: `FUN_MANAGE_INTERCOMPANY_RECEIVABLES_ASSIGNMENT`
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
- Functional area / Setup Object: `Intercompany`
- Setup task name: `Manage Intercompany Receivables Assignment`
- Setup task code: `FUN_MANAGE_INTERCOMPANY_RECEIVABLES_ASSIGNMENT`




## Task Scope and Execution Readiness

Use the [operation and evidence guide](references/operation-and-evidence-guide.md)
for conversational intake, bulk decisions, collision handling and acceptance
scenarios. Business intent can be clarified before a physical package contract
exists; package preparation and import remain blocked until that contract is
established. Do not repeatedly ask the implementor for technical metadata that
the task author must establish.

This task maintains assignment definitions, not invoices or transaction types.
Use the sibling [Organizations](../manage-intercompany-organizations/SKILL.md),
[System Options](../manage-intercompany-system-options/SKILL.md) and
[Transaction Types](../manage-intercompany-transaction-types/SKILL.md) skills for
shared/Core handoff conventions only. Their package members, columns, keys,
lookups and defaults are not this task's contract.

The catalog supports FSM CSV migration. The supplied 2026-11-11 same-task ZIP
establishes the CSV member, ordered headers, XML field types and source release.
See the verified package section in ora_reference_lookups.md and the
[assignment source evidence](references/assignment-source-evidence.md).
Assignment identity is the resolved Intercompany transaction-type/BU pair.
Existing-definition decisions use a complete current same-task target export,
following the Organizations evidence pattern. Assignment source independently
verifies AR mappings, negative credit-memo name scope and flag behavior.

The explicit developer decision on 2026-11-17 delegates remaining native
eligibility to Data Loader/Fusion import. Complete retained input, package and
identity checks, record applicable validation_deferred_to_import warnings and
display their business notices before Core's unchanged approval preview.
Preflight readiness does not establish native validation or import success.
No extra adapter is required solely for an explicitly delegated predicate.
Failed retained lookups, incomplete baselines, known conflicting identities,
unsupported clears and key renames still block. Never copy an Organizations
key, Enabled default or dated delegation as an assignment fact.

### Rule Ownership and Read Order

1. [Input shape](ora-resource/ora_input_validation.md).
2. [Reference contracts](ora-resource/ora_reference_lookups.md).
3. [Dependency readiness](ora-resource/ora_dependency_readiness.md).
4. [Default handling](ora-resource/ora_defaulting_rules.md).
5. [Design gates](ora-resource/ora_design_enforcement.md).
6. [Disclosure and failure handling](ora-resource/ora_error_handling.md).

Use the [compiled registry](ora-resource/ora_rule_registry.json) through
[Task Hook](../../../../../core/data-loader/task-hook/SKILL.md) and the
[Core rule execution contract](../../../../../core/data-loader/references/task-rule-registry-execution.md).
Incomplete nodes block planning; resolving a registry is not proof that target
lookups, business validations or native import passed.

### CSV Export and Preparation

Begin at the implementation router, resolve the selected project/environment
and Run Book gates, and use shared.setup-export.task-level-export with this
task's exact code. A URL naming a Fusion environment does not select it over an
existing project binding. Do not retain tenant URLs or browser session values
in this reusable skill. Complete identity, privilege, catalog and approval
checks before a live export; no live operation is authorized by skill authoring.

The shared exporter uses Core OAuth. Respect persisted authentication decisions;
an unsupported selection blocks execution rather than silently switching modes.
Follow core.auth.fusion-oauth-authentication for login, trust and managed cache
handling. Never embed credentials or token files in the repository.

Use template mode for a format request and --data only for an explicit request
for existing setup values. Preserve the original ZIP under the selected project's
exports/financials/intercompany/manage-intercompany-receivables-assignment/
directory. Do not infer assignment CSV filenames or headers from siblings.

For requested edits, follow System Options' assisted preparation pattern:
obtain the authorized same-task package, retain the original, and prepare a
separate scoped copy under the project only after its physical schema and
reference contracts are established. Updates need current complete target
evidence, explicit changed fields and preserved omitted values. A template-only
export cannot supply an update baseline. Never replay unrelated baseline rows.

### Validation and Import Handoff

Use shared.validation.setup-data-validator for general artifact checks and
shared.validation.reference-data-validator for shared reference guidance.
Task-specific rules remain owned by the resources above. Pass every retained
preflight check and disclose applicable pending native checks before handing a
supported candidate to Core. Unsupported operations remain refused.

Follow the [Intercompany Data Loader handoff](../references/data-loader-handoff.md)
with the generated task context, exact task name and positive sequence matching
the active Run Book and environment. Core prepares the immutable artifact and
preflight before Task Hook selects this task's rule plan. Evaluate ordered
rules against that exact artifact and authorized receipts. Do not invent a
business object, private helper or source-population CLI. Retain Task Hook's
actual preview, approval and verified envelope under its project evidence
policy; never manufacture or modify approval material.

Resolve exact existing assignments before create/update; a create request is
not update permission. Skip only proven equivalent definitions, disclose actual
comparison coverage, and stop on ambiguous or stale evidence. Native restrictions
use this task's source evidence and explicit native-validation delegation,
not borrowed Transaction Types policies.

Keep task notices outside Core's generated preview. Return ordered ruleResults,
then display Core's preview verbatim and wait for its contextual approval.
Core alone owns upload/initiation approval; do not ask twice. Submit once and
return accepted initiation immediately. Status retrieval follows a later explicit
request through Core; no automatic write retry or fallback browser/REST route.
Delete, key rename, explicit CSV clearing and native XML migration have no declared
execution contract here; stop those operations without substituting another one.

### Sources and Open Authoring Evidence

- Effective FSCR task catalog: exact task identity and CSV/FSM routing.
- [Oracle Financials 26D: Intercompany Receivables Assignments](https://docs.oracle.com/en/cloud/saas/financials/26d/faigl/intercompany-receivables-assignments.html): business mapping and credit-memo behavior.
- [Oracle Financials 26D: Financial Application Administrator](https://docs.oracle.com/en/cloud/saas/financials/26d/oaahm/Financial_Application_Administrator_job_roles.html): task privilege context; role membership does not prove the executing user's access.
- [AR reference REST evidence](references/ar-reference-rest-contract.md): Oracle 26D invoice/credit-memo type and memo-line lookup contracts reviewed 2026-11-16; resource privilege and target applicability gaps remain explicit.

Documentation rechecked 2026-11-17: 26D is the latest accessible Financials release
found for this topic. The 27A root/topic and 27B topic were unavailable; no 27A/27B
behavior is claimed. No live tenant UI, credentials or configuration was read.
Same-task package reviewed 2026-11-11: native CSV/XML structure from the
developer-supplied ZIP, source release 11.13.26.07.0. Only structural facts and
aggregate observations are retained; no tenant rows, environment values or audit
identities are copied. This source release does not establish the live target
release. Source review on 2026-11-17 independently established assignment keys,
field shapes and native mappings. Target compatibility, current baselines and
retained lookup results are runtime prerequisites; remaining native eligibility
is disclosed as pending under the explicit developer decision.

## Inputs

- `implementation_objective`
- `project_context`
- `fusion_environment_context`
- `setup_task_scope`
- `setup_data_artifacts`

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the parent functional-area skill `erp.financials.intercompany` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
