---
skill_id: "erp.project-execution-management.project-execution.manage-releases"
name: "Manage Releases Setup Task Guidance"
description: "Creates Project Releases individually or in one FSM batch, updates Number or Description, and guides operator-performed renames with FSM export verification."
layer: "pillar"
pillar: "ERP"
offering: "Project Execution Management"
functional_area: "Project Execution"
functional_area_code: "ORA_PJT_PROJECT_EXECUTION_FA"
task_code: "PJT_MANAGE_RELEASES"
task_name: "Manage Releases"
parent_skill_id: "erp.project-execution-management.project-execution"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP project execution management pillar team"
version: "0.5.4"
inputs:
  - "project_id"
  - "fusion_environment_context"
  - "release_request"
  - "task_context"
outputs:
  - "fsm_export_zip"
  - "export_verification_result"
  - "fsm_import_candidate"
  - "release_change_result"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.setup-export.task-level-export"
  - "core.data-loader"
  - "core.runbook"
uses_core:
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
  - "exports"
  - "configuration_blueprints"
  - "validation_results"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "configuration_export"
    default_location: "project/{project_id}/exports/project-execution-management/project-execution/manage-releases/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-execution-management/project-execution/manage-releases/"
    versioning_policy: "append-only"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-execution-management/project-execution/manage-releases/"
    versioning_policy: "append-only"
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
    - "Oracle Fusion Cloud with the Manage Releases task-level FSM CSV contract"
side_effects:
  - "Delegates creation and monitoring of approved FSM export processes and retention of ZIP or process-log artifacts in the selected project."
  - "Delegates creation and updates of Project Releases to the approved FSM Data Loader workflow."
  - "Records verified task outcomes and diagnostics in the selected project."
required_privileges:
  - "Export Import Functional Setups User (ORA_ASM_FUNCTIONAL_SETUPS_USER_ABSTRACT) and task-specific Manage Releases access in the selected Fusion environment."
---

# Manage Releases Setup Task Guidance

## Purpose

Maintain enterprise-scoped Project Releases through `PJT_MANAGE_RELEASES` in Project Execution (`ORA_PJT_PROJECT_EXECUTION_FA`), Project Execution Management (`PJT_PROJECT_EXECUTION_MGMT`). Export the native template or current setup data, create releases individually or in one batch, or update a single release's Number or Description through FSM. For a Name change, guide the operator and verify the result from FSM exports. The business object is Project Release (`PJT_PROJECT_RELEASE`).

## Read order

1. [Scope and design rules](ora-resource/ora_design_enforcement.md)
2. [Export and field defaults](ora-resource/ora_defaulting_rules.md)
3. [Request and package validation](ora-resource/ora_input_validation.md)
4. [Dependency readiness](ora-resource/ora_dependency_readiness.md)
5. [Release identity and translation lookups](ora-resource/ora_reference_lookups.md)
6. [Error handling](ora-resource/ora_error_handling.md)
7. [Compiled task rules](ora-resource/ora_rule_registry.json)

## Resolve the request

Use the implementation router's selected project, target and `PJT_MANAGE_RELEASES` task. Use the selected Run Book task context and sequence for an FSM import. Use the project's [approved Fusion profile](ora-resource/ora_dependency_readiness.md#authorized-connection) and the owning workflows' managed authentication. Retain the target and profile reference with the run. Use the bound FSM export evidence for lookups and verification.

Accept ordinary prompts with these business inputs.

| Operation | Inputs |
|---|---|
| Create | Required Number and Name. Optional Description. |
| Create a batch | An ordered list of new releases with the same inputs as an individual create. |
| Update through FSM | Current saved Name or Number, plus the new Number, a Description replacement, or an explicit Description clear. |
| Assisted rename | Current saved Name or Number and the proposed new Name (50 characters). Keep the saved Number and Description. |

For an update or rename, identify the current release by its saved Name or Number. When the request gives an identifier without saying which field it is, ask “Is that the saved release Name or the saved release Number?” before selecting the field or requesting an export. Match the full saved Name with exact case and spacing. Trim outer whitespace and uppercase letters in Number inputs while preserving punctuation and leading zeros. When both selectors are supplied, require them to identify the same saved release. For an FSM update with a missing, conflicting, or ambiguous match, use [assisted release lookup](#assisted-release-lookup). For an assisted rename, ask for the exact saved values.

Use the batch workflow when the user requests multiple new releases. Apply the [Name and Number comparison rules](ora-resource/ora_reference_lookups.md#local-lookups) before requesting a baseline. Reject the entire batch on a collision and show the conflicting row positions. For a mixed request or multiple updates in one batch, tell the user “Manage Releases batches can only create new releases. Submit updates separately.” Stop before requesting the baseline. An explicit `create-batch` object with a `releases` list distinguishes a batch from a bare JSON array.

Preserve Name and Description as entered and ask for missing required business values. See the [business input and native column mapping](ora-resource/ora_input_validation.md#business-inputs-and-native-columns) for field handling and the saved Name used for FSM matching. Route a proposed Name change to assisted rename.

## Assisted rename workflow

1. Record the business request with `operation: "rename"`, the exact `new_name`, and `current_name`, `current_number`, or both. If the request also changes Number or Description, verify the rename first. Then route the other changes through the FSM update workflow using the newly saved Name.
2. Use the [export workflow](#export-workflow) in populated mode to obtain a fresh, unfiltered Manage Releases baseline for the selected project, target and approved profile. Bind its receipt, digest and native `ProcessEnv`. Run `plan-rename` against that baseline. It resolves one saved row, checks the proposed Name, and returns the saved and expected language rows. Stop on a rejected or ambiguous result. End the request if the result is `already_matches`.
3. Present the target, saved Number, current Name, and proposed Name from the `PENDING` plan. Ask the operator to apply the Name change outside FSCR and confirm when it is saved. Retain the request, plan and bound baseline. The local rename commands have no import archive output. The native CSV's single `ReleaseName` column is the FSM match field and carries no separate old Name or Release ID.
4. After operator confirmation, obtain a fresh populated export through the same workflow in the same project, target and approved profile. Run `verify-rename` with the original request, retained baseline and fresh readback. It requires one row with the original Number, exact new Name and original Description, and requires the old Name to be absent. It checks the parent links, translated Names, languages, source languages and Descriptions against the expected language rows.
5. Report `VERIFIED` only after the local readback checks pass. Retain the operator confirmation, both export receipts and digests, and the comparison. Report `BLOCKED` with the missing evidence or mismatch. Export evidence establishes the saved business values and language rows. Internal Release ID and downstream references are outside the export contract.

Use the task-local CLI with the bound exports and their digests.

```text
python3 scripts/release_package.py --project-root <project-root> plan-rename --environment <process-environment> --request <rename.json> --baseline <baseline.zip> --baseline-sha256 <baseline-digest>
python3 scripts/release_package.py --project-root <project-root> verify-rename --environment <process-environment> --request <rename.json> --baseline <baseline.zip> --baseline-sha256 <baseline-digest> --after <readback.zip> --after-sha256 <readback-digest>
```

## Export workflow

1. Follow [Task Level Export](../../../../../shared/setup-export/task-level-export/SKILL.md) (`shared.setup-export.task-level-export`) for `PJT_MANAGE_RELEASES` with the selected project ID and approved Fusion profile. For a standalone export, default to template. Use populated mode for explicitly requested current setup data. Describe the enterprise scope when the request names only a subset.
2. Retain the process receipt with `ProcessId`, task, target, mode, completion flag, reported status and file references. Bind it to the project's approved profile and record the downloaded ZIP's SHA-256. For a saved baseline, apply [verified baseline reuse](ora-resource/ora_dependency_readiness.md#verified-baseline-reuse) before starting a status check. Resume an unresolved export through the same workflow, using that receipt and mode. Reconcile uncertain submission before starting a replacement process.
3. Verify `FileContent` from cleanly completed exports using `release_package.py inspect`. Keep the ZIP in the selected project's exports directory. Return `VERIFIED` after native package and translation checks, including zero counts for valid empty exports.

## Create and update workflow

1. Record the intended change as JSON. For one new release, use `{"operation":"create","number":"1.0.16","name":"RELEASE 16","description":"RELEASE 16"}`. For multiple new releases, use `{"operation":"create-batch","releases":[{"number":"1.0.16","name":"RELEASE 16"},{"number":"1.0.17","name":"RELEASE 17","description":"July release"}]}`. Keep the list in the user's order. To replace text on a saved release, use `{"operation":"update","current_number":"1.0.16","description":"New description"}`. Use `current_name` for a saved Name selector, `number` for a replacement Number, and `"description":""` for an explicit clear. Run `validate-request` before requesting the baseline.
2. Resolve the [reserved write window and export authorization](ora-resource/ora_dependency_readiness.md#project-evidence-for-a-change) before starting the baseline. On continuation, [reuse an applicable recorded write window](ora-resource/ora_dependency_readiness.md#recorded-write-window) and resume at the first unresolved gate. Use the [export approval](#baseline-export-approval) wording when authorization is needed. Use Task Level Export to obtain a fresh, unfiltered populated export for `PJT_MANAGE_RELEASES` and [verify and bind the export](ora-resource/ora_dependency_readiness.md#change-export-scope) to the selected project, target, approved profile and request. Before preparing a create from an empty baseline, apply the [zero-row evidence checks](ora-resource/ora_dependency_readiness.md#zero-row-populated-exports).
3. For an update, resolve the saved release using [assisted release lookup](#assisted-release-lookup) before preparation. Run `prepare` against the verified baseline after the exact saved identity is established. Use the [create and update checks](ora-resource/ora_design_enforcement.md) to interpret rejected rows, conflicts, and `already_matches`. A batch with a rejected or already-saved row stops before packaging. Show the target and planned rows in request order, including before and after values and any expected Description propagation for an update. Report a no-match result within the verified export scope. Hold requests that require an atomic create-only or conditional-update guarantee. The candidate contains one complete base row per planned release, the native translation header, and unchanged FSM metadata.
4. Hand the candidate and baseline evidence to [Data Loader](../../../../../core/data-loader/SKILL.md) (`core.data-loader`) for the task-routed FSM workflow in the active [Run Book](../../../../../core/runbook/SKILL.md) context. Use its separate preflight and submission stages even for a same-prompt approval. During Task Hook rule evaluation, run `check-candidate` against the final immutable archive and its Loader-verified SHA-256 using the same request and baseline. Give the checked digest and ordered rule results to the owning Task Hook preview. Retain the original request, baseline receipt and digest, task context, target, approved profile and archive with the approval.
   - After import approval, confirm the approved profile and revalidate the [recorded write window](ora-resource/ora_dependency_readiness.md#recorded-write-window). Use the retained export authorization to request a fresh populated export via Task Level Export for the same unfiltered task, project, target and approved profile. Verify and bind the export as for the baseline, with its own ProcessId distinct from the baseline. Apply the [zero-row evidence checks](ora-resource/ora_dependency_readiness.md#zero-row-populated-exports) before upload if either export has zero rows. If the export is late, unavailable or incomplete, hold before upload. Resume a known export through its owner and revalidate the same write-window record.
   - Follow the registry's `submission_recheck` branch and run `recheck-submission` against the approved archive, original request and baseline, and the fresh export. For a create, the requested Number and Name, including matching translated Names, must still be absent within the verified export scope. For an update, the selected saved row and all of its exported language rows must still match the approved baseline. The check also revalidates the proposed Number and the exact archive. One failed row blocks a batch. If any check fails, invalidate the import approval, report the reason and restart preflight with fresh evidence and approval if the change is still needed.
   - Only after the recheck passes and the window still holds, submit through Data Loader with the same target and approved profile as the fresh export. Pass the retained preflight and approved Task Hook envelope unchanged. Data Loader verifies the approval and immutable archive before upload. If the recheck evidence or window ceases to apply while waiting for authorization, cancel the waiting process and resolve the affected gates before another attempt. An intervening external write can still race with Fusion's asynchronous import if the reserved window is breached.
5. Keep the Loader's accepted-initiation response and identifiers. On a results or verification continuation, follow the owning Data Loader status workflow for the retained identifier. Once the import stops writing, get a fresh populated export through Task Level Export and run `verify` with the original request, baseline and readback digests. For a batch, present each row's saved, missing or conflicting result in request order. Report `created` or `updated` only when processing succeeded and the fresh export confirms every requested row and any applicable update language rows. Keep incomplete, failed or uncertain jobs pending reconciliation. Review row results and request new approval for any subsequent submission of still-missing rows. Never automatically resubmit or roll back a batch.

### Assisted release lookup

1. For an FSM update, run `suggest-update` with the validated request and its bound populated export. An exact singleton continues through the existing update workflow. On `confirmation_required`, end preparation for this turn. Show the returned candidates with their exact saved Name and Number and ask the user to choose the release. Use AI to explain why the suggestions are relevant and order them for the request. Use only the returned saved identities. Mention when the list is limited and ask for the exact saved identifiers if the intended release is absent. On `no_suggestions`, ask for the exact saved Name or Number.
2. Retain the original request, export reference and digest, suggestions, and the user's explicit choice. Wait for confirmation even for a single suggestion. After confirmation, retain both exact saved selectors in the update request and preserve the original requested field changes. If the user provides a different release, resolve it through the exact lookup before proceeding. Reconfirm if the target, suggested identity, or applicable export scope changes. If both exact selectors still match several rows, stop and report the ambiguity.
3. Continue with exact `prepare` and the normal Data Loader preview and approval. Apply the final recheck to the confirmed request using the fresh export. The suggestion and choice authorize no upload.

### Baseline export approval

Request export approval after the skill [confirms the reserved write window](ora-resource/ora_dependency_readiness.md#project-evidence-for-a-change). Lead with the release operation, exact Fusion target and requested business values. Ask once for the baseline and final recheck exports together. When applicable authorization already covers either phase, ask only for the uncovered phase. Each export creates a task-level export process for Manage Releases (`PJT_MANAGE_RELEASES`) and reads current release data in the task's enterprise scope without filters. If Data Loader requests import approval after validation, return its report verbatim.

Review the exact REST endpoint and payload during Task Level Export preflight. Keep the HTTP method, API path, raw JSON and commands in technical details available on request, or include them when the owning approval workflow requires their literal form.

> Release **1.0.16** is pending in **[Fusion environment]**. Its Name and Description are both **RELEASE 16**.
>
> Approve two read-only exports of all Manage Releases setup data visible through the approved Fusion profile? The first checks the Name and Number now. The second rechecks them after import approval and before submission. Data Loader will ask for import approval after validation.

### Local package commands

Use [release_package.py](scripts/release_package.py) for local file validation and packaging. Run these commands from the task directory and supply the absolute, symlink-free root of the selected project. Preflight new request and candidate destinations through the [Artifact Registry workflow](../../../../../core/project-mgmt/artifact-registry-manager/SKILL.md#artifact-path-preflight). Keep requests and candidates in the project's `artifacts/` tree and snapshots in its `exports/` tree. The helper requires directory-relative, no-follow file access and regular single-link files. Candidate creation requires a new filename. Bind export files through the owning workflow's process receipts and SHA-256 values. Use `inspect` on the bound baseline and pass its `process_environment` to the change commands.

```text
python3 scripts/release_package.py --project-root <project-root> validate-request --request <request.json>
python3 scripts/release_package.py --project-root <project-root> inspect --mode <template|populated> --archive <export.zip> --sha256 <export-digest>
python3 scripts/release_package.py --project-root <project-root> suggest-update --environment <process-environment> --request <request.json> --baseline <baseline.zip> --baseline-sha256 <baseline-digest>
python3 scripts/release_package.py --project-root <project-root> prepare --environment <process-environment> --request <request.json> --baseline <baseline.zip> --baseline-sha256 <baseline-digest> --archive <candidate.zip>
python3 scripts/release_package.py --project-root <project-root> check-candidate --environment <process-environment> --request <request.json> --baseline <baseline.zip> --baseline-sha256 <baseline-digest> --archive <immutable-zip> --sha256 <loader-digest>
python3 scripts/release_package.py --project-root <project-root> recheck-submission --environment <process-environment> --request <request.json> --baseline <baseline.zip> --baseline-sha256 <baseline-digest> --fresh <fresh.zip> --fresh-sha256 <fresh-digest> --archive <immutable-zip> --sha256 <loader-digest>
python3 scripts/release_package.py --project-root <project-root> verify --environment <process-environment> --request <request.json> --baseline <baseline.zip> --baseline-sha256 <baseline-digest> --after <readback.zip> --after-sha256 <readback-digest>
```

## Results and evidence

Return `export_verification_result` with `status`, `task_code`, `mode`, `target`, `process_id`, `process_status`, `zip_ref`, `zip_sha256`, `process_log_ref`, `base_row_count`, `translation_row_count`, `issues` and `next_action`. Leave unavailable counts and identifiers unset. Use `VERIFIED`, `PENDING`, `BLOCKED` or `UNSUPPORTED` as appropriate.

For FSM imports, retain intent, the approved target and profile reference, write-window confirmation, the verified scope of both pre-submission exports with their receipts and digests, the local recheck result, Data Loader identifiers, native import status and readback reference. For an assisted rename, retain the handoff and export evidence described above. The CSV is evidence for saved business fields and exported language rows. Internal Release ID and downstream references are outside that readback contract.

Use `core.project-mgmt.artifact-registry-manager` for the task's artifacts and `core.project-mgmt.project-state-manager` for the run record and state. Track token usage under the manifest policy. Redact credentials, tokens and unrelated setup rows from user-facing results and diagnostics.
