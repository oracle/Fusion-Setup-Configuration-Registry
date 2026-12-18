---
skill_id: "erp.financials.cash-management.manage-bank-statement-transaction-creation-rules"
name: "Manage Bank Statement Transaction Creation Rules Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Bank Statement Transaction Creation Rules under the Cash Management functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Cash Management"
functional_area_code: "ORA_CE_CASH_MGMT_BANK"
task_code: "CE_MANAGE_BANK_STATEMENT_TRANSACTION_CREATION_RULES"
task_name: "Manage Bank Statement Transaction Creation Rules"
parent_skill_id: "erp.financials.cash-management"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/cash-management/manage-bank-statement-transaction-creation-rules/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/cash-management/manage-bank-statement-transaction-creation-rules/current/"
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
    - "11.13.27.01.0 export/source evidence; revalidate target runtime and other releases"
side_effects:
  - "Prepares project design and package artifacts; Fusion changes require approved Run Book/Data Loader execution."
  - "An approved account-segment import may create a missing GL account combination."
required_privileges:
  - "Effective Functional Setups and task-specific entitlements verified for the selected executor and environment before export or candidate handoff."
---

# Manage Bank Statement Transaction Creation Rules Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Bank Statement Transaction Creation Rules` under `Cash Management`.

## Setup Task Skill Contract

- task_code: `CE_MANAGE_BANK_STATEMENT_TRANSACTION_CREATION_RULES`
- task_name: `Manage Bank Statement Transaction Creation Rules`
- parent_skill_id: `erp.financials.cash-management`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Cash Management`
- functional_area_code: `ORA_CE_CASH_MGMT_BANK`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Bank Statement Transaction Creation Rules` under `Cash Management`.

## Setup Task Metadata

- Task name: `Manage Bank Statement Transaction Creation Rules`
- Task code: `CE_MANAGE_BANK_STATEMENT_TRANSACTION_CREATION_RULES`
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
- Functional area / Setup Object: `Cash Management`
- Setup task name: `Manage Bank Statement Transaction Creation Rules`
- Setup task code: `CE_MANAGE_BANK_STATEMENT_TRANSACTION_CREATION_RULES`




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

Use the parent functional-area skill `erp.financials.cash-management` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## BSTC scope and source boundary

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: CE_CASHFLOW_MAPPING_RULE::AccountingFlag, CE_CASHFLOW_MAPPING_RULE::ActiveFlag, CE_CASHFLOW_MAPPING_RULE::BankTrxType, CE_CASHFLOW_MAPPING_RULE::BuName, CE_CASHFLOW_MAPPING_RULE::Description, CE_CASHFLOW_MAPPING_RULE::GlCashSegments, CE_CASHFLOW_MAPPING_RULE::GlOffsetSegments, CE_CASHFLOW_MAPPING_RULE::LedgerName, CE_CASHFLOW_MAPPING_RULE::LegalEntityIdentifier, CE_CASHFLOW_MAPPING_RULE::RuleName, CE_CASHFLOW_MAPPING_RULE::SearchField, CE_CASHFLOW_MAPPING_RULE::SearchStringTxt, CE_CASHFLOW_MAPPING_RULE::StmtTrxType, CE_CASHFLOW_MAPPING_RULE::TrxCode -->
<!-- fscr-update-fields: CE_CASHFLOW_MAPPING_RULE::AccountingFlag, CE_CASHFLOW_MAPPING_RULE::ActiveFlag, CE_CASHFLOW_MAPPING_RULE::BankTrxType, CE_CASHFLOW_MAPPING_RULE::BuName, CE_CASHFLOW_MAPPING_RULE::Description, CE_CASHFLOW_MAPPING_RULE::GlCashSegments, CE_CASHFLOW_MAPPING_RULE::GlOffsetSegments, CE_CASHFLOW_MAPPING_RULE::LedgerName, CE_CASHFLOW_MAPPING_RULE::LegalEntityIdentifier, CE_CASHFLOW_MAPPING_RULE::SearchField, CE_CASHFLOW_MAPPING_RULE::SearchStringTxt, CE_CASHFLOW_MAPPING_RULE::StmtTrxType, CE_CASHFLOW_MAPPING_RULE::TrxCode -->

This task creates or updates bank statement transaction creation rule definitions. Bank-account assignment, account rule sequencing, running transaction creation, transaction-code maintenance and prerequisite setup creation require their own selected workflows. The FSM business object is CE_CASHFLOW_MAPPING_RULE; archive ObjectShortName is CE_MANAGE_BANK_STATEMENT_TRANSACTION_CREATION_RULES. Keep businessObject empty for FSM routing.

Source evidence is FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64 label 261125.0001.S and exact-task exports identifying 11.13.27.01.0. Revalidate deployed behavior and maintenance compatibility before live use. The newest accessible public index is 26D; the exact task Help uses a reviewed 26C fallback and primary CE_JE_MAPPINGS EDM uses 26A after newer-page access failures. Neither older documentation nor a source label proves deployed behavior.

## Read order and plan

Read ora-resource/ora_input_validation.md, ora_dependency_readiness.md, ora_reference_lookups.md, ora_defaulting_rules.md, ora_design_enforcement.md and ora_error_handling.md in that order. Load the compiled ora-resource/ora_rule_registry.json and use the repository rule planner for this exact task. Check source anchors and readiness. Incomplete readiness remains visible; no task-local code replaces central planning or governance.

## Governed task workflow

1. Confirm exact rule definitions and requested create/update scope. Verify the selected environment, signed-in executor and effective Functional Setups plus task-specific privileges, directly assigned or inherited, before routed export or candidate handoff. A direct role list without effective expansion and prior unrelated successful calls do not establish current access.
2. Obtain fresh same-task template/current data through shared.setup-export.task-level-export. Use the template's actual CSV header order and map metadata by name. Require exact row width after RFC CSV parsing; preserve every member, trailing blanks, quoted embedded newlines, unrequested fields and unrelated rows. Do not use transaction-code or bank-account ZIPs as rule packages. Source packages and customer values remain untracked project evidence.
3. Resolve exact RuleName identity and applicable references. The existing-only GL preflight is Confirmed for the reviewed GET contract and current visible lookup evidence. External transaction subtype and the separate mutating FSM account resolver remain Partial. Apply candidate-specific checks: independently verify any requested GL account against its selected COA and physical segment mapping; stop missing or ambiguous matches. Preserve unrequested blank subtype from a fresh baseline, and block nonblank subtype introduction, change or clearing. Do not invent a resolver, internal ID, account value or subtype. Separate operation support from field certainty. Eligible unresolved fields may use a governed application-validation choice only when the active contract permits it; acceptance never bypasses known invalid values, audit/identity controls or required safety checks. Transaction types are extensible; seed codes are not an exhaustive tenant whitelist.
4. Review the resulting rule criteria and accounting/active flags. Account resolution may create a missing GL combination: disclose that effect, qualify intended legal entity/ledger/COA and physical segment positions, and include it in candidate approval. Never run that routine as a read-only preflight. Protect application-managed audit history. Rule rename, package end-date and physical FSM deletion are not qualified. ActiveFlag inactivation is update.
5. Prepare and validate the exact candidate, then hand off through the active Run Book and core.data-loader. The first submission prepares validation/immutable preview only. Stop before mutation for the active contract's separate candidate-bound approval; changed inputs invalidate approval. This skill and its offline helper are not import clients. No browser, direct REST/SQL or local substitute may bypass an unavailable owning route.
6. After separately approved submission, preserve the original accepted identity and use the active status workflow. Reconcile a fresh exact-task export against the baseline, requested effects and unrelated state. Import permits partial failure: a process result alone proves neither business completion nor absence of changes. Keep execution, persistence verification and Run Book progress synchronization separate. Human completion/retry decisions remain required; otherwise leave the task In Progress. Not Applicable requires task-specific scope evidence.

## Existing GL account evidence before candidate generation

The offline runtime checks `glAccountEvidence` during normalize, build and
candidate validation when cash/offset segments are requested. A ledger change
also rechecks every preserved nonblank account against the new ledger. A generic
`prerequisites.status=satisfied` assertion cannot substitute for these checks.

The owning authenticated workflow must acquire complete current lookup pages
through `core.fusion-api.rest-api-client` and independently qualify the COA
physical mapping, selected executor and intended legal-entity/ledger context.
The helper performs no HTTP, login, export, SOAP, account creation or import.
Caller-provided JSON is evidence input, not proof of authenticated acquisition.

For each affected operation, include one `glAccountEvidence` record containing
`operationId`, `observedAt` (timezone-aware, within 24 hours), `context`,
`definitions`, `pages` and the exact verified `ledger` row. Context contains
`environment`, `principal`, `ledger_name`, `ledger_id`, `coa_id`,
`baseline_sha256`, the 30-slot `physical_fields` array and ISO `as_of` date.
Bind that date to `resolvedScope.businessDate` and the principal to
`resolvedScope.executor`; the workflow must verify the executor and select the
current business date. Definitions map `column_name`, `segment_code` and `name`
to the account response's dynamic fields; retain all physical gaps and leading
zeros. Pages are the complete COA-scoped `accountCombinationsLOV` responses,
including the terminal page. Preserve the original authenticated observations
and their hashes in the selected project; do not manufacture receipts.

Missing, stale, ambiguous, incomplete, ineligible, differently scoped or unused
evidence stops candidate preparation. The guard validates the requested values
and the baseline binding itself. It does not qualify hidden-row uniqueness,
concurrent changes, deployed FSM persistence or a new nonblank subtype route.
The underlying import resolver remains Partial and may create combinations;
normal immutable preview/approval and fresh-export reconciliation still apply.
For a reverse GL change, normalize a new reverse design with fresh account
evidence. Supply that context explicitly to `rollback --reverse-evidence` as a
JSON object containing only `resolvedScope` and `glAccountEvidence`. The command
derives restored keys and values only from the original export; the evidence
cannot supply replacement business values. It validates the new observations
against the fresh post-forward export using the same account guard. Missing or
invalid proof stops preparation. No network request or account creation occurs.

## Failure, timeout and recovery

Classify input validation, catalog mismatch, auth/authz, transport/environment, Fusion API, process timeout, process failed, artifact persistence and approval blockers. Show the affected rule/field and sanitized diagnostics. Stop before retrying rejected, partial or uncertain mutations. On timeout or lost response, show original process/request identity, last known status, elapsed wait and supported status-check path; never resubmit automatically. No delete cleanup or rollback guarantee is asserted; reverse updates require exact baseline and qualification.

Use the owning authentication workflow for access failures; never disable TLS verification. Keep credentials, tokens, private keys and protected runtime envelopes out of outputs and retention contrary to the active contract. Persist only permitted sanitized evidence under the selected project and track token usage through the generated manifest policy.

## Examples

“Create a bank statement transaction creation rule” starts bounded collection of RuleName, the intended legal entity and complete statement-line criteria. It does not create prerequisites or submit a package.

“Update the description of rule SYNTHETIC_BSTC_RULE to Bank fees” targets the exact existing RuleName and preserves all other state. This synthetic illustration is not a target record or approval.

“Deactivate rule SYNTHETIC_BSTC_RULE” requests a reviewed ActiveFlag update. A request to delete requires a separately qualified removal path.

## Evidence references

Exact internal source links and bounded claims are indexed in ora-resource/ora_reference_lookups.md. Public business overview: https://docs.oracle.com/en/cloud/saas/financials/26c/faipp/overview-of-bank-statement-transaction-creation-rules.html (26C fallback). Table corroboration: https://docs.oracle.com/en/cloud/saas/financials/26a/oedmf/cejemappings-30152.html (26A fallback; primary table, not underscore audit table).

## Source-Backed Task Behavior

- Create/update authoring uses CE_CASHFLOW_MAPPING_RULE and exact RuleName identity. Generic service operation declarations do not qualify every field, rename or FSM delete. Sources: SRC-CODE-AMIMPL, SRC-CODE-AM, SRC-CODE-VO, SRC-CODE-EO, SRC-CODE-BO-SEED.
- SearchField and SearchStringTxt must be paired; at least one resolved transaction code, statement type or complete search pair identifies statement lines. Known diagnostics are CE_CT_SEARCH_STRING_NULL and CE_BSTCR_LINE_CRITERIA. Sources: SRC-CODE-EO, SRC-CODE-EOIMPL.
- AccountingFlag and ActiveFlag use Y/N and EO-declared Y defaults; show and explicitly serialize reviewed create defaults. BankTrxType and StmtTrxType use extensible CE_TRX_TYPE; SearchField uses CE_BSTCR_SEARCH_FIELDS. For this 26.10 contribution, use only the release-matched choices and exclusions in ora-resource/ora_reference_lookups.md; later-release columns or lookup seeds do not establish availability. Sources: SRC-CODE-EO, SRC-CODE-LOOKUP, SRC-CODE-CE-LOOKUP-SEEDS.
- BU resolution uses Name plus tenant EnterpriseId; the transaction-code alternate key contains TrxCode only. Legal-entity resolution uses its identifier. Selected-build helper inspection confirms null/no match or first-row behavior, with no duplicate rejection. The caller rewrites identifiers only for non-null results; no-match does not explicitly reject or clear an existing identifier. Known ambiguity stops the candidate, and fresh persisted-state evidence must verify the requested reference. This qualifies the source mechanism only. Source: SRC-CODE-MIGRATOR-BINARY. Sources: SRC-CODE-AMIMPL, SRC-CODE-BU-VO, SRC-CODE-BU-EO, SRC-CODE-TRANSACTION-CODE, SRC-CODE-TRXCODE-EO, SRC-CODE-LEGAL-ENTITY, SRC-CODE-LE-EO.
- Ledger import resolution uses exact Name and takes the first returned row to derive ledger/COA context. Account resolution consumes newline-separated segment positions and may create a missing GL combination; it is not a read-only preflight. Sources: SRC-CODE-AMIMPL, SRC-CODE-LEDGER-VO, SRC-CODE-GL-BULK, SRC-CODE-VO.
- Five audit fields are Oracle-managed. Oracle nonblank subtype behavior and physical FSM delete remain unqualified; this skill release excludes nonblank subtype requests by explicit developer scope and preserves unrequested blanks; ActiveFlag inactivation is update. Protect unrequested business values and unrelated rows. Sources: SRC-CODE-VO, SRC-CODE-EO, SRC-CODE-UIVO, SRC-CODE-AMIMPL.
- Import permits partial failure. Require fresh persisted-state reconciliation and a human completion/retry decision; process success alone is not completion and failure does not prove no change. Source: SRC-CODE-AMIMPL. Submission and approval remain governed by the active Run Book and Data Loader contracts.

## Subtype release scope

Nonblank TrxnSubtypeCode create/update/clearing is excluded from this skill release by explicit developer scope approval. Preserve unrequested blank values. This is not a claim that Oracle Fusion globally lacks subtype support; do not permit an application-validation override for this excluded field.
