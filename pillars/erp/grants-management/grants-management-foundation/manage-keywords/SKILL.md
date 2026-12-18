---
skill_id: "erp.grants-management.grants-management-foundation.manage-keywords"
name: "Manage Keywords Setup Task Guidance"
description: "Plans and validates Grants keyword inspection and native FSM reconciliation, with exact-name matching, optional explicit exclusivity constraints and qualified package preservation."
layer: "pillar"
pillar: "ERP"
offering: "Grants Management"
functional_area: "Grants Management Foundation"
functional_area_code: "ORA_GMS_GRANTS_BASE_FA"
task_code: "ORA_GMS_MANAGE_KEYWORDS"
task_name: "Manage Keywords"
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
version: "0.1.1"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "keyword_requests"
  - "fusion_environment_context"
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
  - "core.fusion-api.rest-api-client"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/grants-management/grants-management-foundation/manage-keywords/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/grants-management/grants-management-foundation/manage-keywords/current/"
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
  - "Delegates authorized native task schema, baseline and verification exports to the owning FSCR export workflow."
  - "Hands a task-validated native FSM package to Data Loader for its validation and approval workflow."
required_privileges:
  - "Target access to Manage Keywords, task export and Grants Keywords reads for the requested workflow"
  - "FSM import privileges only for a separately approved Data Loader execution"
---

# Manage Keywords Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Keywords` under `Grants Management Foundation`.

## Setup Task Skill Contract

- task_code: `ORA_GMS_MANAGE_KEYWORDS`
- task_name: `Manage Keywords`
- parent_skill_id: `erp.grants-management.grants-management-foundation`
- pillar: `ERP`
- offering: `Grants Management`
- functional_area: `Grants Management Foundation`
- functional_area_code: `ORA_GMS_GRANTS_BASE_FA`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Keywords` under `Grants Management Foundation`.

## Setup Task Metadata

- Task name: `Manage Keywords`
- Task code: `ORA_GMS_MANAGE_KEYWORDS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Obtain native task schema and authorized setup data through `shared.setup-export.task-level-export`. Select setup data explicitly when a populated baseline or verification export is required.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Grants Management`
- Functional area / Setup Object: `Grants Management Foundation`
- Setup task name: `Manage Keywords`
- Setup task code: `ORA_GMS_MANAGE_KEYWORDS`




## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`
- `keyword_requests`: Name and desired business values from natural language, documents, tables or spreadsheets, preserving omission/blank/null. Optional explicit create-only/update-only constraints are workflow context, never required selectors or native columns.
- `fusion_environment_context`: the routed target and session language, not credentials.

## Read Order

Load the current Ora-Resource Task Node Execution Guide returned by the FSCR planner, this manifest, the compiled task registry and each reached source heading. Task rule ownership is:

1. [Input contract](ora-resource/ora_input_validation.md).
2. [Lookup contracts](ora-resource/ora_reference_lookups.md).
3. [Dependencies](ora-resource/ora_dependency_readiness.md).
4. [Defaults and preservation](ora-resource/ora_defaulting_rules.md).
5. [Design and operation gates](ora-resource/ora_design_enforcement.md).
6. [Outcomes and recovery](ora-resource/ora_error_handling.md).

## Supported Business Scope

Inspect keyword definitions and prepare native FSM configuration with explicit desired changes to Description, From Date and To Date. End-dating is an Update to To Date and retains the definition and associations. Name is the alternate key and remains unchanged for Update. Association maintenance is outside this task. A requested rename or optional-field clear is outside qualified automatic scope.

Use the authoritative FSCR-bound inspection/configuration mode without asking for Read/Create/Update or per-row intent. Accept desired values and use native FSM reconciliation: absent exact keys create, changed exact matches update and identical matches remain unchanged. Ordinary create/configure wording is not create-only. Enforce create-only/update-only only when explicitly requested, including per-row restrictions. Missing/conflicting binding is implementation-owned KWD.MISSING_CONTEXT, never a request to repeat intent. No custom pre-submission no-op is required; report actual submission and verification accurately.

### Translation handling

Use the [native translation contract](ora-resource/ora_reference_lookups.md#native-translation-handling). During Create, resolve the target language catalog only when verifying generated translations or when the qualified native mapping needs a source code. Use a header-only translation member where task and target evidence supports it. An explicit source row is a separately qualified create fallback. For Update, use the exact saved language row and verified native headers and parent links for an explicitly requested supported text change. Keep identifiers and source links fixed, preserve unrequested values, and verify the results against a fresh populated FSM export.

## Workflow-Owned Exports and Evidence

Use the FSCR-bound project_id and initialized selected project root together with the bound environment/task. Reuse that context without asking the user to repeat it. Missing, conflicting or uninitialized project context is KWD.MISSING_CONTEXT: stop affected acquisition/preparation and return the issue to the invoking workflow; never guess or create a project or choose a fallback folder.

Store export ZIPs and export logs only beneath the selected project's project/{project_id}/exports/ directory, including initial exports, resumed downloads and failed-process logs. Keep other durable evidence in the same project's locations declared by its owning artifact/state workflows. Require the owning workflow's canonical destination checks before acquisition/writing and at preparation/handoff: reject outside-project/export-root destinations, traversal escapes, escaping symbolic links and unapproved overwrite/version conflicts. Do not forward an output override that widens this scope or use /tmp, a source folder, another project or an arbitrary absolute destination. An unavailable or failed destination check stops affected work; task instructions are not proof of filesystem enforcement.

Use shared.setup-export.task-level-export for authorized native template/data acquisition and resumed result retrieval. Request a completed populated export for baseline and saved-value verification; a header-only template establishes schema only. The invoking workflow supplies acquisition completion, actual scope, target/task/language and freshness evidence. Task resolvers evaluate those supplied artifacts locally; they do not initiate an export from a validation node.

Hand durable evidence to the invoking project workflow's artifact/state services. The owning workflows retain environment/access checks, destination validation, overwrite/version approval, persistence, redaction, registration and diagnostics. Propagate an actual owner refusal or persistence failure; never bypass it, fabricate a receipt or claim an unsaved artifact was retained. Do not call internal framework Python functions or add a task-local exporter, writer or recovery adapter.

This task delegates framework controls rather than reimplementing or certifying them. The previously identified shared-writer concern remains an external framework issue; this revision changes task routing, not the shared implementation or its security status.

## Native FSM Readiness

The native FSM package contains ORA_GMS_GRANTS_KEYWORD.csv with columns KeywordName, Description, EndDateActive and StartDateActive in that order. Business From Date maps to StartDateActive; To Date maps to EndDateActive. Dates use YYYY/MM/DD; absent optional Create values use quoted empty CSV fields. Native task CSV ZIPs also retain ORA_GMS_GRANTS_KEYWORD_TRANSLATION.csv and ASM_SETUP_CSV_METADATA.xml, with task ORA_GMS_MANAGE_KEYWORDS / business object ORA_GMS_GRANTS_KEYWORD. The complete member/header/type contract is in ora_reference_lookups.md.

Use FSM for Create and exact-name Updates of Description, From Date and To Date. Build each Update from the complete saved baseline, overlay only explicitly requested supported changes, and retain the original identity and omitted field values. Apply the native translation contract to each matched or new definition.

Ordinary Creates and exact-name Updates can reach Data Loader preview after the current target's native package and complete baseline pass the task checks, without a prior test import or readback. For these ordinary operations the Name is unpadded, has no related saved or requested sibling, and has no unresolved native-key equivalence. Apply the operation-specific evidence rules in [Native Preparation Scope](ora-resource/ora_reference_lookups.md#native-preparation-scope) to uncertain Name shapes. Data Loader owns approval of the exact archive. Verify saved values and preservation after terminal processing.

The authoritative column contract is in ora_reference_lookups.md. Retain KeywordId only in baseline and verification evidence obtained through the declared read-only identity workflow, never as a native CSV column. Native exports do not expose KeywordId; never infer that ID from a Name or CSV row. Omission from an Update business request preserves the saved value in the complete CSV row; it does not omit the column or write a blank.

Names are case-sensitive and surrounding spaces are significant: Research, research and a Name containing the same text with surrounding spaces are distinct valid Names. Preserve every supplied character; never trim, change case or normalize identity. Empty or whitespace-only Names remain invalid. Inspection and configuration select the exact full Name, including spaces and case. Another-case or another-spacing sibling is neither an exact match nor an ambiguity. An existing exact match inherits native update/no-change unless an explicit create-only restriction conflicts.

Retained native Create evidence covers distinct-case Names and quoted leading/trailing ASCII spaces in one new-name batch when the target and schema match and the baseline establishes absence of every requested exact Name and saved case/space-related sibling.

A separate single Create of an unpadded lowercase ASCII Name beside one already-saved unpadded uppercase spelling is also qualified under the matched target/schema contract. Require complete exact-name absence, identify the saved case-only sibling, preserve all Name bytes, and verify a distinct new KeywordId with the sibling's identity and values unchanged. This branch uses retained operation-specific evidence through verify_keyword_fsm_contract and needs no qualification waiver when that evidence matches; normal immutable-source approval remains mandatory.

Explicit user confirmation of intentional leading or trailing ASCII spaces allows a Create or exact-name Update to reach preview without prior spacing-specific import proof. This includes Names that differ from a saved or requested sibling only in surrounding spaces. Preserve the exact spelling in the archive and disclose the space counts before approval. Require independent verification of the saved spacing, identities and related rows after processing. Other unresolved case, Unicode or collation differences still require operation-specific proof. Optional Update clears, renames and omitted-column PATCH behavior remain outside automatic scope.

## Workflow

1. Use the exact task, target, project_id, initialized selected project root and inspection/configuration mode bound by the authoritative FSCR workflow; never ask for an operation selector or repeat already-bound project context. Before acquisition or preparation, apply the project destination contract in the lookup-owned rules; missing/conflicting project context or an unsafe destination stops affected work. Accept desired values and optional explicit restrictions. Clarify only genuinely missing or materially ambiguous business information; do not fabricate workflow binding or relax a create-only/update-only constraint.
2. Request the native task schema and a complete authorized populated baseline through shared.setup-export.task-level-export, explicitly selecting setup data. Confirm actual acquisition scope/completion and language; do not assume a Name criterion is server-enforced. A complete empty data export may establish absence; a header-only template cannot. When the qualified operation requires internal identity/sibling-preservation proof, obtain its before-state through verify_keyword_identity as part of the authorized read workflow; do not invent missing IDs.
3. Follow the compiled task graph to evaluate the supplied native artifacts locally. Match the full Name without case/space normalization, retain related-sibling evidence and overlay only requested supported changes. Missing/failed/partial/wrong-scope acquisition does not establish absence. Collect independent findings and dependent Not assessed checks without silently dropping agreed rows.
4. Apply name, date, presence and native package rules. Reuse explicit spacing confirmation for the affected exact Names when supplied. If only that confirmation is missing, show the Names with visible boundaries and space counts and request confirmation before preview. Collect before-state identity evidence for spacing-dependent changes through verify_keyword_identity. Ordinary matching records use native update/no-change; explicit create-only conflicts contribute no native Update, and explicit update-only absence contributes no Create. Resolve blocking rows before a combined package handoff.
5. Return a structured change plan to the invoking workflow: original row references, task/environment, requested restrictions, before/resulting fields, preserved values, exact native mapping, applicable spacing confirmation and the required readback. The invoking runbook owns native source preparation using unchanged ASM metadata and both native CSV members. Apply the native translation contract before assembling the archive. Do not invent an operation column, ID column, null token or XLSM requirement.
6. Delegate source validation and immutable archive preparation to core.data-loader. Its Task Hook evaluates this task's rules against the exact final artifact before the owning preview/approval feedback. Continue through its current exact-artifact approval and submission workflow; task terminals do not initiate imports or manufacture owner receipts. Retain selected task identity and use standalone mode only for an explicitly standalone request.
7. Preserve the owner's accepted-initiation response; do not poll automatically. When status/results are requested, resume core.data-loader's status/error/process-log workflow. Accepted initiation and terminal processing are separate from independently verified keyword completion.
8. When verifying a processed import, obtain a fresh completed native data export through the owning export workflow. Compare all intended values, omitted-field preservation and relevant unchanged translation/sibling rows. For spacing-dependent changes, apply [Spacing Verification After Import](ora-resource/ora_reference_lookups.md#spacing-verification-after-import) before reporting verified completion. Use verify_keyword_identity to prove any required internal identity. A native export alone does not prove internal ID preservation.
9. Hand actual outcomes and durable evidence to the invoking project workflow's artifact/state services. A failed evidence handoff is artifact_persistence, not completion or permission to replay an import. Preserve partial/failed/unverified outcomes and reconcile the original attempt through its owner before any separately approved retry.

## Result and Persistence

Return exact task/operation, row identity, current/terminal node, evaluated path, findings, before/requested/verified business values, preserved values, safe evidence references and next action. Never infer Create success from an existing record or mark processing success as independent verification. Use the owning project-state/artifact skills for the declared workspace outputs; project artifacts follow the generated manifest policy.

## Simple Preparation Example

Create keyword KW_RESEARCH_A with From Date 2026-11-24 and Description Research category. The optional To Date is omitted. Confirm the current target's native package, complete baseline and absence of the exact Name and related siblings. With the other task checks satisfied, send the native source to Data Loader for preview and exact-artifact approval. Verify the saved definition after any approved import.

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the parent functional-area skill `erp.grants-management.grants-management-foundation` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
