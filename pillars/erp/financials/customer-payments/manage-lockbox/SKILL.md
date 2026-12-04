---
skill_id: "erp.financials.customer-payments.manage-lockbox"
name: "Manage Lockbox Setup Task Guidance"
description: "Reviews Receivables lockboxes and prepares exact-key contact name and telephone updates from same-task FSM exports for governed Data Loader validation and approval."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Customer Payments"
functional_area_code: "ORA_FIN_CUSTOMER_PAYMENTS"
task_code: "AR_MANAGE_LOCKBOX"
task_name: "Manage Lockbox"
parent_skill_id: "erp.financials.customer-payments"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/customer-payments/manage-lockbox/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/customer-payments/manage-lockbox/current/"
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
  - "An approved FSM import through Core Data Loader can change the specified contact fields of the matched lockbox."
required_privileges: []
---

<!-- fscr-supported-operations: update -->
<!-- fscr-update-fields: AR_LOCKBOX::ContactName, AR_LOCKBOX::Telephone -->

# Manage Lockbox

## Purpose

Run the adapter from the active project directory or pass its path with `--workspace-root`. For offline testing, select the test workspace. All requested output files, including reports, must be inside that directory.

The offline adapter is fixed to `AR_MANAGE_LOCKBOX`. It accepts the reviewed descriptor at its installed location or at a caller-supplied path. Changing the task, schema, writable fields, defaults, operation or override policy requires a reviewed runtime change.

Review an existing Receivables lockbox or prepare an update to its contact name or telephone. For example, “Update the contact name on lockbox 0007 for bank 002 in the Eastern set.” For a list or spreadsheet, collect the same key and requested changes for each row. Route transmission format setup and receipt processing to their own tasks.

## Runtime workflow

1. Establish the implementation project and intended target. Use the parent Customer Payments skill for sequencing. When an export is needed, reach `shared.setup-export.task-level-export` through the project workflow. Keep the template and current-data export under the project’s exports directory.
2. Inspect the exact-task XML and CSV before interpreting the records. The observed package has `AR_LOCKBOX.csv`, `ASM_SETUP_CSV_METADATA.xml`, and one business object at `/LockboxVO/LockboxVORow`. Validate the release, environment, status, ordered 74-field header and metadata. Treat package drift as a finding requiring review.
3. Find a requested record using the bank origination number, lockbox number and reference data set code together. Keep both numbers as text, including leading zeros. For a missing part, ask for the smallest clarification needed. An absent match supports an absence finding only for the supplied export scope and time.
4. Review the source, method, set assignment, business unit and bank account together when those values are material. Apply the task rules below. For a multiple-row request, identify every incomplete, ambiguous or conflicting row before presenting the design.
5. Report the exact match, requested settings, dependencies, unresolved decisions and any scope limitation. Identify untouched rows and fields. Retain data-sensitive evidence in the project. Record the review and its evidence references using the workspace and token policies above.

## Existing lockbox updates

The application module resolves SetCode to SetId. The view object's LockBoxAltKey and the entity object's alternate key identify the existing record by bank origination number, lockbox number and set. The setup migrator updates the XML primary key from that alternate key before reading the XML and committing. Require exactly one match in the current export and keep all three key parts unchanged.

Accept ContactName up to 30 characters and Telephone up to 20. Treat both as text and preserve phone formatting. Show the old and requested value for each changed field. Preserve omitted fields and all unrelated rows. A no-op yields a verification result. Preflight every row of a bulk update before packaging any row.

The active Run Book owns the normalized design, preservation checks and design confirmation. After confirmation, the task adapter prepares the immutable FSM candidate offline. The Run Book hands its target, task code, artifact path, SHA-256, validation results and design reference to `core.data-loader`. Core Data Loader verifies the environment, obtains candidate-specific approval, submits the FSM import once and records the process result. Require terminal success, zero failed rows, resolved warnings and fresh exact-task export reconciliation of every change and preserved value. Any restoration requires a fresh baseline, its own design and approval. Live import and restoration have yet to be qualified.

The application module declares create, update, merge and delete capabilities for its Lockbox view usage. The available exact-task CSV update contract covers the two contact fields. CSV insert requirements, rekey behavior and physical deletion/cleanup remain unqualified, so this adapter exposes no create, merge, rekey or delete operation. For an update field explicitly classified as evidence-unresolved by the adapter, apply deterministic rules first. Offer target evidence or a governed application-validation decision for the exact remaining field and operation. Explain the uncertainty and likely rejection, retain explicit acceptance in the blueprint and immutable preview, then follow the ordinary design, candidate and reconciliation gates. This option cannot waive a key change, service-owned field, invalid value, failed prerequisite, malformed package, unresolved identity, unsupported operation or missing authorization.

## Source-Backed Task Behavior

- Enforce the 25-character entity validation limit on the CSV key BankOriginationNumber. Preserve leading zeros and reject an overlength value without truncating it. The physical column has capacity for 30 characters. `SRC-LOCKBOX-EO`
- Create requires additional evidence for Status, the set resolved from SetCode, and BatchSourceSeqId resolved from the receipt source and its business unit. Verify set assignment, Manual source type, default receipt method, default bank account and automatic batch numbering in the target. These prerequisites establish neither a complete create payload nor an import default. An application-validation choice cannot enable create, waive identity or substitute for a known required assignment.
- Match the incoming SetCode to the target SetId, then match the unmodified lockbox number, bank origination number and set. The XML importer replaces the source identifier with the existing primary key, reads the XML, then commits. `SRC-LOCKBOX-AMIMPL`
- Accept existing-row updates to ContactName (30 characters) and Telephone (20 characters). Both map through the primary view to nullable entity fields. Validate the supplied string length and preserve omitted values. `SRC-LOCKBOX-VO` · `SRC-LOCKBOX-EO`
- Record eligible unresolved update fields separately from supported contact fields. Apply known validation, reference and identity rules before offering exact-field application validation. Keep the implementor’s acceptance, the warning and the approval context with the immutable preview.
- Treat create, merge and delete as declared service capabilities awaiting distinct CSV operation evidence. Physical deletion and cleanup have no qualified route in this skill. `SRC-LOCKBOX-AM`
- Verify the receipt source’s business unit belongs to the lockbox set, with Manual source type, automatic batch numbering, a default receipt method and bank account. Revalidate these prerequisites only when relevant to the requested design. [Oracle receipt-source eligibility](https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/why-can-t-i-find-a-receipt-source-in-the-lockbox.html)
- For a bulk update, validate the entire set before producing an immutable candidate. Reconcile each requested delta and every preserved row after a successful import. A source-backed contract and a passed offline test do not establish live qualification.

## Task resources

- [Input validation](ora-resource/ora_input_validation.md)
- [Baseline and reference lookups](ora-resource/ora_reference_lookups.md)
- [Dependency readiness](ora-resource/ora_dependency_readiness.md)
- [Defaults and preservation](ora-resource/ora_defaulting_rules.md)
- [Design enforcement](ora-resource/ora_design_enforcement.md)
- [Error handling](ora-resource/ora_error_handling.md)
- [Compiled task rules](ora-resource/ora_rule_registry.json)

## Product references

Lockbox receipt sources use Manual type and automatic batch numbering, with a default receipt method and bank account in a business unit associated with the lockbox set. Claims have additional setup prerequisites. [Receipt source eligibility](https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/why-can-t-i-find-a-receipt-source-in-the-lockbox.html) · [Lockbox claims](https://docs.oracle.com/en/cloud/saas/financials/26d/faofc/channel-revenue-management-claim-creation-and-settlement-for.html)

The definition table records a unique combination of lockbox number, bank origination number and set identifier. Its status and automatic scheduling dates have different meanings. Use the exact task metadata and data export for the package representation. [Oracle Financials table definition](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/arlockboxesall-12368.html)
