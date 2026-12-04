---
skill_id: "erp.financials.expenses.manage-corporate-card-programs"
name: "Manage Corporate Card Programs Setup Task Guidance"
description: "Prepares an offline CREATE FSM package for Corporate Card Programs from supplied template, baseline and normalized input files; does not execute Fusion operations."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Expenses"
functional_area_code: "FIN_EXPENSES_DEPLOYED"
task_code: "EXM_MANAGE_CORPORATE_CARD_PROGRAMS"
task_name: "Manage Corporate Card Programs"
parent_skill_id: "erp.financials.expenses"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "0.1.13"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "externally_supplied_blank_template_and_completed_baseline"
  - "normalized_create_design_json"
  - "expected_process_environment"
outputs:
  - "setup_task_plan"
  - "offline_fsm_package"
  - "offline_preparation_report"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on: []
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/expenses/manage-corporate-card-programs/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/expenses/manage-corporate-card-programs/current/"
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
  - "Writes a new local FSM ZIP only when --output is supplied without --dry-run; refuses overwrite."
required_privileges: []
---

# Manage Corporate Card Programs — Offline Preparation

## Purpose

This version prepares an offline CREATE package for one Travel program with an
optional company-account row and optional upload-rule row. Company payments are
COMPANY or BOTH; issuer/site references must already exist. See the
[CREATE contract](references/create-contract.md) for supported fields.

The output is always `prepared_offline`, `importReady=false` and
`importAuthorized=false`. It is not a live setup workflow or a certification for
any environment or release. This skill performs no login, reference GET, export,
import, polling or Data Loader submission. Shared export-client repairs are not
runtime prerequisites for this offline capability.

## Required inputs

Supply a blank task template ZIP, a completed unfiltered baseline ZIP, normalized
CREATE design JSON and the expected `ProcessEnv`. Acquire and sanitize the ZIPs
outside this skill through an independently supported process. Do not invoke an
export or repair a shared client to satisfy missing input here. Return the full
list of missing inputs and stop. See [external input boundary](references/export-response-recovery.md).

The ZIPs must identify this task, the same caller-supplied environment and the
same release, and match [the supported headers](references/package-headers.json).
No environment name or release number is hard-coded as an execution target.
Header differences fail closed; compatibility with arbitrary releases is not
implied. The helper checks embedded metadata, not the trustworthiness or freshness
of the supplied files. Preserve acquisition provenance in the project workspace.

## Offline workflow

1. Read [input validation](ora-resource/ora_input_validation.md) and the CREATE
   contract. Normalize business choices to the documented JSON `operation` and
   `rows` structure. Workbook parsing is not implemented by this helper.
2. Read [defaulting rules](ora-resource/ora_defaulting_rules.md). Derive file
   format only for a supported exact brand when an upload row is requested and
   format is blank; preserve explicit input. Skip blank optional values while
   retaining physical CSV columns. Required and conditional values still block.
3. Run `scripts/prepare_fsm_package.py --template <template.zip> --baseline
   <baseline.zip> --input <design.json> --environment <expected-ProcessEnv>
   --dry-run`. This checks exact members/headers, task identity, metadata,
   supported fields, parent links and duplicate names in the supplied baseline.
4. After a successful dry-run, use the same arguments with `--output <new.zip>`
   in the active project's artifacts folder. Existing output files are refused.
5. Preserve the preparation report and provenance. Report the package as offline
   only; baseline duplicate checking does not establish current target state.

## Reference material and execution boundary

The remaining ora-resource files document domain constraints and downstream
requirements: [references](ora-resource/ora_reference_lookups.md),
[dependencies](ora-resource/ora_dependency_readiness.md),
[design](ora-resource/ora_design_enforcement.md), and
[errors](ora-resource/ora_error_handling.md). Their API descriptions and compiled
registry are design/reference material, not an external execution route selected
by this offline skill. Do not execute their live lookup nodes here or mark their
requirements satisfied from offline validation alone.

A later, separate implementation workflow must independently select supported
core/shared services, check current identities, privileges, references and
baseline freshness, and complete Data Loader/Task Hook validation and approval.
This contribution does not supply or certify that workflow. Never substitute a
browser, SQL, direct REST call or local helper to complete it.

## Errors and persistence

Local validation failures stop preparation without a package. An output conflict
must not overwrite the existing file. Report the stage and actionable diagnostic;
no automatic network retries or external job recovery apply. See
[blocker handling](references/blocker-resolution.md).

Keep supplied exports in the active project's untracked exports directory and
outputs in its artifacts directory. Do not store tokens, credentials, encrypted
passwords or customer rows in reusable skill files. Supplied exports must already
be sanitized; this helper is not a credential-sanitization service. Record the
skill run and token-usage estimate through the declared project services.

Owner: ERP financials pillar team. Reviewers: Expenses SME/Pillar Development
Lead and FSCR A-Team/core reviewer. Offline tests and package ownership checks
are required; live qualification is outside this version's supported scope.
