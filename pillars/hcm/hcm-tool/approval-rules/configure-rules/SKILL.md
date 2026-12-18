---
skill_id: "hcm.hcm-tool.approval-rules.configure-rules"
name: "Configure Rules Setup Task Guidance"
description: "Provides task-specific setup guidance for Configure Rules under the Approval Rules functional area."
layer: "pillar"
pillar: "HCM"
offering: "HCM Tool"
functional_area: "Approval Rules"
functional_area_code: "CUSTOM_APPROVAL_RULES"
task_code: "CUSTOM_CONFIGURE_RULES"
task_name: "Configure Rules"
parent_skill_id: "hcm.hcm-tool.approval-rules"
available_flag: "Y"
export_import_supported_flag: "N"
csv_export_import_supported_flag: "N"
dataloader_import_mode: "REST"
businessObject: "businessProcessApprovalRules"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM hcm tool pillar team"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/hcm-tool/approval-rules/configure-rules/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/hcm-tool/approval-rules/configure-rules/current/"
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

# Configure Rules Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Configure Rules` under `Approval Rules`.

## Setup Task Skill Contract

- task_code: `CUSTOM_CONFIGURE_RULES`
- task_name: `Configure Rules`
- parent_skill_id: `hcm.hcm-tool.approval-rules`
- pillar: `HCM`
- offering: `HCM Tool`
- functional_area: `Approval Rules`
- functional_area_code: `CUSTOM_APPROVAL_RULES`
- available_flag: `Y`
- export_import_supported_flag: `N`
- csv_export_import_supported_flag: `N`
- dataloader_import_mode: `REST`
- businessObject: `businessProcessApprovalRules`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Configure Rules` under `Approval Rules`.

## Setup Task Metadata

- Task name: `Configure Rules`
- Task code: `CUSTOM_CONFIGURE_RULES`
- Available: `Y`
- Export/import supported: `N`
- CSV export/import supported: `N`
- CSV export/import routing: `not supported`
- Data Loader import mode: `REST`
- Business Object: `businessProcessApprovalRules`

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `N`, so this task is not marked as CSV export/import supported in the effective setup-task catalog.

Do not route CSV export work to `shared.setup-export.task-level-export` or CSV import work to `core.data-loader` unless live Fusion metadata or Oracle guidance confirms support. Use `shared.validation.setup-data-validator` only when a setup data artifact is available for review. Use `shared.validation.reference-data-validator` when the task depends on cross-pillar reference data.


## Download Fusion Data Loader Sample

Use this workflow when `dataloader_import_mode: "REST"` and a Fusion Data Loader sample is needed for the task’s business object.

1. Confirm that `businessProcessApprovalRules` is the exact registered Data Loader business object.
2. Generate the default editable XLSX sample through `core.data-loader`:

   ```bash
   python3 core/data-loader/scripts/generate_sample_dat.py \
     "businessProcessApprovalRules" \
     --output-dir "<project-artifact-directory>"
   ```

3. Keep the generated workbooks together:
   - editable sample
   - attribute-details workbook
   - key-fields workbook
4. Review the generated headers and key fields before preparing source data. The operation uses read-only Fusion metadata and does not upload or import data.
5. Use the generated editable workbook as the starting point for the later Data Loader preparation and approval workflow.



## Right-Hand Attribute Operands

For a right-hand attribute reference, use the same pattern as the left-hand attribute operand: `rhsOperand` is the supplied unquoted display path, `rhsOperandId` is its fully qualified `Task.payload` identifier, `rhsOperandType` is `Attribute`, and `rhsConstant` is `false`. The left side remains `lhsOperandType: Attribute` and `lhsConstant: false`. In `testInCode`, qualify both attribute paths; in `testInText` and `ruleString`, retain the readable paths and requested comparison operator. For a single expression, `conditionString` is that expression; for a grouped condition, use the root group token as described below. JSON fields remain strings, but their values must not contain the embedded literal quotes used for a String constant. Follow the [condition validation contract](ora-resource/ora_input_validation.md#right-hand-attribute-serialization).

Classify the right-hand operand explicitly. String and numeric literals continue to use their documented literal types and constant encoding. Do not classify every nonliteral expression as an Attribute: functions, collections, and other expression forms need their own supported contract. The verified direct-date write representation and the nested-function limitation are covered under Date Comparison Conditions below. For attribute references, verify that both paths are available to the resolved task and that their data types and the selected operator are compatible. Do not infer an attribute's data type from `rhsOperandType: Attribute`; that field describes the operand category.

This pattern was accepted and persisted for the single current/proposed contact first-name comparison in Change Personal Information. The live nested condition read on 2026-10-15 additionally establishes the grouped format documented below. Neither observation proves runtime approval behavior. Preserve complete rule graphs, existing metadata and participants for condition-only edits, immutable previews, immediate explicit write approval, and read-back verification of both operands.

## Complex Condition Construction

Create or update any approval rule using the [generic complex-condition contract](ora-resource/ora_input_validation.md#generic-complex-condition-serialization) and [design gates](ora-resource/ora_design_enforcement.md#complex-condition-design). Parse the requested logic into a tree, classify and resolve each operand, build explicit AND/OR groups and EXPRESSION leaves, and validate parent/link integrity and expression equivalence before preview. Use the target's full fresh rule graph; preserve all other rules, participants, priorities, validity settings, and routing unless explicitly changed. For a new rule, retain the existing task defaults and a complete independent rule branch.

The live PeopleProcessRule graph provides a reusable structural example of `A AND (B OR C)` mixing a String literal comparison with attribute-to-attribute comparisons. Its rule-level `conditionType` and `conditionString` are `AND`, while `ruleString` is the complete parenthesized expression. Group nodes, leaf parents, and links encode the Boolean structure. Generalize this recursive pattern for supported combinations of AND/OR and supported comparison operands; do not require an export of every exact expression combination. Complexity alone is not a blocker when the schema, operands, and grouping are validated.

Use authoritative internal operand identifiers independently of display paths. The live lastName labels omit `.result`, but their IDs and `testInCode` include it; never construct a new identifier solely by prefixing a readable label. Unknown attributes, incompatible operators or data types, unsupported functions/collection patterns, or malformed graphs remain blocking. Date comparisons must use the verified direct-date write representation below; a readable nested-function export is not a supported write template on the affected parser. Existing Advanced Mode ownership rules apply when the task requires those features; ordinary supported nested Boolean conditions may use the registered writeRulesFile route.

This is guidance for construction and validation, not authorization to execute. Present an immutable complete payload, obtain approval immediately before the single write, inspect the action result even on HTTP 200, and verify the saved condition tree and unchanged configuration through readRulesFile. A successful save is not proof of runtime business behavior.

## Date Comparison Conditions

### Applicability Across Approval Processes

This is a reusable procedure for every process handled by the Approval Rules workflow, not a process-specific prescription. Apply it to create or update a rule when the selected process exposes compatible date attributes and the same supported rule-file contract. Resolve the exact process/ruleset/rule and date-attribute display/internal mapping for the current task; take the operator and calendar date from the current request. Do not reuse a process ID, rule name, attribute path, date, priority, or hierarchy from a previous example. No separate date-write example for each process is required if its attribute mapping, date type, operator support, and shared writer compatibility are confirmed.

Use the parameter definitions and operator/normalization rules in the nested date contract. For multiple date bounds, independently resolve each operand and date and place each direct comparison under the requested AND/OR group. Existing rule edits preserve unrelated configuration; new rules follow their task's existing defaults and participant requirements. Unsupported processes or unknown mappings remain specific blockers; this generic guidance does not add a new live execution route or claim support for all Fusion products.

For a task date attribute compared with a fixed date, follow [Date Comparison Serialization](ora-resource/ora_input_validation.md#date-comparison-serialization). The successful write/read-back test on 2026-10-15 submitted `Worker's Current Assignment.result.Effective Start Date >= 2026-01-01` as the readable comparison. Apply the generic direct-date parameter template below to any confirmed compatible target date attribute and validated date-only constant; the concrete values here are evidence examples, never defaults. Keep ISO YYYY-MM-DD unquoted in ruleString; do not serialize the date as subtraction or a quoted String comparison.

Before constructing a date leaf, apply [Constant-First Date Normalization](ora-resource/ora_design_enforcement.md#constant-first-date-normalization). For a supported date constant on the left and a task date attribute on the right, always move the attribute to the left and the constant to the right, reversing < to >, <= to >=, > to <, and >= to <=; == and != remain unchanged. Rewrite the complete leaf metadata, code/text fields, and full expression consistently, preserving AND/OR parents and links. Do not submit the original constant-first form on this writer. Show the normalized equivalent in the preview; semantic normalization is not permission to change the date boundary or remove conditions.

The writer parses ruleString and resolves the date attribute, converts the date literal to `(Calendar)"YYYY-MM-DD"`, and converts the date attribute with `.toGregorianCalendar()`. Use verified target mappings in operand metadata, keep the right operand type XMLGregorianCalendar and rhsConstant false, and keep condition text and graph consistent with the direct comparison. The accepted request's dateType was true, while read-back returned false: this flag does not establish how the writer recognizes a date. Do not use toggling it as a workaround. The exact accepted leaf and normalized read form are documented in the nested contract.

Do not submit the previously read `Duration.compare(...,XMLDate.from string(...))` expression as a write template. The linked HrcTxnApprovalRulesVOImpl reparses ruleString with a tokenizer that does not track nested function depth; local Java reproduction throws ArrayIndexOutOfBoundsException before reaching the comparison operator. The direct-date write succeeded where the nested form failed. A valid read representation is not proof of write round-trip compatibility. A newer deployed parser may differ; require evidence before removing this compatibility restriction.

Compose direct-date leaves with supported attribute, String, and numeric comparisons under the requested explicit AND/OR tree. Preserve existing comparisons for additions and replace only the condition requested for replacement. Direct-date composition uses the verified general Boolean tree; a combined date/tree write has not yet been verified in this session, so do not claim that test passed. Preserve unrelated rule status, priority, validity, participants, and routing, obtain immediate exact-payload approval, and verify the saved logical condition and internal date values after the write. Locale-formatted display dates and aliases may differ from input while representing the same internal date.

The worked live-write evidence covers >=; it does not restrict the generic procedure to that operator or process. Select the requested operator from the target-supported date operators rather than defaulting to >=. Use the required normalization for supported date-constant/date-attribute comparisons. Confirm separate semantics for date-to-date comparisons, timestamps, timezones, null behavior, or relative-date expressions; do not claim untested combinations were live-verified. Do not pass unsupported nested functions merely because the UI can save them. Persisted configuration verification does not prove runtime approval behavior.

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

Use the parent functional-area skill `hcm.hcm-tool.approval-rules` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

The constant-first date attempt on 2026-10-15 returned RUL-05720 Calendar versus XMLGregorianCalendar mismatches; the equivalent attribute-first effective-window condition remained saved. This evidence establishes the compatibility restriction, not a new runtime test.
