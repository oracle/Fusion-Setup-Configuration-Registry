---
skill_id: "erp.financials.expenses.manage-corporate-card-issuers"
name: "Manage Corporate Card Issuers Setup Task Guidance"
description: "Prepare issuer/address FSM creation and separately plan validated REST payment-method assignments for an existing issuer-address payee. REST tenant qualification and exact-change approval are required."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Expenses"
functional_area_code: "FIN_EXPENSES_DEPLOYED"
task_code: "EXM_MANAGE_CORPORATE_CARD_ISSUERS"
task_name: "Manage Corporate Card Issuers"
parent_skill_id: "erp.financials.expenses"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "hybrid"
owner_team: "ERP financials pillar team"
version: "0.1.6"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "payment_method_request (optional; environment, issuer, site, requested method)"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
  - "payment_method_result (when requested; separate from FSM result)"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/expenses/manage-corporate-card-issuers/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/expenses/manage-corporate-card-issuers/current/"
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
  - "Reads scoped organization and address evidence through the core REST client after Task Hook selects the declared lookup."
  - "Delegates approved imports to core.data-loader; the local adapter performs no network calls."
  - "When the REST payment route is selected, uses the core REST client for read-only payee/method qualification and readback; assignment writes require a qualified core.data-loader contract and its approval workflow, and remain blocked until that contract is qualified."
required_privileges:
  - "Payment REST route requires authorized read/manage external payees and payment-method assignments for the exact target; verify tenant grants before mutation."
---

# Manage Corporate Card Issuers Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Corporate Card Issuers` under `Expenses`.

## Setup Task Skill Contract

- task_code: `EXM_MANAGE_CORPORATE_CARD_ISSUERS`
- task_name: `Manage Corporate Card Issuers`
- parent_skill_id: `erp.financials.expenses`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Expenses`
- functional_area_code: `FIN_EXPENSES_DEPLOYED`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Corporate Card Issuers` under `Expenses`.

## Setup Task Metadata

- Task name: `Manage Corporate Card Issuers`
- Task code: `EXM_MANAGE_CORPORATE_CARD_ISSUERS`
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
4. Only after the task-specific qualification gates below pass, hand import to `core.data-loader`. Use the immutable candidate and the ordered Task Hook results for that handoff.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `Expenses`
- Setup task name: `Manage Corporate Card Issuers`
- Setup task code: `EXM_MANAGE_CORPORATE_CARD_ISSUERS`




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

Use the parent functional-area skill `erp.financials.expenses` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Payment method through REST

When REST is authorized, select [the payment-method REST workflow](references/payment-method-workflow.md). The offline planner resolves a tenant method and an existing address-level payee, prepares a create or update assignment, and checks independent readback. All network calls use core.fusion-api.rest-api-client. Its first supported method is Check; missing payees, replacing another primary method and bank-dependent methods remain explicit qualification gaps. A plan is not approval or live success. If the user requires FSM only, retain BLOCKED_FSM_CONTRACT; never silently switch routes.

## Source-Backed Task Behavior

- The reviewed issuer import hook creates missing party/site/address records; it does not update existing issuer/site scalar values. This new-issuer route rejects observed existing party or site identities. Source: SRC-CS-IMPORT; references/operation-contracts.md.
- Only the 18 input fields marked supported in references/field-contracts.md are serialized. Exported payment, company-account and other fields do not imply issuer-import ownership. Source: SRC-CS-IMPORT.
- Both issuer CSV aliases share the seeded XML target and carry the identical requested delta; the four dependency CSVs remain header-only. Source: SRC-CS-SEED; references/adapter-semantics.md.
- Repeated baseline usage rows are legitimate evidence; preserve every non-audit baseline row and its multiplicity. Requested logical targets must be unique. Source: SRC-FSM-PACKAGE; references/adapter-semantics.md.
- Blank site name derives EXM_PARTY_SITE_ plus PartyName. Module fallback/inheritance follows the reviewed import hook; never invent different defaults. Source: SRC-CS-IMPORT; ora-resource/ora_defaulting_rules.md.
- A/I/M are reviewed status codes. Exact deployed field limits, new-status semantics, territory/geography and module rules require qualified reference evidence; known EO precision ceilings do not establish byte units. Source: SRC-CS-EO; SRC-CS-SITEEO; references/issuer-evidence-contract.md.
- An issuer without a company-account association can be absent from the task export. Independent organization/address/usage readback verifies creation; export reconciliation verifies baseline preservation separately. Source: SRC-CS-IMPORT; references/verification-route.md.

## Qualification boundary

The task-owned offline adapter builds and validates create-only delta packages against an exact matching template/current pair. Both issuer CSV aliases must serialize the same requested delta because they share one seeded XML target; the other four CSVs remain header-only. The baseline may contain repeated usage rows; all their multiplicities remain protected. Ordinary scalar updates to an existing issuer and existing site are unsupported by the reviewed FSM issuer import path and must be rejected; never reinterpret them as create. The importer has an additive missing-site branch, but this new-issuer route rejects an existing party or site; do not silently select that separate scenario. End-date, clear, rename and deletion remain unqualified. Return MISSING for create readiness gaps and preserve intent. Evaluate unresolved reference checks through Task Hook. A user waiver must name the failed checks and remain visible; it never replaces import approval.

Read ora-resource/ora_input_validation.md, ora_dependency_readiness.md, ora_reference_lookups.md, ora_defaulting_rules.md, ora_design_enforcement.md and ora_error_handling.md, then the compiled registry and active core rule execution guide. Review references/field-contracts.md and references/evidence.md for source boundaries.

Run Book owns input/orchestration; core.data-loader owns issuer FSM candidate processing, preview, approval and writes. The separately selected payment workflow uses the core REST client only for read-only qualification and readback. Payment-assignment preparation, preview, exact-load approval and submission belong to core.data-loader; execution remains blocked until its registered assignment contract is qualified, as specified in references/payment-method-workflow.md. No task-local HTTP client, SQL or browser-write fallback is introduced. Canonical placement is Financials / Expenses; Procurement / Self Service Procurement is a catalog cross-listing, not a second implementation.

## Validation and recovery

Preflight exact task, operation, safe project paths, current package/template, target identity, privileges and source contracts. Persist only sanitized diagnostics in the active project; never persist secrets. Failure classes and bounded recovery are in ora_error_handling.md. Mutation retries require core's explicit idempotency or approval discipline. Never infer success from job initiation or export absence.

Owner: ERP financials pillar team. Required semantic review: Expenses product owner and FSCR QA. Source evidence is from the fixed CodeSearch project plus Oracle Financials 26D documentation; no live 26.10 environment was qualified.

## Validation coverage and target qualification

Before accepting an operation, review [validation contract](references/validation-contract.md) alongside field and operation contracts. Its unresolved checks remain blocking. Use scripts/fsm_task_adapter.py for normalization, build, validation, determinism and export reconciliation. Its business input checker cannot be skipped by calling the adapter directly. Before core submission, execute scripts/check_issuer_readiness.py preflight against the exact candidate and fresh tenant evidence; after import execute its verify command with independent organization/address/usage readback and the fresh preservation export. Follow [the executable validation and evidence contract](references/issuer-evidence-contract.md) for JSON/CSV/XLSX intake, required collection provenance, freshness, hashes, partial outcomes and retry handling. Offline package PASS is not submission readiness; no synthetic receipt or old waiver qualifies a new environment.

## New issuer testing

For create-test preparation or resumption, follow [the create-test workflow](references/create-test-workflow.md). Report the current open gate and evidence needed. This route prepares a reviewable candidate and hands it to core.data-loader; it preserves unresolved findings and separate import approval.

## Environment and release QA handoff

For a different environment/release or QA campaign, use [qa-handoff.md](references/qa-handoff.md). `scripts/issuer_qa_handoff.py` checks source-package compatibility, prepares exact core GET requests and normalizes audited party/territory pages locally. It never promotes a partial read to tenant readiness. Complete reference evidence, immutable candidate approval and independent verification remain required. Test-only retention policy is in the noship bundle; it grants no standing import approval.
