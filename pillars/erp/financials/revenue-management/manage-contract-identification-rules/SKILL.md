---
skill_id: "erp.financials.revenue-management.manage-contract-identification-rules"
name: "Manage Contract Identification Rules Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Contract Identification Rules under the Revenue Management functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Revenue Management"
functional_area_code: "ORA_VRM_REVENUE_MANAGEMENT"
task_code: "ORA_VRM_MANAGE_CONTRACT_IDENTIFICATION_RULES"
task_name: "Manage Contract Identification Rules"
parent_skill_id: "erp.financials.revenue-management"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/revenue-management/manage-contract-identification-rules/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/revenue-management/manage-contract-identification-rules/current/"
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

# Manage Contract Identification Rules Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Contract Identification Rules` under `Revenue Management`.

## Setup Task Skill Contract

- task_code: `ORA_VRM_MANAGE_CONTRACT_IDENTIFICATION_RULES`
- task_name: `Manage Contract Identification Rules`
- parent_skill_id: `erp.financials.revenue-management`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Revenue Management`
- functional_area_code: `ORA_VRM_REVENUE_MANAGEMENT`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Contract Identification Rules` under `Revenue Management`.

## Setup Task Metadata

- Task name: `Manage Contract Identification Rules`
- Task code: `ORA_VRM_MANAGE_CONTRACT_IDENTIFICATION_RULES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

When the build returns `NO_OP`, the current export already satisfies the request. Record completion and stop before package validation, approval, or import.

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `Revenue Management`
- Setup task name: `Manage Contract Identification Rules`
- Setup task code: `ORA_VRM_MANAGE_CONTRACT_IDENTIFICATION_RULES`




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

Use the parent functional-area skill `erp.financials.revenue-management` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Source-Backed Task Behavior

- Identify the source document types, grouping attributes and matching groups that define a customer contract. Lower priority numbers run first. Use the rule name to identify an existing rule and cross-check its priority in the current export. Resolve source columns for each document type. Preserve sibling detail rows and the source language of every translation.

- For a description-only update, capture the original description, preview the change and reconcile the persisted value for the intended language. Obtain a confirmed cleanup approach before a temporary change to a blank description. The setup export verifies rule configuration. Running Identify Customer Contracts to verify transaction grouping requires its own routed test.

### Description updates and rollback

Use the normalizer's `liveImportReadiness` and check it again on the validated candidate before the Data Loader handoff. A HOLD permits local analysis only. Present each affected language and source language to the implementer. For intended propagation, put the agreed rows on the header update operation in `expectedTranslationChanges`. Each row requires `language`, `sourceLanguage`, `before`, and `after`, copied from the exact baseline and requested value. Keep the import header-only. Reconcile every declared result and preserve all other translated fields. Keep an existing strict approval and its observed result intact.

For a description that must stay fixed in all translations, proceed only when the readiness check permits it. An empty CSV cell has unverified clearing behavior. On CPTCXCSQY, the setup page cleared and restored a disabled, unused rule description on the header and its KO and US translations. For this assisted route, check the original text and all translations, confirm the exact target, save the description, and compare a populated export to the approved row changes. Separate approval is required for each live target. Use a disposable rule with a known restorable nonempty description for a reversible test, or record the retained value under the agreed cleanup plan.

If Windows cannot save a completed export at its generated path, download the result for the existing process ID to a shorter filename under the project's exports directory. Use the normal task-level result helper.

### Export evidence and reconciliation target

For functional qualification, use the [live rule scenarios](tests/live-rule-scenarios.md) and the export-based test runner. Record adapter prevalidation, Fusion job results and persisted business values separately.

Accept a source package only when its FSM metadata reports the terminal status `COMPLETED`. Before import approval, record the selected pod's canonical FSM environment identifier and deployment release from trusted workflow environment evidence alongside the candidate hash. For reconciliation, pass those recorded values as `--expected-environment` and `--expected-release`. Use the pod identifier for `ProcessEnv` and the full deployment release for `ProcessRelease`. The OAuth profile label and maintenance branch version serve different purposes. For historical approvals, recover the target identity from the original workflow records. Reading it from the archives being compared cannot establish the approved target.

For a combined priority and reference-prefix update, put the priority on the header update and the prefix on the existing grouping detail update in the same blueprint. The detail must match its exported parent priority before the change. Its candidate row carries the new parent priority. Verify the new priority on every detail and translation, and the new prefix only on the requested detail. On CPTCXCSQY release 11.13.27.01.0, both the setup page and FSM CSV import saved and restored these changes on a disabled, unused rule with one Sales Order grouping detail.

For a brand-new header, set `createIdentity` to `package-local` on the create operation and omit `ContractRuleId` from its values. The adapter generates a distinct negative import ID for each new header. Provide a priority unused in the target export and by other header operations in the same package. Review the language-to-source-language map in the create preview. The adapter takes the target languages from the baseline and infers the source language when unambiguous. If needed, supply the approved source language as createSourceLanguage on the operation. Reconciliation requires the exact translation set for the new header. Reconcile the new header by name and verify its unique positive destination ID and business values.

For a source-backed header create, pass the same populated `--create-source-export` to normalize, build, validate and reconcile. This binds the source ID to the named row, archive digest, environment and release.

### Inventory and field-specific qualification

For a list of all enabled rules, run the offline adapter command `enabled-inventory --view setup --package <fresh-export> --setup-evidence <inventory.json>`. The FSM export can omit predefined rules. Capture every page of the authorized setup inventory for the same pod and release. Record the evidence source, scope `all-enabled`, `complete: true`, `ProcessEnv`, `ProcessRelease`, the export SHA-256 in `exportSha256`, and a `rows` array. Each row uses the exact string values for Name, Priority, FreezeDays, ClassificationCode and InUse. Resolve display labels from authoritative target mappings and preserve unknown or blank values. On PASS present every row of enabled, including setup-only predefined rules, with priority, freeze days, observed classification label and In use. Preserve the nested exportComparison discrepancies. If the setup capture omits an exported enabled row or contradicts a populated export field, refresh the pair before reporting a complete inventory. Without independent evidence the command reports INCOMPLETE. An export alone cannot certify name or priority availability across predefined rules, or determine source-specific grouping eligibility.

For classification requests, inspect the target setup lookup and resolve the exact meaning. Open a saved rule bearing that label and capture its Name, Priority and displayed classification. Bind the observed strings in JSON fields `source`, `Name`, `Priority`, `label`, `ProcessEnv`, `ProcessRelease` and `exportSha256` to a contemporaneous populated export. Run `resolve-classification --package <export> --setup-evidence <capture.json> --label <exact-label>`. If the label has no saved example, qualify it with an explicitly approved disposable setup save and export. Use the resulting portable code for the bound environment and release. Preserve existing excluded conditions by recording and reopening the saved expression before and after a classification-only import. Request 272716 qualified the Hardware to Software subscription transition on the enabled, unused E08 rule on CPTCXCSQY. Keep the exact field-specific approval and check the full populated export. For a new rule with exclusions, use the assisted setup route after approval. Enter the header and grouping, add the exact attribute, operator and value under Excluded Conditions, save, then reopen and compare the complete expression. Verify the header, grouping and translations by populated export.

For a classified create with an exclusion, the three CSV entities cannot represent the whole prompt. Offer the assisted Manage Contract Identification Rules setup-page route. Present the exact header, source grouping, context and exclusion expression before Save. After Save, reopen the named rule, read the grouping and the entire condition, then reconcile the independently exported header, languages and detail. Report the setup-page save and the CSV evidence separately. For a name-only create, ask for freeze days, priority, enabled status, source, attribute and matching group; clarify any exclusion or customer-boundary decision without deriving it from the rule name.

A grouping create requires source-backed ObjectLevel and parent priority. Set CopyReferenceFlag, ReferencePrefix and UseAsGroupNumberFlag only as requested. A nonempty prefix requires copy-reference enabled. On update, the existing detail supplies the unchanged parent priority. Confirm a source-specific eligible column and portable classification code from authoritative target evidence. Keep field-specific approval for unresolved updates. Check the old and new parent priority on every grouping detail and translation after a priority change.

The reported enable/disable round trip covers an unused rule. Freeze-period changes require their own field authority and live boundary evidence. Negative days fail prevalidation. Keep description clearing and grouping insertion on an in-use rule on hold. For a business objective such as grouping orders by PO, confirm whether to create or amend a rule, the customer boundary, whether PO alone defines the group, participating source types, blank PO handling, freeze period, name, priority, and enabled status. Confirm the exact source when Sales Order and DOO Sales Order are both plausible. For a prefix-only rule name, search the setup inventory across enabled and disabled rules, including predefined rows. If multiple names match, list the exact names and ask which one is intended before checking the requested priority. If the exact rule already has all requested values, report the saved values as a no-op. Rule renaming has no supported update route. Excluded conditions require a separately authorized executor with saved-state readback. For an in-use rule, distinguish a route hold from a proven application restriction. On the saved Customer PO Number rule, the setup page displayed the name and freeze period as read-only and disabled Add Row under Grouping Attributes. Inspect the exact target before citing these restrictions. Offer a separately scoped future-contract rule with its own priority and effective business scope. To test actual grouping, isolate applicable priorities, use eligible same-PO positives and different-PO controls, run Identify Customer Contracts through the transactional workflow, and verify contract IDs, line membership and process errors. A saved rule alone establishes configuration.

### Disposable CSV clear qualification

Use an empty Description field for a disabled, unused disposable rule on CPTCXCSQY release 11.13.27.01.0. Import 273704 and export 300104835854903 verified the header and both translation clears. Restoration 273763 and export 300104835855081 returned all 80 business rows to baseline. Verify each new import independently. Set the single header update's qualificationMode to disposable-description-clear, bind qualificationBaselineSha256 and qualificationRuleId to the reviewed populated export, and list both expectedTranslationChanges. Use a disabled, unused FSCR_TEST_CIR_ rule with known restorable text. When InUse is blank, inspect the saved rule and attach qualificationSetupReadback with source (Manage Contract Identification Rules), Name, Priority, Description, EnabledFlag, InUse, ProcessEnv and ProcessRelease. Record the actual observation before building the design. Obtain approval for the exact ZIP. Compare the full post-import export against three expected clears. A successful job with unchanged text leaves CSV clearing unqualified. Restore from the fresh export if needed and verify zero net business changes.
