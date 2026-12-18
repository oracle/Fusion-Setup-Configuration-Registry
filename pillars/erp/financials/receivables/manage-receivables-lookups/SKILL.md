---
skill_id: "erp.financials.receivables.manage-receivables-lookups"
name: "Manage Receivables Lookups"
description: "Creates lookup codes under eligible existing Receivables lookup types through Data Loader, with exact type, view, reference set and duplicate checks."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Receivables"
functional_area_code: "FIN_RECEIVABLES_DEPLOYED"
task_code: "AR_MANAGE_RECEIVABLES_LOOKUPS"
task_name: "Manage Receivables Lookups"
parent_skill_id: "erp.financials.receivables"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "0.1.0"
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
  - "core.fusion-api.apps-common.lookups"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/receivables/manage-receivables-lookups/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/receivables/manage-receivables-lookups/current/"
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
side_effects: ["Reads target lookup setup and delegates approved FSM lookup-code creation to Core Data Loader."]
required_privileges: ["Target privileges for Receivables lookup setup, reference data, task CSV export and Data Loader import."]
---

# Manage Receivables Lookups

## Purpose

Create codes under an existing lookup type in the Receivables task. The task opens the Financials Generic Lookup flow in Receivables search mode. The live page disables type creation and enables code creation when the selected parent permits it. Route type creation and maintenance requests through the appropriate separate lookup task. This skill's operation is code creation.

## Setup Task Skill Contract

- task_code: `AR_MANAGE_RECEIVABLES_LOOKUPS`
- task_name: `Manage Receivables Lookups`
- parent_skill_id: `erp.financials.receivables`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Receivables`
- functional_area_code: `FIN_RECEIVABLES_DEPLOYED`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Intake and validation

1. Enter through the [implementation router](../../../../../router/implementation-router/SKILL.md). Resolve the project, task, approved Run Book, selected Fusion environment, and acting account. Check the task and CSV flags in that target.
2. Collect an exact **Lookup Type**, **Lookup Code**, **Reference Data Set**, and **Meaning** per row. Collect an optional Description, Enabled value, Start Date, End Date, Display Sequence, and Tag. Ask together for missing values. Resolve the exact view and set in the target, and ask the user to choose when multiple eligible identities remain. Use the [input rules](ora-resource/ora_input_validation.md) and [defaults](ora-resource/ora_defaulting_rules.md).
3. Resolve the parent configuration and reference-set eligibility before checking duplicate code and meaning. Use the [reference rules](ora-resource/ora_reference_lookups.md) for BOSS GET or eligible RODS, public ADF, and fresh FSM export fallback. Attach the duplicate evidence to the design for later evaluation in [Task Hook order](../../../../../core/data-loader/references/task-rule-registry-execution.md) using the [compiled task rules](ora-resource/ora_rule_registry.json). Keep missing visibility distinct from absence.

## Create through Data Loader

1. Obtain a current header-only export for this exact task through [Task Level Export](../../../../../shared/setup-export/task-level-export/SKILL.md). Apply the [package contract](ora-resource/ora_dependency_readiness.md) and [create-only policy](ora-resource/ora_design_enforcement.md). Use the [offline package builder](scripts/build_lookup_package.py) to prepare the exact current-template ZIP from the normalized rows. An existing-parent code create populates only the code CSV.
2. Before preview, confirm the candidate's complete key and values against the design and the selected target. A completed [target comparison](ora-resource/ora_dependency_readiness.md#target-comparison) classifies each proposed code as source-only. Preserve create-only scope with target change control through terminal import status. FSM can update a matching row.
3. Give [Core Data Loader](../../../../../core/data-loader/SKILL.md) the task code, environment and acting account, Run Book, immutable ZIP and digest, row results, and current comparison evidence. Its FSM preflight, Task Hook, exact-artifact preview and approval own submission. Rebuild the preview if input, target or archive changes or the verified change control expires. After approval, use the retained approved envelope and archive without regenerating it.
4. Retain the Core request receipt and follow its user-requested status route. After terminal success, obtain a current authoritative readback started after completion. Verify each exact type, view, set, code, and requested value. Record partial results or conflicts using the [recovery rules](ora-resource/ora_error_handling.md).

Persist project-scoped evidence, run and token usage through the declared framework services. Keep target data and exports in the project workspace.

## Evidence

The task registration in Financials `SetupTaskSD.xml` supplies search mode and the Receivables application taxonomy root. Financials `LookupGenericEO.xml` and `LookupGenericEOImpl.java` establish the code and meaning keys, date and set rules, limits, and refresh flag. The migration control XML and CSV headings establish the serialized member and field contracts. Public Common Features data-model references describe the lookup value and translated value tables. [FND_LOOKUP_VALUES_B](https://docs.oracle.com/en/cloud/saas/applications-common/26a/oedma/fndlookupvaluesb-27471.html) [FND_LOOKUP_VALUES_TL](https://docs.oracle.com/en/cloud/saas/applications-common/26a/oedma/fndlookupvaluestl-18283.html)

Live UI verification on the test target confirmed that the set starts blank and Enabled starts checked. Two disabled codes under an eligible User parent saved and reloaded, one with the three required code fields and one with a sequence, dates, description and tag. System-level code creation and type creation were disabled. The task template contract was exercised locally using structural data from the export. Live import and additional configured flexfields require their own target evidence.
