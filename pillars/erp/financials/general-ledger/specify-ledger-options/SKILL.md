---
skill_id: "erp.financials.general-ledger.specify-ledger-options"
name: "Specify Ledger Options Setup Task Guidance"
description: "Configures primary or secondary ledger options through native FSM export/import, passing the supplied retained-earnings account without account lookup or creation."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "General Ledger"
functional_area_code: "ORA_FIN_GENERAL_LEDGER"
task_code: "GL_SPECIFY_LEDGER_OPTIONS"
task_name: "Specify Ledger Options"
parent_skill_id: "erp.financials.general-ledger"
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
  - "core.runbook"
uses_core:
  - "core.fusion-api.rest-api-client"
  - "core.data-loader.task-hook"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/general-ledger/specify-ledger-options/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/general-ledger/specify-ledger-options/current/"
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
  - "Delegates scoped setup export jobs to shared.setup-export.task-level-export."
  - "Delegates approved native FSM ledger-option updates to core.data-loader."
  - "Writes project plans, validation, diagnostics and run records."
required_privileges:
  - "Fusion privileges to read the declared ledger, chart, period and language LOV resources."
  - "Fusion setup privileges to specify ledger options and export/import GL_SPECIFY_LEDGER_OPTIONS."
oracle_supplied_guidance_files:
  - purpose: "Role-specific inputs and supported intent"
    location: "ora-resource/ora_input_validation.md"
  - purpose: "Ledger, scope and package prerequisites"
    location: "ora-resource/ora_dependency_readiness.md"
  - purpose: "Exact reference lookups and export authority"
    location: "ora-resource/ora_reference_lookups.md"
  - purpose: "User-value serialization, defaults and preservation"
    location: "ora-resource/ora_defaulting_rules.md"
  - purpose: "Package and change boundaries"
    location: "ora-resource/ora_design_enforcement.md"
  - purpose: "Validation return and failure handling"
    location: "ora-resource/ora_error_handling.md"
---

# Specify Ledger Options

## Purpose and support boundary

Use this single task for an existing **primary or secondary ledger**. Resolve the exact target and its category; the category selects the role-specific rules below, not a different skill. Both roles use `GL_SPECIFY_LEDGER_OPTIONS`, a populated native FSM export, and `core.data-loader` in FSM mode.

**Pass the user's retained-earnings account through without validating account existence or business eligibility.** Do not query `accountCombinationsLOV`, segment values, UI or DB for that account; do not require a CCID, check account type/enablement/effectivity/posting/summary flags, or route account-combination creation. This also applies when invoking shared reference validation. Translate the supplied value into the CSV's `RetEarnCcidSegments` representation without changing its segment text. Input presence, unambiguous serialization and package checks remain required. Fusion evaluates the account during import; report its actual result.

This task updates ledger options after ledger creation. It does not create ledgers or implicit DAS, change ledger relationships, submit accounting configuration, activate ledgers or open periods. Review and Submit Accounting Configuration remains a separate owning skill. Unsupported optional customizations retain their named manual handoff; do not silently use UI, DB or direct REST mutation as an execution fallback.

## Read order

1. Read this manifest and the six declared ORA guidance files.
2. Resolve `GL_SPECIFY_LEDGER_OPTIONS` in [ora_rule_registry.json](ora-resource/ora_rule_registry.json) through Task Hook. Follow its source-linked graph; successful task rules return to the caller's preview and are not import approval or completion.
3. Apply the same rules during source capture, package preparation and verification. Do not reuse cached routing to either retired role-specific skill; refresh the active Run Book through its owning service.
4. Use [qualification and scenarios](references/qualification-and-scenarios.md) for regression expectations and the distinction between local checks and live qualification.

## Inputs

Use the generated implementation objective, project context, task scope and setup artifacts to capture:

- Exact target ledger name or ID. Accept existing `PrimaryLedgerName` and `SecondaryLedgerName` inputs as role-specific aliases; when both occur, the secondary is the target and the primary is its parent. An explicit role must agree with Fusion's category.
- For a secondary, its authoritative owning-primary relationship receipt/export. Reconcile any supplied source-primary name or ID against it; never infer the parent from a shared chart, calendar or currency.
- Retained-earnings account as the business combination the user supplied. Reuse an explicitly supplied value from the ledger-creation receipt without asking again. Preserve its exact segments, including leading zeros.
- First period and future-enterable-period count when required by the role/outcome or explicitly requested; supported optional changes only on explicit intent.
- Current environment, release, ledger-creation/COA-format evidence, and the populated options export. COA format evidence supplies delimiter, segment order and physical mapping only, not account eligibility.

For initial PL options completion, retained earnings is required; first period is required for operational/open readiness and future periods remain optional. Initial SL options completion requires retained earnings, first period and future periods. For edits to completed options, preserve omitted fields. An explicit clear of retained earnings is unsupported. Never treat a proposed export value as user confirmation of a required new-ledger decision.

## Routed setup workflow

1. Enter through the implementation router and active Run Book. Verify environment, principal/setup privileges, exact task/catalog flags and supported operation. Delegate authentication to the selected core service; the user performs login.
2. Resolve the target ledger and, for an SL, its owning PL using the declared reference contracts. Request **one populated** task-level export using `GL_PRIMARY_LEDGER` / `PRIMARY_LEDGER_ID` and that primary ID. For a PL target this is its own ID. Never use the secondary ID as primary scope. Preserve the request property order specified in the dependency resource. A second template-only export is unnecessary.
3. Store the completed baseline under `project/{project_id}/exports/financials/general-ledger/specify-ledger-options/`. Validate its task, scope, metadata, members and target row in both aliases. Keep the dependency closure; do not turn this update package into a new-row-only file. Reuse current authoritative COA-format evidence; if the user's account cannot be serialized unambiguously, request only the missing format/segment mapping, not account eligibility evidence or account creation.
4. Prepare a minimal candidate from that baseline. Change only the exact target logical row in both `GL_PRIMARY_LEDGER.csv` and `GL_SECONDARY_LEDGER.csv`. Use the supplied retained-earnings segments directly in the quoted, 30-slot LF-delimited and LF-terminated field. Apply triggered period/language rules and supported defaults. Preserve parent/sibling rows, relationship state, implicit-DAS references and all unrequested values.
5. Delegate generic artifact/context checks to the declared shared validators; do not execute task-specific ORA rules inside the shared setup-data validator. Task Hook owns the rules below. Exclude retained earnings from shared account/reference validation for both roles; explicitly requested optional account-backed features keep their separate Task Hook checks. If all requested values already match, return verified no-op evidence without an import.
6. Hand the native ZIP to `core.data-loader` using Specify Ledger Options and the real task-context sequence. At `awaiting_task_rules`, evaluate its captured `nativeSources` through `core.data-loader.task-hook`. Bind baseline provenance, exact ledger role/scope, proposed delta and format evidence to the current session. Never validate a different mutable copy or alter an approved ZIP.
7. Follow Data Loader's current preview, approval and one-attempt upload/initiation contract. Display its prescribed preview; do not add a second approval or a pillar-owned upload. Return accepted initiation distinctly from verified setup. A changed candidate requires recapture, revalidation and that workflow's new approval.
8. Follow the core status policy; do not start unsolicited polling. When completion/status verification is requested, use bounded core status checks, retrieve available logs, and re-export the same primary scope through the shared exporter. Verify the requested target in both aliases, exact retained-earnings segment round-trip, preserved fields and dependency closure. This readback is verification, not a second template or a carrier change. Report failure, warnings or partial results without inferring that the supplied account was prevalidated.

## Outputs and project persistence

Retain setup plan/routing, role and parent resolution, proposed field diff with population sources, serialized account round-trip, source fingerprints, ordered rule results, no-op or initiation/status evidence, and requested verification result. Register task artifacts under `project/{project_id}/artifacts/pillars/erp/financials/general-ledger/specify-ledger-options/current/`; keep all exports in the project's exports directory. Use the declared artifact, state and token-usage services. Never put tenant data, credentials or tokens in this reusable skill.

## Error handling and ownership

Follow the ORA error resource and selected core services' diagnostic/retry policy. Preserve sanitized failures and partial success; never blindly resubmit an uncertain or failed import. An FSM rejection, including a secondary-options rejection, is not resolved by skipping client-side account checks; preserve the actual process evidence and diagnose the underlying task separately.

Owner: ERP financials pillar team. Required reviewers: General Ledger SME and FSCR A-Team/core reviewer. Both legacy role contracts are consolidated here; a live PL/SL import is a separate qualification activity and must not be inferred from local rule/manifest validation.
