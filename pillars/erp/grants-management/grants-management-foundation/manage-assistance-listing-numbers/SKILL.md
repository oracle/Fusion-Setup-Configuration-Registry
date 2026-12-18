---
skill_id: "erp.grants-management.grants-management-foundation.manage-assistance-listing-numbers"
name: "Manage Assistance Listing Numbers Setup Task Guidance"
description: "Prepare and validate native FSM CSV packages for Grants Management Assistance Listing Numbers from business inputs, and verify saved listing and translation values."
layer: "pillar"
pillar: "ERP"
offering: "Grants Management"
functional_area: "Grants Management Foundation"
functional_area_code: "ORA_GMS_GRANTS_BASE_FA"
task_code: "ORA_GMS_MANAGE_CATALOG_OF_FEDERAL_ASSISTANCE_PROGRAMS"
task_name: "Manage Assistance Listing Numbers"
parent_skill_id: "erp.grants-management.grants-management-foundation"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP grants management pillar team"
version: "0.2.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "baseline_setup_data"
  - "requested_field_intent"
  - "listing_business_inputs"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "saved_state_verification"
  - "native_fsm_change_plan"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "core.data-loader"
  - "core.data-loader.task-hook"
uses_core:
  - "core.project-mgmt.artifact-version-manager"
  - "core.project-mgmt.artifact-registry-manager"
  - "core.project-mgmt.project-state-manager"
  - "core.fusion-api.rest-api-client"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/grants-management/grants-management-foundation/manage-assistance-listing-numbers/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/grants-management/grants-management-foundation/manage-assistance-listing-numbers/current/"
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
  - "Delegates authorized task CSV export and exact-artifact import to their owning FSCR workflows."
  - "Persists scoped validation and outcome evidence through the project's artifact and state workflows."
required_privileges:
  - "Fusion setup migration and task-specific Grants Management access required by the selected export or import workflow."
---

# Manage Assistance Listing Numbers Setup Task Guidance

## Purpose

Prepare native FSM CSV source from requested listing values
using the current task contract and saved baseline. Delegate preview, import,
and saved-state verification to the owning workflows.

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Assistance Listing Numbers` under `Grants Management Foundation`.

Accept business values or a supplied full-header FSM CSV ZIP for listing creation, exact-Number updates and explicit Published Date clearing. Apply the native translation contract before preparing either operation. Award and award-template associations use their own tasks.

### Translation handling

Use the [native translation contract](ora-resource/ora_reference_lookups.md#native-translation-handling). During Create, resolve the target language catalog only when verifying generated translations or when the qualified native mapping needs a source code. Use a header-only translation member where task and target evidence supports it. An explicit source row is a separately qualified create fallback. For Update, use the exact saved language row and verified native headers and parent links for an explicitly requested supported text change. Keep identifiers and source links fixed, preserve unrequested values, and verify the results against a fresh populated FSM export.

## Native FSM CSV workflow

1. Resolve the task and authorized environment through the selected FSCR
   workflow. Reuse its initialized project and authoritative task context.
   Use the parent functional-area skill for sequencing.
2. Acquire the same-task template or separately authorized populated data
   through `shared.setup-export.task-level-export`. Match the task code and
   Grants Management Foundation context from this manifest. Keep exports and
   process logs beneath the selected project's `exports/` directory. Rely
   on the export owner's destination checks before acquisition and persistence
   and confirm them again before using the artifact. A schema-only template
   establishes package structure.
3. For business inputs, evaluate the input, dependency, baseline, presence,
   and design rules before preparing a source. Retain the original row
   references, lookup evidence, intended values, and expected translations.
   For each planned row, record the exact Number, original row reference,
   field presence, resulting parent and translation values, and any explicit
   restriction. Hand this change plan and same-task native contract to the
   invoking workflow. In that assisted preparation step, assemble a fresh source ZIP
   from the planned rows using the [native package contract](ora-resource/ora_reference_lookups.md#native-package-contract).
   Start with the verified template headers and metadata and serialize only the
   planned parent and translation rows. Use saved rows only as evidence of
   exact identity and values to preserve. Use the owning artifact workflow's
   destination validation immediately before persisting the source in the
   bound project. Report any refused destination and hold preparation there.
4. Review either the newly assembled or supplied native package using
   `shared.validation.setup-data-validator` and the task rules. Confirm the
   rows against the change plan and baseline. Include the Number, language,
   and explicit clear intent in the preview.
5. Use the `core.data-loader` FSM CSV workflow for the reviewed ZIP. Require
   an active Run Book with matching task context for an import. Evaluate the
   task rules through Task Hook on the immutable archive from Data Loader
   preflight. Use the owner's preview and exact-artifact approval for FSM
   submission. Honor a validation-only request by returning its checks or
   preview.
6. For an authorized FSM status check, use the Data Loader request-status
   workflow for terminal status and process diagnostics. Obtain saved values
   independently through the authorized
   task-level export flow. Match the exact Number, both dates, and every
   affected language row and its source link against the authorized changes
   and baseline. Use terminal results and stored values together to report
   completion or discrepancies. Record the evidence and token usage through
   the owning project workflows.

## Task rules

The compiled registry selects the assisted validation graph. Read each
applicable task resource before evaluating its node.

- [Input validation](ora-resource/ora_input_validation.md)
- [Dependency readiness](ora-resource/ora_dependency_readiness.md)
- [Reference lookups and native package contract](ora-resource/ora_reference_lookups.md)
- [Field presence and defaults](ora-resource/ora_defaulting_rules.md)
- [Design enforcement](ora-resource/ora_design_enforcement.md)
- [Issues and handoff](ora-resource/ora_error_handling.md)

Fusion FSM resolves create, update, and identical-record reconciliation from
the exact Number. Follow the owning workflow to reconcile uncertain processing
results and report the saved state.

## References

Public Oracle documentation for this workflow was available in 26D. The 27A
versions of these topics were unavailable when verified.

- [Grants Management configuration](https://docs.oracle.com/en/cloud/saas/project-management/26d/oapfm/overview-of-grants-management-configuration.html)
- [Export and import CSV file packages](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/export-and-import-csv-file-packages.html)
