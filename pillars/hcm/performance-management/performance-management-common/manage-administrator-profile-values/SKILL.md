---
skill_id: "hcm.performance-management.performance-management-common.manage-administrator-profile-values"
name: "Manage Administrator Profile Values Setup Task Guidance"
description: "Routes effective profile-value reads and approved configured-value changes for Performance Management, alongside catalog-supported profile setup-data transfer."
layer: "pillar"
pillar: "HCM"
offering: "Performance Management"
functional_area: "Performance Management Common"
functional_area_code: "ORA_PERFORMANCE_MANAGEMENT_COMMON"
task_code: "FND_MANAGE_ADMINISTRATOR_PROFILE_VALUES"
task_name: "Manage Administrator Profile Values"
parent_skill_id: "hcm.performance-management.performance-management-common"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "orchestration"
execution_mode: "hybrid"
owner_team: "HCM performance management pillar team"
version: "0.2.1"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "fusion_environment_context"
  - "profile_option_request"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
  - "effective_profile_result"
  - "profile_change_result"
depends_on:
  - "core.fusion-api.apps-common.profile-options"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/performance-management/performance-management-common/manage-administrator-profile-values/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/performance-management/performance-management-common/manage-administrator-profile-values/current/"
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
  - "Reads effective or configured profile values through the declared core provider."
  - "May change configured profile values only through that provider's exact-target approval workflow."
required_privileges:
  - "Read access for the selected profile resource."
  - "FND_APP_MANAGE_ALL_PROFILE_VALUES_PRIV for configured-value changes."
---

# Manage Administrator Profile Values Setup Task Guidance

## Purpose

Owns Performance Management task routing for effective profile reads, approved
configured-value changes, and explicit profile setup-data transfer. The core
profile provider owns REST mechanics; the existing Data Loader owns bulk import.

## Setup Task Skill Contract

- task_code: `FND_MANAGE_ADMINISTRATOR_PROFILE_VALUES`
- task_name: `Manage Administrator Profile Values`
- parent_skill_id: `hcm.performance-management.performance-management-common`
- pillar: `HCM`
- offering: `Performance Management`
- functional_area: `Performance Management Common`
- functional_area_code: `ORA_PERFORMANCE_MANAGEMENT_COMMON`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill for a Performance Management profile-option dependency check,
an explicit scoped profile-value change, or planning/export/import/validation
of profile setup data. An option-only request requires no Check-In template.

## Setup Task Metadata

- Task name: `Manage Administrator Profile Values`
- Task code: `FND_MANAGE_ADMINISTRATOR_PROFILE_VALUES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

This section applies to explicit setup-data export/import requests, not to the
effective-value dependency reads or individual profile changes described below.

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Performance Management`
- Functional area / Setup Object: `Performance Management Common`
- Setup task name: `Manage Administrator Profile Values`
- Setup task code: `FND_MANAGE_ADMINISTRATOR_PROFILE_VALUES`




## Effective Reads and Requested Profile Changes

For a scoped profile request, use
[Apps Common Profile Options](../../../../../core/fusion-api/apps-common/profile-options/SKILL.md)
and its required reference. This is the declared core provider for this branch;
do not construct a second client, use a browser, or route an effective read
through a bulk FSM export. Resolve this task using Performance Management /
Performance Management Common / FND_MANAGE_ADMINISTRATOR_PROFILE_VALUES in the
active catalog before an external operation.

1. Accept the exact profile code, operation (effective read, configured read,
   create, update, or delete), target environment and project context. For a
   write, also require level/scope and desired value or explicit deletion.
   A consuming task's read request does not authorize a write.
2. Delegate effective-session reads to the provider's `profileValues` contract.
   Return the exact code, effective value, target/session scope, verification
   time, and sanitized source reference. Keep missing, ambiguous, auth/transport
   failures, and unverified values distinct; never coerce them to N or Y.
   Configured site/product/user values are not effective-value evidence.
3. For an explicitly requested write, let the provider resolve the definition,
   current child record, permitted values/meaning, supported level and its
   enabled/updatable flags, privilege and scope key. Show the exact environment,
   operation, code, level/scope, current and proposed value. Obtain explicit
   approval immediately before the provider's mutation. Never write to the
   read-only `profileValues` resource or reuse template approval for this change.
4. Return the provider's result and diagnostics. After a configured-value
   change, tell the user to re-login as required by the core provider, then use
   fresh effective-session evidence before reporting a consuming prerequisite
   satisfied. Do not equate a successful configured write with effective
   enablement in the old session. Do not retry a write automatically.
5. Record the sanctioned sanitized project result using the existing persistence
   policy. Classify input, catalog, auth/authz, transport, API, approval, and
   persistence failures; preserve partial success and a safe read/check path.
   Stop on an unavailable provider contract rather than substituting a route.

For Check-In dependencies the caller maps this output into
`evidence.profile_options` records with `profile_option`, `effective_value`,
`value_source=effective`, and the common verified target/time/source fields.
Return only actual read results; this envelope is not an independent resolver
or permission to enable a feature. The existing calendar evidence additionally
retains the provider-resolved authoritative value meaning.

## Preflight and Error Handling

Before any external operation, validate the project workspace and selected
environment, the exact catalog task identity, profile code, and requested
operation. Keep effective-session reads separate from configured-value reads.
For a change, require the level/scope, desired value or explicit deletion, and
the provider's verified definition, supported level, scope key, current record,
permitted values, and required privilege. Present the exact target and change
for approval immediately before mutation. For bulk setup-data transfer, retain
the declared export, validation, and Data Loader preflight and approval gates.
Fail closed on missing input, ambiguous catalog or profile matches, unsupported
levels, unverified privilege, unavailable provider contracts, unsafe output
paths, or overwrite conflicts.

Delegate authentication, retry, and timeout handling to the selected core or
shared provider. A rejected cached token may be refreshed once under that
provider's read-only contract; never retry a live mutation automatically.
On an export/import polling timeout, stop with the task, environment,
ProcessId/requestId, last status, elapsed wait, and next-check guidance returned
by the provider. Retrieve available failure logs through that same provider;
preserve confirmed partial successes without resubmitting them.

Classify input validation, catalog mismatch, auth/authz, transport/environment,
Fusion API, process timeout, process failed, artifact persistence, and approval
blockers in the sanitized project run record. Preserve the operation, target,
status, safe message, recommended action, artifact references, and returned
external IDs. Do not report configured-write success as verified effective
enablement until a fresh user session confirms the effective value.

## Redaction and Diagnostic Evidence

Redact credentials, authorization headers, access and refresh tokens, token-cache
contents, client secrets, private keys, full encoded payloads, and sensitive
profile values from conversational output, logs, diagnostics, and project
artifacts. Never copy authentication properties or token caches into the
workspace. Retain only the non-sensitive profile code and value evidence needed
for the request, scope, verification time, sanitized source reference, and safe
error details. If a value is sensitive, record its verification status without
persisting or displaying that value. Reuse the provider's sanitized diagnostics
rather than copying raw HTTP requests or responses.

## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`
- `fusion_environment_context`
- `profile_option_request`: exact code, operation, and configured level/scope/value when applicable.

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`
- `effective_profile_result`: verified code/value and target/session/time/source evidence, or blocker.
- `profile_change_result`: provider outcome and effective-readiness state, or blocker.

## Implementation Notes

Use the parent functional-area skill `hcm.performance-management.performance-management-common` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
