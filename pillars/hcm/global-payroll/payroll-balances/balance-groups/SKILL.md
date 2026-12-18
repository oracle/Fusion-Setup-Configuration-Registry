---
skill_id: "hcm.global-payroll.payroll-balances.balance-groups"
name: "Balance Groups Setup Task Guidance"
description: "Creates Balance Groups through FSM and edits existing groups through approved HAR-backed shared REST client workflows."
layer: "pillar"
pillar: "HCM"
offering: "Global Payroll"
functional_area: "Payroll Balances"
functional_area_code: "ORA_PAYROLL_BALANCES"
task_code: "ORA_PAY_MANAGE_BALANCE_GROUPS"
task_name: "Balance Groups"
parent_skill_id: "hcm.global-payroll.payroll-balances"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "hybrid"
owner_team: "HCM global payroll pillar team"
version: "0.5.2"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "requested_operation"
  - "balance_group_name"
  - "legislative_data_group_name"
  - "execution_approval"
  - "requested_changes"
  - "current_child_selection"
  - "user_defined_provenance"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
  - "rest_edit_execution_result"
depends_on:
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
  - "core.runbook"
  - "core.fusion-api.rest-api-client"
  - "core.auth.fusion-oauth-authentication"
uses_core:
  - "core.project-mgmt.artifact-version-manager"
  - "core.project-mgmt.artifact-registry-manager"
  - "core.project-mgmt.project-state-manager"
  - "core.runbook"
  - "core.fusion-api.rest-api-client"
  - "core.auth.fusion-oauth-authentication"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/global-payroll/payroll-balances/balance-groups/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/global-payroll/payroll-balances/balance-groups/current/"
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
    - "11.13.27.01.0 or later"
side_effects:
  - "REST edit preflight reads the exact parent, proposed-name conflicts and only applicable child/reference inventories."
  - "Approved REST edits attempt requested header, eligible level/restriction and captured default-inclusion changes once; actual Fusion errors are reported without automatic retry."
  - "Core authentication may renew its private cache; sanitized run diagnostics and token estimates are written under the selected project."
required_privileges:
  - "Access to the selected Fusion environment and configured standard and Fusion Common OAuth scopes."
  - "Fusion privileges to view and update the selected user-defined Balance Group and the explicitly approved supported components."
  - "An active project Run Book bound to the same Fusion target and an exact Balance Groups task context."
---

# Balance Groups Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Balance Groups` under `Payroll Balances`.

## Setup Task Skill Contract

- task_code: `ORA_PAY_MANAGE_BALANCE_GROUPS`
- task_name: `Balance Groups`
- parent_skill_id: `hcm.global-payroll.payroll-balances`
- pillar: `HCM`
- offering: `Global Payroll`
- functional_area: `Payroll Balances`
- functional_area_code: `ORA_PAYROLL_BALANCES`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: `""` (no business-object selection)
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Minimum Release Availability

This task requires the exact target environment's current release to be
**11.13.27.01.0 or later**, inclusive. Before every task-specific operation,
including balance and reference reads, metadata requests, sample generation,
export, validation, preparation, preview, or import, execute BG.LOOKUP_RELEASE
and BG.CHECK_RELEASE from the compiled ora-resource graph. The lookup contract
is owned by ora-resource/ora_reference_lookups.md; eligibility policy is owned
by ora-resource/ora_design_enforcement.md.

A lower release makes the task unavailable. Missing, invalid, or failed release
verification blocks execution. Both paths stop at BG.RELEASE_BLOCKED; no waiver,
alternate route, or registry-readiness override may bypass eligibility.
Informational help may explain availability without executing the task. This
controls FSCR task availability and does not change Fusion server-side API
permissions.

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Balance Groups` under `Payroll Balances`.

## Setup Task Metadata

- Task name: `Balance Groups`
- Task code: `ORA_PAY_MANAGE_BALANCE_GROUPS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`

## CSV Export, Import, and Validation Workflow

First pass the Minimum Release Availability gate for the exact target environment.

This workflow applies to creation and explicitly requested setup-data imports.
Ordinary edit/update requests use REST Editing Execution below. Catalog-backed FSM import metadata and the empty
businessObject remain unchanged. REST edits need no CSV export, ZIP, Data Loader
session or registered Data Loader business object.

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Validate the requested inputs and reference values using the task's `ora-resource/` rules and `shared.validation.reference-data-validator`.
2. Generate the requested CSV rows using the documented mappings and a verified, compatible task CSV schema and metadata already available in the workspace. Reuse a valid prior template/export; a new export is not a prerequisite. Route to `shared.setup-export.task-level-export` only when the required schema or metadata is unavailable or incompatible.
3. Package the CSV rows with the required companion members and unchanged `ASM_SETUP_CSV_METADATA.xml`, then validate the complete package with `shared.validation.setup-data-validator` and the task rules.
4. Import the validated ZIP with `core.data-loader` using the FSM route and its approval workflow. Keep `businessObject` empty.

Use this task metadata when invoking those skills:

- Offering: `Global Payroll`
- Functional area / Setup Object: `Payroll Balances`
- Setup task name: `Balance Groups`
- Setup task code: `ORA_PAY_MANAGE_BALANCE_GROUPS`
- Data Loader import mode: `FSM`

### FSM Import Contract

Prepare the FSM setup-data archive for `ORA_PAY_MANAGE_BALANCE_GROUPS` from the verified inputs. The archive must contain `ASM_SETUP_CSV_METADATA.xml` and the task's required CSV members. Once preparation is complete, preserve the final archive unchanged and let `core.data-loader` validate and classify it as FSM with `sourceType: "FSM"`. Keep the task-validation and approval gates required by `core.data-loader`.

The task's `ora-resource/` rules validate the inputs, FSM artifact format, task identity, and complete requested scope. A missing prepared archive is a generation step, not an export blocker: use the verified reusable task schema and metadata to create the CSV package. If a supplied archive is invalid, regenerate it from that verified source and revalidate before import. Do not start or wait for a new export when a compatible source is already available. Only missing or incompatible schema or metadata requires the routed export workflow; do not invent headers or metadata.

Before handing an archive to core.data-loader, this Balance Groups task must inspect its local format, before authentication or live metadata lookup for that handoff. An FSM XML configuration package containing `ASM_MIG_PROCESS_INFO.xml` and nested `businessObjectData/` or `taskListData/` archives is reference material for this CSV route. Reject it as `FSM_CONFIGURATION_PACKAGE_UNSUPPORTED`, including when a CSV metadata marker has been added. Do not upload it as a task CSV package, inject a CSV metadata marker, or infer a conversion from XML tags. Prepare a separate CSV package using the verified reusable task schema and metadata; obtain them through `shared.setup-export.task-level-export` only if unavailable or incompatible. This preparation gate belongs to the Balance Groups task; it does not change generic core Data Loader behavior.

### Task Validation and Child Scope

Load `ora-resource/ora_input_validation.md`, `ora_reference_lookups.md`, `ora_dependency_readiness.md`, `ora_design_enforcement.md`, and `ora_error_handling.md` through the compiled task registry. The reference rules retain exact read-only LDG and parent-duplicate checks and document the sample's structural evidence. Consult `ora_defaulting_rules.md` before filling omitted values.

Definitions, group inclusions, balance/dimension assignments, and default inclusions are represented in the supplied XML reference. Their CSV fields and relationships must come from the task CSV template; they must not be limited to an existing HDL `AttributeCode`. The sample does not establish restriction-row or usage support. Verify their task-template coverage, and use the separate Balance Group Usages task when its contract is required. Never silently reduce a combined request to parent-only creation.

Refresh persisted planning and task-context `business_objects` from this manifest when resuming an earlier HDL plan. They must be empty for this task. Preserve task identity, sequence, and the active Run Book binding; changed artifacts require the normal task-validation and Data Loader approval workflow.


## REST Editing Execution

This is the execution route for explicit edit/update requests to an existing
user-defined Balance Group, selected by the developer's 2026-10-27 request.
The ora-resource graph owns validation/lookups and ends at
BG.EDIT_PREFLIGHT_READY or BG.EDIT_NO_CHANGE. This section owns confirmation,
shared-client dispatch and verification. Use core.fusion-api.rest-api-client/scripts/fusion_rest_client.py and
core-auth; no new executor, browser session, transport, scripts or test harness
is required. The HAR is development evidence, never a runtime dependency or
credential source. These Redwood contracts are source-backed task integrations,
not a general public REST support guarantee.

### Supported edit scope

| Requested action | Route and conditions |
|---|---|
| Display name and/or description | Update the same parent after exact current-name/LDG resolution and any proposed-name conflict check; preserve BaseGroupName, LDG, level, restriction flags and all child records |
| Balance Group Level | Employee maps to N, Organization to Y. Require user-defined provenance, complete zero assignments/defaults and no dimension restrictions. Supported profiles include zero restriction rows with N/N flags and an empty parent with both flags blank/null for Employee-to-Organization; preserve blank/null flags by omitting them from the level PATCH. Category-only, enabled/mixed flags or actual restriction-flag changes need their own preservation contract. Complete zero links needs no child write; existing plain linked definitions are synchronized after the parent |
| Existing restriction references | Select one eligible existing restriction, require Alterable Y and no dependent assignments/defaults, resolve proposed category/dimension references and preserve its identity, link and omitted reference |
| Existing default inclusion | Resolve one existing row and both final category/dimension references, then attempt the captured default PATCH once after confirmation. The developer explicitly permits server validation despite the HAR's HTTP 500; that historical response is not a preflight blocker and success is not assumed |
| Other child actions or explicit clearing | Additions/removals, flag cleanup, LDG/base-name moves, description/reference clearing, and simultaneous actual level plus child-reference changes require their own source-backed contract; do not simulate them by deletion/recreation |

### Preflight and retained plan

1. Begin with the implementation router, active matching project/Run Book and
   configured HTTPS environment. Read the shared client's standard Fusion REST
   instructions. Require current view/update privileges; preserve any server
   authorization rejection instead of trying another account or host.
2. Execute the release gate and compiled REST edit branch. Resolve the current
   group by its exact current name and LDG; an absent parent never selects
   create. Retain current identity and values independently of requested values.
3. Header name/description edits skip child/reference reads unless a separately
   requested effect needs them. An actual level change loads complete linkage,
   assignments, defaults, restrictions and applicable definition-level state.
   Restriction edits load their current/eligible selection and dependencies.
   Usages stays informational; do not retrieve it just to display a tab.
4. Before pending writes, require user-defined provenance from reconciled creation evidence, an
   authoritative matching baseline or explicit user confirmation. A name prefix,
   CreatedBy string or null ModuleId is not proof. Apply current Oracle editing
   eligibility and the bounded profiles in ora_design_enforcement.md.
5. Validate every requested effect before planning writes. For a current child,
   distinguish the old selected row from proposed reference values; require a
   unique selection and reconcile it with the same parent's linkage. A default
   or restriction key is never the parent key. Missing/ambiguous/incomplete
   results block. A fully verified no-change effect needs no PATCH.
   For a default edit, resolve proposed references and any omitted reference
   from the selected current row's full label through the declared category or
   level-aware dimension lookup. The list does not expose their numeric IDs;
   do not invent them. Historical HAR errors do not establish the current
   request's outcome and must not prevent an otherwise validated attempt.
6. Retain an internal immutable plan containing configured origin, exact task,
   current/proposed business values, parent/base/LDG identity, selected child
   identities, complete applicable dependency snapshots, exact payloads and
   order, expected acknowledgments and read-back comparisons. Do not persist
   runtime payloads, credentials, setup IDs, previews or approval material in
   tracked files or project artifacts. No source HAR value becomes target data.

**Redaction:** Never print or persist access tokens, cookies, secrets, private keys, token-cache contents, or sensitive payloads in logs, diagnostics, or reports.

### One business confirmation

Show the current group, LDG, configured environment and each requested business
before/after change. For a level transition with plain linked definitions, state
that their levels will be synchronized too. Keep endpoints, IDs, raw payloads
and unrelated child details internal and bound to this same plan. Ask whether
to proceed with these changes, then wait for a later contextual explicit yes
immediately before the first write. Authoring, export, create or an old
Data Loader approval does not approve this REST edit.

If retained state is lost or the target, configuration, scope or baseline has
changed, rerun applicable preflight and present a new confirmation. Refresh
stale identity/dependency reads before dispatch; a replacement ID or changed
dependency state invalidates approval. Do not silently merge a different target
or new cleanup into the approved plan.

### Shared REST dispatch

All supported edit calls use PATCH to this fixed relative path, with one
PayRestName query value and JSON containing keyAttributes and attributes:

```text
/hcmRestApi/redwood/11.13.18.05/payrollGeneric/payrollGenericUpdate
```

| Order when applicable | PayRestName | Key and captured JSON type | Attributes and captured JSON types |
|---|---|---|---|
| 1. Parent name/description | BalanceGroupUI_BalanceGroupVO2 | BalanceGroupId as a decimal string | Requested GroupName and/or Description strings; omit unrequested fields |
| 2. Parent level | BalanceGroupUI_BalanceGroupVO2 | Same BalanceGroupId as a decimal string | GroupLevelFlag string N or Y |
| 3. Each approved existing plain definition | BalanceGroupUI_BalanceAttributeDefinitionVO3 | AttributeId as a lossless JSON integer | GroupLevelBalance string matching the approved parent level |
| 4. Each approved existing restriction | BalanceGroupUI_BalanceAttributeDefinitionVO3 | Selected AttributeId as a lossless JSON integer | BalanceCategoryId and BalanceDimensionId as decimal strings; changed category uses the confirmed helper-derived FK and an omitted field retains its current resolved numeric reference |
| 5. Each approved existing default inclusion | BalanceGroupUI_BalanceAttributeDefaultVO3 | Selected BalAttributeDefaultId as a lossless JSON integer | BalanceCategoryId and BalanceDimensionId as decimal strings, both included as captured. Use the helper-derived category FK and exact dimension ID; resolve an omitted user reference from the selected current row to preserve it |

Use a serializer that preserves integers exactly, with positive decimal ID
validation and no float conversion. Do not add who fields, BaseGroupName,
restriction flags, ModuleId, ObjectVersionNumber, CSV names or invented keys.
No supported edit uses payrollGenericCreate or payrollGenericDelete. Retain
only applicable operations: a simple name/description edit is one PATCH, a
parent-only level edit is one PATCH, and each selected restriction/default edit
is one PATCH. Default editing uses the captured VO3 even though its recorded
attempt failed; do not replace it with a guessed provider.
Do not combine separate captured level and
name/description request shapes or alter the provider/version as a fallback.

For level changes, after the parent acknowledgment repeat the declared linked
definition-level GET and require the approved identity set unchanged, then send
the planned GroupLevelBalance PATCH for each distinct existing definition.
The captured generic GET already reported Y before its explicit Y PATCH, so
matching that reported flag alone must not silently remove synchronization.
Do not create a new definition or remove links, restrictions or defaults.

Dispatch each approved operation once with the shared client, --method PATCH,
--query PayRestName=<approved-provider>, and the retained serialized body.
Use Content-Type=application/json, Accept=*/*, Accept-Language=en,
Cache-Control=no-cache, Pragma=no-cache and REST-Framework-Version=9. Core-auth supplies current authentication. Let the shared
transport manage encoding, framing and origin binding; do not replay captured
cookies, authorization, browser headers, trace identifiers or br/zstd encoding.
Safely quote JSON passed to the client; never interpolate user strings into
shell syntax. No automatic PATCH retry is permitted, including after 401/403.

### Verification and partial outcomes

For parent/definition PATCHes require HTTP 200, valid JSON, the same requested
key and expected changed values. Compare decimal identities without precision loss.
For parent responses map BalanceCategoryAttributeFlag/BalanceDimensionAttributeFlag
to the query's BalanceCategoryAttFlag/BalanceDimensionAttFlag when checking
preservation. Reject changed base identity, LDG or unrequested fields that have captured baseline values; do not invent missing baseline fields from the response.

After all acknowledgments, repeat the exact parent lookup using the approved
new display name for a rename, otherwise the current name. Require the original
parent ID, BaseGroupName and LDG, all requested header values and preserved
unrequested values. Old-name absence or an acknowledgment alone is insufficient.

For restriction edits repeat the declared current/editable restriction lookups
and general linkage; require the same existing attribute/inclusion identities,
approved category/dimension references/labels and unchanged unrelated rows.
For a default-inclusion attempt, report the actual HTTP status and error body.
Any non-success response, including JBO-27008, is a failed operation and must
remain visible; do not replace it with a local unsupported-contract message or
pretend the earlier HAR response was this run's result. After HTTP 200 with a
non-error JSON response, compare returned identities/references when present,
then repeat the declared default list and general linkage. Require the same
BalAttributeDefaultId and supporting AttributeId, both expected canonical labels,
preserved unrelated rows and unchanged parent identity. The capture has no
successful default response schema; HTTP 200 alone cannot prove an update.
For level changes repeat applicable inventories and the definition-level query;
require unchanged identity sets and no newly appearing dependent rows. Require
each definition PATCH response's GroupLevelBalance to match the approved level;
the generic query's GroupLevelFlag is supplementary evidence, not a substitute
for those component acknowledgments.

Stop at the first error, malformed/mismatched response, dependency change or
uncertain transport outcome. Multiple calls are not transactional. Record each
accepted business effect and remaining work; do not retry accepted parent
changes, automatically roll back, delete/recreate or switch to FSM. Safe reads
may reconcile current state; a retry requires a fresh complete plan and approval.
If read-back fails, report acknowledged changes with verification blocked.
Report full success only when all requested effects and preserved identity
verify; a parent level success followed by a failed definition update is partial.

Persist only sanitized task/environment, stage, counts, confirmed effects,
failure class and next action under project state/runs; append operational token
estimates under the selected project's prescribed log. Keep technical details,
runtime identities, payloads, raw HARs, credentials and approval artifacts out of
those records and out of business-facing confirmations/results.

Developer instruction, 2026-10-27: follow the captured REST default-edit pattern
and allow Fusion to return an error. This removes only the historical-error
preflight refusal; it is not mutation approval, a success assertion or a write
retry/cleanup authorization. Actual server failure stops the current sequence
and is reported with confirmed partial effects.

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

Use the parent functional-area skill `hcm.global-payroll.payroll-balances` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
