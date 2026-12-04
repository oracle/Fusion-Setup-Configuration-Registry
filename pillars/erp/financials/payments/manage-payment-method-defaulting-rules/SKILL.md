---
skill_id: "erp.financials.payments.manage-payment-method-defaulting-rules"
name: "Manage Payment Method Defaulting Rules Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Payment Method Defaulting Rules under the Payments functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Payments"
functional_area_code: "ORA_FIN_PAYMENTS"
task_code: "IBY_MANAGE_PAYMENT_METHOD_DEFAULTING_RULES"
task_name: "Manage Payment Method Defaulting Rules"
parent_skill_id: "erp.financials.payments"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/payments/manage-payment-method-defaulting-rules/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/payments/manage-payment-method-defaulting-rules/current/"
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

# Manage Payment Method Defaulting Rules Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Payment Method Defaulting Rules` under `Payments`.

## Setup Task Skill Contract

- task_code: `IBY_MANAGE_PAYMENT_METHOD_DEFAULTING_RULES`
- task_name: `Manage Payment Method Defaulting Rules`
- parent_skill_id: `erp.financials.payments`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Payments`
- functional_area_code: `ORA_FIN_PAYMENTS`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Payment Method Defaulting Rules` under `Payments`.

## Setup Task Metadata

- Task name: `Manage Payment Method Defaulting Rules`
- Task code: `IBY_MANAGE_PAYMENT_METHOD_DEFAULTING_RULES`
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
- Functional area / Setup Object: `Payments`
- Setup task name: `Manage Payment Method Defaulting Rules`
- Setup task code: `IBY_MANAGE_PAYMENT_METHOD_DEFAULTING_RULES`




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

Use the parent functional-area skill `erp.financials.payments` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Supported Behavior and Limits

Amount-based rule creation is unavailable for this task through the UI, FSM import, service or REST. If requested, explain this limitation and stop before preparing an amount-based rule. Do not translate `AMOUNT` to `PAYMENT_AMOUNT`. Preserve every existing exported row and all ordinary field, reference, operator, ownership and lifecycle controls. This supported-task boundary does not claim that the transaction-time evaluator is unused. Authority: SRC-PRODUCT-LEAD-AMOUNT-20261104, product clarification relayed by the developer on 4 November 2026.

Manage rule names, payment methods, explicit priorities and conditional defaulting under the Payments task. Keep create and update intent distinct. Ask for the original rule name and intended effect; preserve unrelated rules and conditions. Do not infer a method, application, priority or organizational scope from the environment.

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: IBY_FD_PAYMENT_METHOD_DEFAULTING_RULE::BuName, IBY_FD_PAYMENT_METHOD_DEFAULTING_RULE::LegalEntity, IBY_FD_PAYMENT_METHOD_DEFAULTING_RULE::ORA_IBY_PARENT_PYMT_METHOD_DEF_RULE.PaymentMethodCode, IBY_FD_PAYMENT_METHOD_DEFAULTING_RULE::ORA_IBY_PARENT_PYMT_METHOD_DEF_RULE.PaymentRuleName, IBY_FD_PAYMENT_METHOD_DEFAULTING_RULE::ORA_IBY_PARENT_PYMT_METHOD_DEF_RULE.PaymentRulePriority, IBY_FD_PAYMENT_METHOD_DEFAULTING_RULE::OperatorCode, IBY_FD_PAYMENT_METHOD_DEFAULTING_RULE::RuleConditionEntrySequence, IBY_FD_PAYMENT_METHOD_DEFAULTING_RULE::RuleConditionTypeCode, ORA_IBY_PARENT_PYMT_METHOD_DEF_RULE::ApplicationShortName, ORA_IBY_PARENT_PYMT_METHOD_DEF_RULE::PaymentMethodCode, ORA_IBY_PARENT_PYMT_METHOD_DEF_RULE::PaymentRuleName, ORA_IBY_PARENT_PYMT_METHOD_DEF_RULE::PaymentRulePriority -->
<!-- fscr-update-fields: IBY_FD_PAYMENT_METHOD_DEFAULTING_RULE::RuleConditionEntrySequence, ORA_IBY_PARENT_PYMT_METHOD_DEF_RULE::PaymentRulePriority -->

The allowlists below are source-bounded field contracts, not live qualification. Source-unresolved fields remain visible and use only the active eligible application-validation choice after explicit acceptance. This never waives identity, key/audit, entity ownership, ambiguity, known invalid values, source-proven update restrictions or candidate approval.

Existing-rule imports discard business-unit, legal-entity and transaction-type condition elements. Existing condition operators cannot be changed by this route. Changing a rule name is not a qualified rename. UI defaults and transient headers do not establish persisted child conditions. End-date and deletion have no qualified task route; do not invent cleanup or promise atomic rollback.

## Resource Read Order

Read the six task resources below and apply their compiled validation graph and source-backed guardrails. Unresolved evidence does not become executable behavior. Run Book owns orchestration and Data Loader owns every import; resource validation never authorizes a write.

1. [Input validation](ora-resource/ora_input_validation.md)
2. [Dependency readiness](ora-resource/ora_dependency_readiness.md)
3. [Reference lookups](ora-resource/ora_reference_lookups.md)
4. [Defaulting rules](ora-resource/ora_defaulting_rules.md)
5. [Design enforcement](ora-resource/ora_design_enforcement.md)
6. [Error handling](ora-resource/ora_error_handling.md)
7. [Compiled task graph](ora-resource/ora_rule_registry.json)

## Execution and Verification

Run Book owns business inputs and orchestration. Route exact-task exports through shared.setup-export.task-level-export, validation through the declared validators, and every import through core.data-loader. Keep FSM mode and empty businessObject. Use the exact ASM_SETUP_CSV_METADATA.xml ObjectShortName as package/task identity.

Follow the selected Data Loader's current approval and retention protocol. Keep captured records and preview in the same interactive process when required; never persist forbidden approval envelopes, invent a submission path or replay a failed/uncertain import. Static preparation is not import authority. Require fresh exact-task evidence of the requested persisted change, unrelated-row preservation and any restoration/residual state; obtain the human completion decision. Report Fusion execution and Run Book synchronization separately.

The customer task, functional descriptor and runtime remain deployed. Developer catalogs, fixtures, cleanup approvals and test policy belong under the functional area's noship folder; they cannot become customer prerequisites or product rules. Do not store environment details, credentials, customer exports or local paths here.

## Source Boundaries

The same-task package models a parent and condition CSV with27 attributes. Service import matching uses PaymentRuleName; condition update selection uses parent ID and type, taking a first match. Require unambiguous existing targets. New-rule conditions use parent/type/operator/canonical-value identity, with operation-bound BU/LE reference evidence. A child-only package includes its explicit parent context with blank audits and unchanged business values. PaymentRuleName, PaymentMethodCode and RuleConditionValue enforce EO maxima of240,30and240 Java UTF-16 code units respectively, also on dotted context aliases. Supplied ADF/FSM binaries corroborate counting and missing-parent checks; their deployed revision and database byte/character capacity remain unverified. Complete condition-type enumeration and some import defaults/references retain evidence gaps. The exact applcore ApplicationPVO is unavailable in reviewed source. Supplied setup seed and MigratorHelper binary revisions are unverified; never claim equivalence to deployed code.

The optional payment-method GET confirms a read-only preflight contract, not FSM write eligibility. Product documentation explains prioritized matching and source-product/organizational/transaction/domestic-foreign factors. Business and field rules use the exact sources indexed below.

## Evidence Index

- SRC-REVIEW-20261110-CSV-PARENT: Controlled authoring reference. The supplied FSM transform links child rows to explicit parent-row identities; its binary revision is not verified against deployment. Child-only live qualification remains separate.
- SRC-REVIEW-20261110-CONDITION-IDENTITY: Controlled authoring reference. New-condition uniqueness uses parent/type/operator/value. BU/LE canonical resolution and exact child-set persistence require fresh evidence; existing-update ambiguity rejection remains unchanged.
- SRC-REVIEW-20261110-EO-PRECISION: Controlled authoring reference. EO maxima and supplied ADF String precision counting support Java UTF-16 limits. This is not proof of deployed database byte capacity, character set or matching binary revision.
- SRC-REVIEW-20261110-NULL-SEQUENCE: Controlled authoring reference. Child entry sequence is nullable NUMBER(18,0). Explicit-null restoration requires fresh reconciliation; source nullability alone is not live qualification.

- SRC-PUBLIC-26D-INDEX: [Oracle Financials 26D Get Started](https://docs.oracle.com/en/cloud/saas/financials/26d/) — 26D; reviewed 2026-10-30.
- SRC-PUBLIC-26C-DEFAULTING: [Payment Method Defaulting](https://docs.oracle.com/en/cloud/saas/financials/26c/faipp/payment-method-defaulting.html) — 26C; exact topic reviewed 2026-10-30.
- SRC-PUBLIC-26D-METHOD-LOV: [Get all payment methods](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-disbursementpaymentmethodslov-get.html) — 26D; reviewed 2026-10-30.
- SRC-CODE-20261030-001: Controlled authoring reference. Detailed provenance/revision limits are retained outside the contribution; deployed implementation equivalence remains unqualified.
- SRC-CODE-20261030-002: Controlled authoring reference. Detailed provenance/revision limits are retained outside the contribution; deployed implementation equivalence remains unqualified.
- SRC-CODE-20261030-003: Controlled authoring reference. Detailed provenance/revision limits are retained outside the contribution; deployed implementation equivalence remains unqualified.
- SRC-CODE-20261030-004: Controlled authoring reference. Detailed provenance/revision limits are retained outside the contribution; deployed implementation equivalence remains unqualified.
- SRC-CODE-20261030-005: Controlled authoring reference. Detailed provenance/revision limits are retained outside the contribution; deployed implementation equivalence remains unqualified.
- SRC-CODE-20261030-006: Controlled authoring reference. Detailed provenance/revision limits are retained outside the contribution; deployed implementation equivalence remains unqualified.
- SRC-CODE-20261030-007: Controlled authoring reference. Detailed provenance/revision limits are retained outside the contribution; deployed implementation equivalence remains unqualified.
- SRC-CODE-20261030-008: Controlled authoring reference. Detailed provenance/revision limits are retained outside the contribution; deployed implementation equivalence remains unqualified.
- SRC-CODE-20261030-009: Controlled authoring reference. Detailed provenance/revision limits are retained outside the contribution; deployed implementation equivalence remains unqualified.
- SRC-CODE-20261030-010: Controlled authoring reference. Detailed provenance/revision limits are retained outside the contribution; deployed implementation equivalence remains unqualified.
- SRC-CODE-20261030-011: Controlled authoring reference. Detailed provenance/revision limits are retained outside the contribution; deployed implementation equivalence remains unqualified.
- SRC-CODE-20261030-012: Controlled authoring reference. Detailed provenance/revision limits are retained outside the contribution; deployed implementation equivalence remains unqualified.
- SRC-CODE-20261030-013: Controlled authoring reference. Detailed provenance/revision limits are retained outside the contribution; deployed implementation equivalence remains unqualified.
- SRC-CODE-20261030-014: Controlled authoring reference. Detailed provenance/revision limits are retained outside the contribution; deployed implementation equivalence remains unqualified.
- SRC-LOCAL-SEED-20261102-001: Controlled authoring reference. Detailed provenance/revision limits are retained outside the contribution; deployed implementation equivalence remains unqualified.
- SRC-LOCAL-SEED-20261102-002: Controlled authoring reference. Detailed provenance/revision limits are retained outside the contribution; deployed implementation equivalence remains unqualified.
- SRC-HELP-IBY-PAYMENTS-IMPLEMENT: [How You Implement Payables and Payments](https://docs.oracle.com/en/cloud/saas/financials/26d/facsf/how-you-implement-payables-and-payments.html) — 26D; reviewed 2026-11-02.
- SRC-RESOLVER-20261102-001: Controlled authoring reference. Detailed provenance/revision limits are retained outside the contribution; deployed implementation equivalence remains unqualified.
- SRC-RESOLVER-20261102-002: Controlled authoring reference. Detailed provenance/revision limits are retained outside the contribution; deployed implementation equivalence remains unqualified.
- SRC-RESOLVER-20261102-003: Controlled authoring reference. Detailed provenance/revision limits are retained outside the contribution; deployed implementation equivalence remains unqualified.
- SRC-RESOLVER-20261102-004: Controlled authoring reference. Detailed provenance/revision limits are retained outside the contribution; deployed implementation equivalence remains unqualified.
- SRC-RESOLVER-20261102-005: Controlled authoring reference. Detailed provenance/revision limits are retained outside the contribution; deployed implementation equivalence remains unqualified.
- SRC-RESOLVER-20261102-006: Controlled authoring reference. Detailed provenance/revision limits are retained outside the contribution; deployed implementation equivalence remains unqualified.
- SRC-DEPENDENCY-20261102-001: Controlled authoring reference. Detailed provenance/revision limits are retained outside the contribution; deployed implementation equivalence remains unqualified.
- SRC-DEPENDENCY-20261102-002: Controlled authoring reference. Detailed provenance/revision limits are retained outside the contribution; deployed implementation equivalence remains unqualified.
- SRC-DEPENDENCY-20261102-003: Controlled authoring reference. Detailed provenance/revision limits are retained outside the contribution; deployed implementation equivalence remains unqualified.
- SRC-PUBLIC-26C-LEGAL-LOV: [Get all legal entities](https://docs.oracle.com/en/cloud/saas/financials/26c/farfa/op-legalentitieslov-get.html) — 26C; exact 26D page inaccessible through web tool on 2026-11-02.
- SRC-DEPENDENCY-20261102-004: Controlled authoring reference. Detailed provenance/revision limits are retained outside the contribution; deployed implementation equivalence remains unqualified.
- SRC-DEPENDENCY-20261102-005: Controlled authoring reference. Detailed provenance/revision limits are retained outside the contribution; deployed implementation equivalence remains unqualified.
- SRC-DEPENDENCY-20261102-006: Controlled authoring reference. Detailed provenance/revision limits are retained outside the contribution; deployed implementation equivalence remains unqualified.
- SRC-DEPENDENCY-20261102-007: Controlled authoring reference. Detailed provenance/revision limits are retained outside the contribution; deployed implementation equivalence remains unqualified.
- SRC-LOCAL-HELPER-20261102-001: Controlled authoring reference. Detailed provenance/revision limits are retained outside the contribution; deployed implementation equivalence remains unqualified.
