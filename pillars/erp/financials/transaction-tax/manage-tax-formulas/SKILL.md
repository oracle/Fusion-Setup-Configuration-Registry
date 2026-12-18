---
skill_id: "erp.financials.transaction-tax.manage-tax-formulas"
name: "Manage Tax Formulas Setup Task Guidance"
description: "Plans and routes Manage Tax Formulas setup through FSM using verified formula, compounding, and translation template contracts; applies verified UI requirements, live lookup codes, explicit create defaults, and conservative update safeguards before governed preview."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Transaction Tax"
functional_area_code: "FIN_APPLICABILITY_ZX"
task_code: "ORA_ZX_MANAGE_TAX_FORMULAS"
task_name: "Manage Tax Formulas"
parent_skill_id: "erp.financials.transaction-tax"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "0.3.24"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "current_target_template_package"
  - "formula_business_requirements"
  - "complete_current_formula_baseline"
  - "same_target_dependency_receipts"
  - "attributed_direct_record_observations"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "template_contract_comparison"
  - "authoring_gap_report"
  - "offline_formula_source_review"
  - "direct_formula_verification_result"
  - "approved_local_correction_candidate"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
  - "core.fusion-api.apps-common.lookups"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/transaction-tax/manage-tax-formulas/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/transaction-tax/manage-tax-formulas/current/"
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
  - "Writes local source-review, candidate and direct-verification reports; delegates declared read-only API or assisted UI inspection, with no direct Fusion writes."
required_privileges:
  - "Delegated export or import requires privileges for the selected Fusion task and core execution service; verify exact privilege codes for the target."
---

# Manage Tax Formulas

## Purpose and usage

Use this skill when planning, sequencing, exporting, importing, or validating
setup data for `Manage Tax Formulas` under `Transaction Tax` in Financials.
Its verified preparation scope is ordinary transaction tax (RegimeTypeFlag=I):
taxable basis and tax calculation formulas, their compounding details, and
translations. Withholding records (RegimeTypeFlag=W) require their own confirmed
contract and are classified separately; they are not corrupt merely because an
ordinary lookup omits their codes. The catalog task code is
`ORA_ZX_MANAGE_TAX_FORMULAS`; use `FSM` import routing, with no REST business
object configured. Do not substitute a guessed tax-formula REST endpoint.

Owner: ERP financials pillar team. Reviewers: ERP Financials Tax pillar lead and
FSCR QA. This assisted skill produces a plan and validation/gap evidence; core
services own authentication, export, package submission, polling, and writes.

## Read order and evidence

1. Apply the parent [security and execution boundary](../SKILL.md#security-and-execution-boundary).
2. Read [template evidence and readiness gaps](references/template-evidence.md).
3. Use [template-contract.json](references/template-contract.json) for exact
   CSV headers, XML types, and parent relationships, not as a payload schema.
4. Read [verified code meanings](references/lookup-codes.json), then the task's
   [compiled rule registry](ora-resource/ora_rule_registry.json) and its source
   resources for input validation, dependency readiness, reference lookups,
   defaulting, design enforcement, and error handling.
5. Execute nodes in the compiled order, retain outcomes and source receipts,
   and stop on unresolved inputs or a blocking transition.
6. Read the [operation and legacy handling contract](references/import-contract.md)
   before preparing a candidate or classifying exported legacy values.
7. Read the selected export, validation, or Data Loader skill before dispatch.
8. For saved-record verification, use [direct verification](references/direct-verification.md); do not start a setup-data export by default.
   For a calculation test, read the [transaction route findings](references/transaction-test-route.md) before selecting the coordinator; diagnostic SOAP samples do not establish an executable request or formula-invocation evidence.
9. Before a regime-scoped create, use [API duplicate checks](references/api-duplicate-check.md). Do not use browser sign-in/UI searches or a populated export for this check.

The structural contract derives from a completed template export. Separate
observations record current create-form requirements and defaults, live lookup
codes, and Oracle's generic FSM merge behavior. Compiled rules establish a
complete preparation path; they do not establish a successful formula import.
A candidate reaches governed preview only after the applicable API create-absence receipt or complete update baseline,
verified dependencies, serialization, and native-package checks pass. Record
missing evidence in `authoring_gap_report` and stop the affected candidate.

## Intake

Seeded-formula scope: `STANDARD_TC` and `PRORATED_TC` are existing seeded
records. Leave them unchanged: do not recreate, update or end-date them in this
creation workflow. Their owner verification is excluded from creation-skill
readiness and must not hold up a custom formula candidate. Retain any observed
identity evidence and label an unread owner as excluded/unverified, never as a
verified owner. This exclusion does not relax owner/dependency checks for the
custom formula being created or allow an existing-code collision to pass the
create duplicate gate. An explicitly requested seeded-owner investigation is
separate read-only work, not an automatic creation prerequisite.

Lifecycle policy: retire tax formula setup by end-dating the existing record.
Do not delete formulas or their saved compounding setup. Clear/delete contracts
are excluded from the required acceptance scope and are not readiness blockers.
An end-date change is an update of `EffectiveTo`, with identity, other settings
and linked children preserved; validate its supported mapping and dates and
obtain the core Data Loader preview approval before loading. This policy does
not make the modifier-only builder support dates or certify an unexecuted test.
For the controlled custom GCO Line Amount end-date test, use the separate
[end-date mapping and checks](references/end-date-update.md) and
`scripts/build_end_date_update.py`; native acceptance remains unverified until
the approved load and saved-date check complete.
The controlled ordinary GCO generic Line Amount end-date test completed on
27 November 2026: native update succeeded and the same-record API check verified
the end date and exposed preserved settings. See the current `noship/tests`
case index for its exact scope and readback limitations; this does not extend
date-update support to other owners, categories or existing end dates.

Calculation coverage policy: this task verifies formula setup creation/update
and saved settings. Standalone transaction calculation is not a readiness gate
for this skill. Verify applicable formula use with the other tax setup during
integrated transaction validation. Record that execution as deferred to the
integrated workflow, without treating successful setup creation as a calculation
PASS. An explicit future calculation-test request still needs its supported
transaction route and evidence; its absence does not block this setup skill.

Reuse the routed project's existing requirements, environment, artifacts, and
decisions. Collect only missing information:

| Information | Expected detail |
|---|---|
| Requested operation | Plan, export template, export data, validate, create, or update |
| Formula identity and ownership | Formula code/name, configuration owner, tax regime, and tax when applicable |
| Formula category | Taxable basis or tax calculation; use the target-verified category lookup |
| Basis and adjustments | Intended basis, modifier, discounts, and other supplied business values |
| Compounding | Referenced regime/tax, intended operation, precedence, and enforcement behavior |
| Lifecycle | Effective dates and enabled status; preserve explicit supplied values |
| Translations | Language, source language, name, and description when requested |
| Verification example | Synthetic transaction inputs and expected taxable basis/tax amount |

These are intake questions, not a declaration that every corresponding CSV
column is mandatory. Conditional applicability still requires target evidence. The task resources
separate observed UI requirements from FSCR preparation requirements.

## Template contract

| CSV member | Columns | Role |
|---|---|---|
| ZX_TAX_FORMULA.csv | 59 | Formula header |
| ORA_ZX_TAX_FORMULA_DET.csv | 40 | Compounding children |
| ZX_TAX_FORMULA_TRANSLATION.csv | 15 | Translation children |
| ORA_ZX_TAX_FORMULA_QUICK_RULE.csv | 169 | Related quick rules; requires separately mapped rule guidance |

The package also contains 14 other related rule/default/result CSV members.
Their presence does not request those objects or enable manual Tax Rules or
Condition Sets tasks. Inventory them and keep the original package intact.
Do not silently discard populated related rows or construct them without an
explicitly selected owning workflow.

Each formula child repeats these six dotted header keys:
`EffectiveFrom`, `FormulaCode`, `TaxRegimeCode`, `EnabledFlag`,
`ContentOwnerPartyTypeCode`, and `ContentOwnerPartyNumber`, prefixed with
`ZX_TAX_FORMULA.`. Compare each complete tuple with its intended header row.
Report orphan or ambiguous children before preview. These exported linkage keys
do not prove immutability or create/update uniqueness rules.

## Workflow

1. Resolve project, task scope, target environment, requested operation, and
   approval state through `router.implementation-router`. Creating this skill
   or having an old template grants no external-operation authorization.
2. For a template request, route to `shared.setup-export.task-level-export`
   in its default template-only mode. Export populated setup data only when
   explicitly requested. Supply Financials, Transaction Tax, and the exact task
   code above. Keep exports under the selected project's `exports/` directory.
3. Compare the selected target's template with the reference contract. Report
   missing/extra/reordered headers and changed XML types; retain the current
   target template as authoritative. Resolve schema drift before preparing a
   candidate. Match XML types by attribute name, never by CSV position.
4. Execute the task-node graph and retain each outcome. Build a field mapping and dependency/gap report. Resolve owner, regime, tax,
   and compounded-tax identities through the active workflow's declared
   lookups. Missing lookup contracts are blockers; neither a supplied name nor
   this reference establishes target authority. Resolve applicable precedence
   and cross-regime prerequisites before compounding can be certified.
5. Route candidate checks to `shared.validation.setup-data-validator` and
   `shared.validation.reference-data-validator`. Verify safe source/destination
   paths, bounded ZIP members, UTF-8 CSV shape, exact mapped columns, complete
   child linkage, and scope. Reject XML entity declarations and unsafe archive
   paths. Preserve supported populated source values and audit any approved
   changes; apply the parent's explicit-value and owner-encoding rules only
   where their applicability is established. Do not invent RecordTypeCode or
   other defaults from header presence.
6. Before any import, require evidence for applicable required fields, code
   mappings, dependency lookups, create/update semantics, and package assembly.
   If unavailable, persist a blocking gap and stop before submission. Preserve native metadata and the selected current template shape; this skill
   provides an offline source reviewer and narrowly scoped approved provenance
   correction builder. Other package changes require their own supported mapping;
   all native candidates still pass the core FSM preview.
7. Once those gates pass, hand the immutable candidate and selected Run Book
   binding to `core.data-loader` in FSM mode. Its sample/preview, approval,
   execution, and retry contracts are authoritative. Do not add a second
   approval after Data Loader approval, or call FSM import APIs directly.
8. On a requested post-load check, follow [direct verification](references/direct-verification.md). When that check confirms terminal import success, continue immediately to saved-record verification in the same turn before reporting the case result or updating `noship/tests`. Do not mark a case PARTIAL merely because readback has not started. Preserve the core Data Loader initiation-response boundary: this does not authorize automatic status polling after submission. Use the shared live-metadata-confirmed API route, as other Transaction Tax skills do. If a required projection or identity filter is unavailable, report the API capability gap and stop that assertion; do not automatically switch to browser sign-in or UI inspection. The assisted read-only UI procedure is available only when the user explicitly selects it. Compare exact identity, ownership, basis, applicable compounding controls and dates against the immutable candidate. Determine field applicability before requiredness: an ordinary Prior Tax basis does not expose an independent Add rule control. Keep raw stored-code readback separate from business-setting verification. For requested modifier/option assertions, use the comparator’s `--include-options` contract and the declared exact-regime API option enrichment when needed; populated native flags without observed values remain unverified. Report import status and verification status separately: verification is PASS only when all applicable requested assertions match, FAIL for a confirmed mismatch, or BLOCKED with specific unreadable fields. Never start another export merely to check a record. Route an explicitly requested calculation test through the validation coordinator; a saved-record check is not a calculation test.

## Preflight checks and approval gates

Before external calls, verify environment/identity, privileges, catalog flags,
active project workflow, source/template identity, candidate shape, contained
artifact paths, and operation-specific approvals. An old export approval does
not approve an import or a new export. Missing or ambiguous source guidance
blocks the affected operation; do not bypass it with a browser or raw API.

## Failure modes, retry policy, and timeout policy

Use the [repository failure classes](../../../../../governance/error-handling-guidelines.md).
Input or catalog mismatches, unknown field semantics, and approval blockers
stop before dispatch. Auth/authz, transport/environment, Fusion API errors,
process failure/timeout, and artifact persistence failures retain their stage
and sanitized evidence. The selected core service owns retry behavior: a
cache-managed rejected token may be refreshed once; no automatic repeat of an
import, loader submission, or other live write without idempotency or approval.

For exports, use a 300-second wait and 15-second interval unless the selected
workflow provides another bound. At timeout stop and report the environment,
operation, TaskCode, ProcessId, last status, elapsed wait, and approved next-check
path. Do not restart the export merely because polling timed out or returned no
status. On process failure retrieve ProcessLog where available.

## Diagnostics, recovery, and redaction

Persist setup plans, field mappings, structural comparisons, validation results,
and readiness gaps under the manifest's project artifact path. Register outputs
and write an append-only run with status, stage, failure class, message,
recommended action, environment, artifact references, external IDs, and token
estimate. Update project state through its services and log token usage.

Preserve partial successes and an errors array; incomplete verification cannot
be reported as full success. There is no automatic rollback/delete: use the
selected core service's supported recovery and reconcile existing records
before any approved retry. Never persist credentials, token/cache contents,
private keys, or sensitive raw service payloads in repository or project files.

## Acceptance scenarios

Reusable test cases and the offline runner are maintained under
[noship/tests/manage-tax-formulas](../noship/tests/manage-tax-formulas/README.md).

- Compare all three formula-object headers/types against a fresh target export.
- Resolve one header with multiple compounding children and a translation;
  detect an orphan child and an ambiguous parent tuple.
- Identify unknown code mappings, schema drift, and populated related rule rows
  as gaps requiring evidence or an owning workflow before preview.
- Preserve an explicit supported field value and report a proposed override
  with its task, row, field, evidence, and approval requirement.
- Check the synthetic expected results in the evidence reference once a routed
  calculation test is explicitly requested; do not claim these were live-tested.

## Offline preparation tools

Run scripts/review_formula_export.py with --template and --data for an existing
same-task export review. --dry-run keeps the report in memory; --output-report
publishes a new report under the selected project without replacing files.
This tool separates withholding scope from ordinary code findings and checks
native headers, XML types, row widths and parent linkage. A clean code review
is not live import certification and is never a duplicate/readback service.

For ordinary special-adjustment taxable-basis imports, also execute
`invalid_special_adjustment_flags` on each captured header before preview.
It rejects blank/non-Y/N values in the seven native flags required by the
observed importer, without defaulting or rewriting them. See the input rules
and [native import evidence](references/import-contract.md#special-adjustment-native-flag-requiredness).

For an explicitly approved USER_DEFIEND to USER_DEFINED header correction only,
use scripts/build_provenance_correction.py with the same template/data ZIPs,
a source-hash-bound --approval-receipt, --output, optional --output-report, and
--dry-run first. The receipt selects exact source CSV record numbers and has
scope=local_candidate_only. The builder keeps selected headers and their exact
linked details/translations, retains native metadata and headers, and leaves
unrequested related members empty. It proves only the named provenance cells
changed. Every imported calculation header must carry at least one linked
compounding detail, including provenance-only updates of legacy rows. The
live importer enforces this requirement; source-export presence is no exemption. Never treat the local receipt as Data Loader approval. Both scripts
use the shared Transaction Tax workspace and bounded-archive guard.

A candidate carrying compounding details also requires header TaxRegimeCode;
child CompoundingTaxRegimeCode is a different field. A blank existing header
regime is a scope-change blocker, not permission to fill a protected key or
retry automatically. See the operation contract's native validation evidence.

For a scoped ordinary GCO Line Amount `BaseRateModifier` update test, use
`scripts/build_modifier_update.py` under the
[modifier-update contract](references/import-contract.md#narrow-modifier-update-acceptance-test).
It prepares one preserved-row candidate from a complete current baseline and
explicit change intent. It does not load data or certify untested updates.

For an explicitly requested source-backed withholding GCO Line Amount create
with no compounding, use the separate
[withholding create acceptance contract](references/withholding-line-amount-create.md)
and `scripts/review_withholding_candidate.py`. This bounded branch uses W
source evidence and current W parent/duplicate reads; it does not certify
withholding groups, compounding or updates. The controlled source-backed
Line Amount create and saved-setting verification completed successfully;
see the scoped acceptance result in `noship/tests`. Each new candidate still
requires current dependency, code, duplicate and access checks and load approval.

For the saved-option readback of a blank-regime GCO update, the direct-verification
reference also defines a baseline-bound exact-creation-time locator followed by
an exact-ID read. This does not expand the create duplicate-check route or
certify other update fields.
