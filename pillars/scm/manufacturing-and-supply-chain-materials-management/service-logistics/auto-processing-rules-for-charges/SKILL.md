---
skill_id: "scm.manufacturing-and-supply-chain-materials-management.service-logistics.auto-processing-rules-for-charges"
name: "Auto Processing Rules for Charges Setup Task Guidance"
description: "Provides task-specific setup guidance for Auto Processing Rules for Charges under the Service Logistics functional area."
layer: "pillar"
pillar: "SCM"
offering: "Manufacturing and Supply Chain Materials Management"
functional_area: "Service Logistics"
functional_area_code: "ORA_RCL"
task_code: "ORA_RCL_AUTO_PROCESSING_RULES_FOR_CHARGES"
task_name: "Auto Processing Rules for Charges"
parent_skill_id: "scm.manufacturing-and-supply-chain-materials-management.service-logistics"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "REST"
businessObject: "chargesAutoProcessRules"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "SCM manufacturing and supply chain materials management pillar team"
version: "0.1.3"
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
  - "setup_task_sequence"
  - "configuration_blueprints"
  - "validation_results"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/scm/manufacturing-and-supply-chain-materials-management/service-logistics/auto-processing-rules-for-charges/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/scm/manufacturing-and-supply-chain-materials-management/service-logistics/auto-processing-rules-for-charges/current/"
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

# Auto Processing Rules for Charges Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Auto Processing Rules for Charges` under `Service Logistics`.

## Setup Task Skill Contract

- task_code: `ORA_RCL_AUTO_PROCESSING_RULES_FOR_CHARGES`
- task_name: `Auto Processing Rules for Charges`
- parent_skill_id: `scm.manufacturing-and-supply-chain-materials-management.service-logistics`
- pillar: `SCM`
- offering: `Manufacturing and Supply Chain Materials Management`
- functional_area: `Service Logistics`
- functional_area_code: `ORA_RCL`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `REST`
- businessObject: `chargesAutoProcessRules`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Download Fusion Data Loader Sample

Use this workflow when `dataloader_import_mode: "REST"` and a Fusion Data Loader sample is needed for the task’s business object.

1. Confirm that `chargesAutoProcessRules` is the exact registered Data Loader business object.
2. Generate the default editable XLSX sample through `core.data-loader`:

   ```bash
   python3 core/data-loader/scripts/generate_sample_dat.py \
     "chargesAutoProcessRules" \
     --output-dir "<project-artifact-directory>"
   ```

3. Keep the generated workbooks together:
   - editable sample
   - attribute-details workbook
   - key-fields workbook
4. Review the generated headers and key fields before preparing source data. The operation uses read-only Fusion metadata and does not upload or import data.
5. Use the generated editable workbook as the starting point for the later Data Loader preparation and approval workflow.

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Auto Processing Rules for Charges` under `Service Logistics`.

## Setup Task Metadata

- Task name: `Auto Processing Rules for Charges`
- Task code: `ORA_RCL_AUTO_PROCESSING_RULES_FOR_CHARGES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `REST`
- Business Object: `chargesAutoProcessRules`

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader` using `chargesAutoProcessRules` as the Business Object, subject to the creation and readiness gates below.

Use this task metadata when invoking those skills:

- Offering: `Manufacturing and Supply Chain Materials Management`
- Functional area / Setup Object: `Service Logistics`
- Setup task name: `Auto Processing Rules for Charges`
- Setup task code: `ORA_RCL_AUTO_PROCESSING_RULES_FOR_CHARGES`




## Data Loader Creation and Readiness

The compiled resource graph provides new-rule creation, a targeted existing
Customer-qualifier update, and existing-parent child-addition profiles. Its
source-backed mappings are defined in `ora-resource/ora_reference_lookups.md`
and `ora-resource/ora_input_validation.md`: the Customer selector key is
`PartyId`, and the shared core scalar conversion encodes Boolean intent as
`Y`/`N` for the captured one-character loader flag. The application create
action omits generated IDs, versions and audit fields. Verify compatibility
with current environment metadata before using these mappings. This profile
allows identity-bound Customer RuleValue updates and new child additions through the same persistent
Data Loader route. It does not authorize direct REST mutation, general updates,
upsert or delete. Explicit
strict-bound requests still require authoritative boundary verification unless the user explicitly accepts mapping to native minimum/maximum without an equality guarantee. Validate only supplied bounds and preserve their values.

The developer explicitly selected Data Loader REST with `chargesAutoProcessRules` on 2026-10-26. The live registration check confirmed that exact business object in the selected environment. This selects an executor and its approval protocol; it does not establish support for every child or authorize submission.

1. Select the initialized project, active Run Book, exact task and environment through the implementation router. A diagnostic draft without an active binding is insufficient for submission. Never reuse customer or lookup evidence from another Fusion environment.
2. Load [input validation](ora-resource/ora_input_validation.md), [reference lookups](ora-resource/ora_reference_lookups.md), [dependency readiness](ora-resource/ora_dependency_readiness.md), [defaults](ora-resource/ora_defaulting_rules.md), [design enforcement](ora-resource/ora_design_enforcement.md) and [error handling](ora-resource/ora_error_handling.md). Require a complete compiled task plan before business preparation.
3. Have core.data-loader capture the current registered schema and source in the selected environment. The REST BO describes both conditions and qualifiers; Data Loader component and template coverage must be checked separately. LOADER-2026-10-26 is historical evidence, not a current capability result or a permanent blocker. Use the adapter's complete paginated component collection and downloaded template; require the actual parent, conditions and qualifiers fields and parent linkage for this request. If current coverage passes, continue without requiring registration repair. If it cannot be checked, report metadata verification pending. If the fresh result lacks required coverage, stop before source preparation or preview and report the exact metadata discrepancy for investigation, without claiming that the REST BO lacks children. Do not create an incomplete parent rule.
4. Resolve the exact qualifier/condition codes and customer identity through the declared authoritative contracts. Require a source-backed Customer-to-RuleValue mapping and an explicit EnabledFlag serialization accepted by the captured loader schema. UI display labels and another environment's descriptor do not supply those contracts.
5. Once all preceding gates pass, use only the persistent core.data-loader interactive session with the selected task context and sequence. Evaluate the captured Task Hook records, return the rule results, and display the session's prescribed validation preview. That session owns the single approval question and submission authorization; do not request a duplicate task-level approval.
6. Submit only through that same approved session. Do not invoke direct REST writes or use the browser as a substitute. Report accepted initiation immediately and inspect status only on a later explicit status request, following core.data-loader. Do not replay an uncertain upload or initiation.

### Preflight Evidence and Error Origin

Saved summaries, workbooks and prior runs are historical evidence only. They cannot establish current missing components or require an administrator to register children. Before a capability decision, capture current metadata through the selected core.data-loader route and distinguish REST child availability, registered loader components, and template sections. Investigate environment, access, discovery completeness and template consistency before recommending registration changes.

An FSCR validation stop must identify its origin as `FSCR preflight`, state whether fresh metadata was checked, and say that no Fusion create/import was attempted. Use `Fusion API` only when an actual declared Fusion request was rejected; report a metadata-read rejection as that read's failure, never as a failed rule creation. Preserve the persistent-session approval and all other readiness gates.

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

Use the parent functional-area skill `scm.manufacturing-and-supply-chain-materials-management.service-logistics` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
