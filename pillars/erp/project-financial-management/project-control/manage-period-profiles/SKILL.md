---
skill_id: "erp.project-financial-management.project-control.manage-period-profiles"
name: "Manage Period Profiles"
description: "Prepare and validate single or bulk new period profiles in one native FSM package against current schema and target state; submit only through the owning core Data Loader workflow."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Control"
functional_area_code: "PJF_PJO_DEPLOYED"
task_code: "PJO_MANAGE_PERIOD_PROFILES"
task_name: "Manage Period Profiles"
parent_skill_id: "erp.project-financial-management.project-control"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "hybrid"
owner_team: "ERP project financial management pillar team"
version: "0.4.13"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "create_request"
  - "fresh_target_calendar_lookup_evidence"
  - "target_language_catalog_when_resolving_a_label_or_default"
  - "complete_fresh_target_task_export"
  - "final_immutable_upload_archive_and_task_hook_plan"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
  - "native_fsm_package_and_preservation_preview"
  - "task_rule_readiness_and_diagnostics"
  - "independent_readback_comparison"
depends_on:
  - "core.fusion-api.apps-common.lookups"
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
  - "core.data-loader.task-hook"
uses_core:
  - "core.fusion-api.apps-common.lookups"
  - "core.fusion-api.rest-api-client"
  - "core.runbook"
  - "core.project-mgmt.artifact-version-manager"
  - "core.project-mgmt.artifact-registry-manager"
  - "core.project-mgmt.project-state-manager"
  - "core.data-loader"
  - "core.project-mgmt.project-workspace-initializer"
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
  -
    artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-control/manage-period-profiles/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  -
    artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-control/manage-period-profiles/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  -
    artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  -
    artifact_type: "token_usage_record"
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
  - "Reads calendar lookup codes/meanings and the language catalog through the declared core REST client; retains lookup evidence in project artifacts."
  - "Persists task plans, validation evidence, redacted diagnostics and token usage in the selected project workspace."
  - "Creates exact-task native export processes only through the approved shared export workflow."
  - "Submits configuration imports only through core.data-loader after its immutable preview and current approval; may produce partial persistence."
required_privileges:
  - "Fusion privileges to export and import setup task PJO_MANAGE_PERIOD_PROFILES."
  - "Access to the selected target and the Data Loader metadata, upload, initiation and status capabilities required by the owning workflow."
---

# Manage Period Profiles

For native FSM execution follow this task's [public Core import handoff](references/core-import-handoff.md), including retained preflight, final-archive rule evaluation, preview, approval and archive verification. This handoff uses the current installed public Core contracts; local validation does not authorize submission.

## Native package evidence boundary

Select an initialized `project/<id>` in this checkout explicitly with
`--project-root`. Template, baseline and independent after-export inputs belong
under that project's `exports/`; proposed archives, requests, reference/context
JSON and preparation reports belong under its `artifacts/`. All supplied roles
are checked before any domain evidence is read. Preparation, archive validation
and readback use held non-following project descriptors and bounded snapshots.
Outputs are new exclusive ZIPs under `artifacts/`, with mode 0600. An existing
file, traversal, foreign project, link, changed state or replaced selected
project blocks processing. Dry-run uses the same evidence boundary without writes.

The owning functional area's `scripts/planning_package_evidence.py` consolidates
native-producer evidence/persistence. It calls the unchanged public Core
`validate_artifact_path` preflight; Core's artifact-registry-manager contract
assigns persistence and write diagnostics to the producer. This helper does not
implement a registry, loader, Fusion transport or general artifact service.

## Purpose

Create user-defined period profiles with explicit Accounting Calendar G or Project Accounting Calendar P, a start date, positive whole-number groups and exactly one current group. Description and end date are optional on creation. Updates, replacement, deletion, rename, clearing existing values and arbitrary added-language operations are unsupported.

Execution requires a nonempty native ProcessRelease and matching release metadata across the current target template, baseline, proposal and readback; no fixed release allowlist is used. Task identity, supported schema and selected environment must still match. Calendar resolution supports enabled G/P rows effective on the current UTC day under an explicit FSCR validation policy: StartDateActive <= day <= EndDateActive, with null bounds open and both endpoints inclusive. Report eligibilityDate and dateBasis with the resolved choice. This policy does not claim to read Fusion application/session time; Fusion server validation remains authoritative. These guards constrain execution, not certify full source closure or production readiness.

The six [ora-resource](ora-resource/) files own the business rules and task graph. The task-owned preparation/validation scripts apply those rules deterministically without connecting to Fusion. The two declared lookup acquisition helpers use the public core REST CLI for read-only GETs; neither authorizes a load.

## Workflow phases

Follow these phases in order. The installed maintenance core uses retained preflight artifacts and separate Task Hook commands. It does not provide a persistent JSON-lines session.

| Phase | Action | If Not Yet Available |
|---|---|---|
| 1. Collect and select | Resolve project, target and task context. Collect Name, calendar G or P, StartDate, complete ordered groups and one current group | Ask for missing choices. One period per group does not specify how many groups; do not invent a count or use the UI entry-row count. Use the parent workflow for project/Run Book context |
| 2. Acquire evidence | Acquire fresh calendar evidence and the language catalog for labels/defaults. Obtain the current task template and complete populated baseline through shared.setup-export.task-level-export; qualify retained evidence through references/export-evidence.md | Obtain exact export approvals and acquire the exports through the owner; a file not yet created is a next action |
| 3. Prepare locally | Resolve explicit source language or the single target base language, validate the demonstrated pair, prepare the native package and run archive checks | Obtain missing business values or declared evidence; no Task Hook plan is needed yet |
| 4. Core preflight | Hand the package and selected context to core.data-loader for normal preflight, final immutable ZIP and persisted preflight; core verifies its digest, taskRouted true and mappingComplete true | Stop on an actual preflight/auth/privilege failure; never fabricate a core envelope or select a different route |
| 5. Task rules | The owner invokes core.data-loader.task-hook data-load and supplies its returned plan plus the exact final ZIP to scripts/evaluate_task_rules.py | Read the returned guide and resources. Evaluate all nodes and return ordered ruleResults; a ready registry alone is not completed validation |
| 6. Preview, approval and execution | Core Task Hook builds the preview from finalData and evaluated ruleResults. After the exact load's approval, core approves and verifies the same archive, then submits its retained preflight with the unchanged returned Task Hook envelope | Block failed rules before approval feedback; changed bytes/context require fresh validation and preview. Never construct approval/envelope outputs yourself |

Retain the user's selected calendar text as calendar_choice. Before preparation, acquire the target lookup through the read-only Apps Common Lookups route described in [calendar lookup](references/calendar-lookup.md). Match the supplied code or returned meaning exactly after case/outer-space normalization; retain the actual returned meaning and code. No fixed English aliases, initial-letter inference, fuzzy correction or default substitution. Missing, incomplete, unavailable or expired evidence blocks dependent work. A misspelling may be suggested conversationally, but requires a corrected business choice and fresh preparation before execution. Report independent blockers together; mark checks depending on a failed lookup Not assessed rather than invalid input.

## Prepare a native package

Acquire the current task template and a complete unfiltered populated export through shared.setup-export.task-level-export for PJO_MANAGE_PERIOD_PROFILES and the selected environment. Follow the owning export workflow and approvals. Store exports under the selected project's exports/ directory. A template is schema, not existing-state evidence. After acquisition use [export qualification](references/export-evidence.md) to bind the original export times, completed process IDs, ZIP/native hashes and unfiltered scope to this project and request. Supply its output with `--export-evidence`; preparation alone does not establish runtime reference authority.

Run before core Data Loader preflight:

```text
python3 scripts/prepare_import.py --project-root <selected-project-root> --template <template.zip> --baseline <data.zip> --request <request.json> --calendar-lookup <calendar-lookup.json> --environment <selected-https-origin> --output <new-package.zip> --dry-run
```

Repeat without --dry-run to write a new file; existing outputs are refused. Use the project's artifacts/ directory for the proposed package. The request is one create object or a nonempty profiles envelope containing complete create objects. See [bulk creation](references/bulk-create.md) for the exact shape, per-profile calendar evidence and batch failure behavior. Each create object has these fields:

| Field | Meaning |
|---|---|
| operation | create only |
| calendar_choice | Required original selected calendar text or explicit code from the user or their clarification; is resolved using the required calendar lookup evidence and must agree with header.TimePhaseCode when supplied. Retain outside the native CSV |
| header | Name and StartDate required; TimePhaseCode derived from the lookup when omitted, or checked against the lookup when supplied; Description and EndDate optional; dates use YYYY/MM/DD |
| groups | Ordered objects with positive integer NumOfPeriods and a Boolean current; exactly one current |
| source_language | Optional explicit Fusion code or exact returned language label. If omitted, resolve the target catalog's single base language under the FSCR policy below. Blank/null is invalid. Every resulting Language = SourceLang pair must still be demonstrated in the complete target export |

Source language uses exactly two paths: an explicit user choice wins; otherwise select the single languagesLOV row with InstalledFlag B. This is an approved FSCR defaulting policy, not a claim about Oracle FSM omission behavior or session language. No project-language fallback, text-language detection, export-frequency inference or hardcoded language is used. For labels/defaults, acquire the catalog using [language resolution](references/language-resolution.md), then pass --language-lookup <language-lookup.json> to preparation, task evaluation and readback. An existing explicit native-code request can retain the demonstrated-export-pair path without a catalog. A supplied catalog is always checked, never silently ignored. A missing/multiple base requires a business-language choice; failed lookup evidence is an implementation issue, not invalid customer data.

The preparer copies native metadata bytes and header order, derives PreDefinedFlag N and relative group positions, adds the two zero-count boundary rows, and creates one source-language translation from the header Name and Description. Omitted optional create values become empty cells; this is never an existing-row clearing instruction. It rejects schema/environment mismatch, unsafe ZIP members, incomplete relationships, parent or translated-name collisions and unsupported language pairs. It includes only requested new profiles, leaving every existing row out of the write package. It validates every profile and cross-profile identity before writing one package; an invalid later profile produces no partial output. Relative group positions and the single current group are scoped to each parent.

Run approved export commands with unbuffered output (`python3 -u`) and retain their process handles through completion. Missing terminal output is not proof of a failed export. Before reporting an indeterminate outcome, inspect the selected project's exports and exporter token-usage records; validate any matching ZIP's integrity, task, target, template/data mode and schema, and reconcile it with the approved request. Reuse the verified artifact, or use the owning status/result helper for a known process ID. Do not infer freshness from a filename or file modification time, treat an empty process listing as proof no POST occurred, create another export for a missing receipt, or retry an uncertain POST automatically. If evidence is still absent, retain the command, exit status, redacted stdout/stderr and known IDs before asking for an exact retry approval.

## Validate the package

For an offline package check before core preflight:

```text
python3 scripts/validate_import.py --project-root <selected-project-root> --archive <package.zip> --calendar-lookup <calendar-lookup.json> --environment <selected-https-origin> --calendar-choice "<retained-user-choice>" --template <template.zip> --baseline <data.zip>
```

Persist the original request and preparation report (including requestSha256 and sourceLanguages); supply --preparation-report with --language-lookup for later catalog-based readback. Persist the helper report, including calendarChoice.requestedChoice, label and code, as preparation evidence in the selected project's task artifacts. The ZIP retains only native members. Use that same retained selection for final-archive validation; the helper cannot authenticate conversation provenance, so the owning workflow must check it against the user's actual selection. For bulk packages pass --calendar-choices-json with an exact Name-to-retained-choice JSON object instead of --calendar-choice; no global calendar is accepted for multiple parents. Before requesting core preview, report each canonical label and code from the validated calendarChoices (calendarChoice remains available for one profile) (for example, Accounting Calendar (G)), never an unsupported user label paired with a valid code. Missing choice evidence or a mismatch blocks preview and requires clarification/correction and fresh preparation/validation.

LocalValidation reports package/task checks only. ReferenceValidation is deferred when no baseline was evaluated. Metadata cannot authenticate export acquisition mode, completeness, current-run freshness, privileges or deployed behavior; the owning workflow must qualify that evidence. A local result is not overall load readiness or Fusion acceptance.

## Execute and verify

Use the installed core.data-loader and core.data-loader.task-hook workflows described in [maintenance execution](references/maintenance-handoff.md). Core owns authentication, source/mapping checks, configured target, privileges, active Run Book, retained preflight, immutable upload bytes and approval. Local domain checks do not certify those core checks.

After core has produced and verified its persisted preflight and exact final ZIP, the owner invokes:

```text
python3 core/data-loader/task-hook/scripts/task_hook.py data-load --task-context <canonical-project-task-context.json> --task-name "Manage Period Profiles" --sequence <selected-positive-sequence>
```

Retain the returned JSON plan in this project's artifacts. Read its executionGuide and resources. Evaluate the exact final archive using the task helper below; --archive-sha256 is the digest established and verified by core, not a replacement for its preflight. The helper performs no network, preview, approval or submission operation. It checks the project/task/target, final ZIP digest, qualified independent request/exports, calendar/language evidence and complete compiled graph. Its output contains ordered ruleResults, taskRuleEvidence, archiveSha256 and sourceLanguages. It changes no native rows and creates no Task Hook approval/envelope.

```text
python3 pillars/erp/project-financial-management/project-control/manage-period-profiles/scripts/evaluate_task_rules.py --project-id PROJECT --archive project/PROJECT/artifacts/final.zip --archive-sha256 CORE_VERIFIED_FINAL_SHA256 --template project/PROJECT/exports/template.zip --baseline project/PROJECT/exports/baseline.zip --request project/PROJECT/artifacts/request.json --export-evidence project/PROJECT/artifacts/export-evidence.json --calendar-lookup project/PROJECT/artifacts/calendar-lookup.json --task-context project/PROJECT/artifacts/shared/runbook/current/task-context.json --route-plan project/PROJECT/artifacts/task-hook-plan.json --sequence SELECTED_SEQUENCE --environment https://selected-fusion-origin --output project/PROJECT/artifacts/task-rule-results.json --dry-run
```

For language labels/defaults also pass --language-lookup. Repeat without --dry-run to persist a new result. Return its evaluated ruleResults and exact archive digest to the owner. The owner uses Task Hook build-data-load-preview --input-stdin with taskContextPath, taskName, sequence, finalData including archiveSha256 and sourceLanguages, and ordered ruleResults. It obtains the preview from that command, preserves its Run Book binding, and checks qualified evidence/current use before approval. Show the resolved language label/code, explicit or target-base origin and FSCR policy alongside core's prescribed approval Markdown, unchanged. Do not add a duplicate approval prompt.

Only after the owning approval, use Task Hook approve-data-load-preview --input-stdin with the returned preview, then verify-approved-data-load-archive --input-stdin --archive <same-final.zip> with its returned preview/approval. Persist the returned taskValidationEnvelope object unchanged and pass it to the owner's retained-preflight submission through --task-validation-envelope. Core's approved invocation uses --approved-preflight-envelope and --approve-upload with the same explicit environment/Run Book configuration; it takes no original source, mapping or routing arguments. Do not manually create envelopes, invoke Task Validator directly, copy core Python code, or start another importer. After approval do not reopen original sources, regenerate data, rerun reference lookups or reevaluate rules. Core verifies the retained artifact, envelope and context; changes or uncertainty follow its recovery workflow.

Return accepted initiation immediately; do not automatically poll or acquire another export. A status-only request calls the owning status service and returns status without exporting setup data. On an explicit independent-verification request, require terminal import success and inspect row errors before acquiring a new approved exact-task populated export; compare every requested parent, all of its group positions/counts/anchor flags and translations, and every preexisting parent/child against the baseline. Use scripts/verify_readback.py for an offline comparison of independently acquired exports; a matching supplied file does not establish independent acquisition, terminal job status or freshness. Additional translation rows are accepted only for requested new profiles when every field except Language exactly matches the requested self-source translation and the profile/language key is unique. The report lists these copies explicitly; it does not validate installed-language membership or completeness. No language allowlist is embedded. Every baseline row, requested source row, parent and detail remains exact. FromAnchorStart and FromAnchorEnd are absent from native exports: calculated ranges are consistency checks, never observed stored offsets. A completed request alone is not business verification.

Stop on ambiguous identity, failed/incomplete evidence, wrong task/target, unsupported schema or unsafe paths. Never replay an uncertain import; retain its known identifiers and reconcile through the owning workflow. Error classifications, bounded polling, partial outcomes, project persistence and token usage follow the declared core/shared contracts and [error rules](ora-resource/ora_error_handling.md).

## Artifact path preflight

Pass the selected existing workspace as --project-root. The task-local preparation helper checks its state/project-state.json identity and confines each new ZIP to that workspace artifacts directory before input processing, including dry-run. Create the intended artifact directory first. Reusable skill folders, _template, other projects, existing outputs and symlink paths are refused.

Keep diagnostics redacted; never print secrets, tokens or sensitive payloads.

## Bulk readiness boundary

Local bulk preparation and task validation are implemented for create-only requests. Local tests exercise the installed Task Hook CLI with synthetic archives and the installed uploader help contract; they do not prove live Fusion acceptance. Production readiness requires source verification for the supported operations, or an explicit approved disposition naming the remaining source limitations, supported scope, retained evidence and re-review triggers, together with approved non-production multi-profile submission, terminal row-error inspection, independent full-state readback and applicable UI acceptance. A disposition accepts specified limitations; it never establishes source closure or waives runtime or merge approvals. Keep source/disposition decisions and acceptance evidence in the selected project workspace. Preserve an incomplete readiness result until those checks pass. One ZIP does not imply atomic Fusion persistence; never replay a partial or uncertain batch automatically.
