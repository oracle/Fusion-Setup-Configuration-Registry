---
skill_id: "erp.project-financial-management.project-costing-base.allow-account-updates-on-project-related-distributions"
name: "Allow Account Updates on Project-Related Distributions Setup Task Guidance"
description: "Manages Site and exact User overrides for PJC_ALLOW_ACCOUNT_OVERRIDE through Apps Common Profile Options."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Costing Base"
functional_area_code: "ORA_PJC_PROJ_COSTING_BASE_FA"
task_code: "PJC_ALLOW_UPDATE_OF_ACCTS_PROJECT_DISTRIBUTIONS_PROFILE_OPT"
task_name: "Allow Account Updates on Project-Related Distributions"
parent_skill_id: "erp.project-financial-management.project-costing-base"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "orchestration"
execution_mode: "hybrid"
owner_team: "ERP project financial management pillar team"
version: "0.1.2"
inputs:
  - "fusion_environment_context"
  - "account_override_operation"
  - "profile_level"
  - "desired_account_override_setting"
  - "target_user_name"
  - "execution_options"
  - "project_context"
outputs:
  - "profile_option_result"
  - "execution_result"
  - "diagnostics"
  - "audit_summary"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "core.fusion-api.apps-common.profile-options"
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
uses_core:
  - "core.fusion-api.apps-common.profile-options"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-costing-base/allow-account-updates-on-project-related-distributions/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-costing-base/allow-account-updates-on-project-related-distributions/current/"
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
  - "Reads the PJC_ALLOW_ACCOUNT_OVERRIDE definition, Site/User capability, configured values, and target User identity when requested."
  - "After exact approval, delegates one Site or User configured-value create, update, or eligible User deletion to core.fusion-api.apps-common.profile-options."
required_privileges:
  - "FND_APP_MANAGE_ALL_PROFILE_VALUES_PRIV to create, update, or delete profile option values"
---

# Allow Account Updates on Project-Related Distributions Setup Task Guidance

## Purpose

Manages whether account updates are allowed on eligible project-related
distributions. It changes only configured values for `PJC_ALLOW_ACCOUNT_OVERRIDE`;
it does not rewrite existing distributions, create accounts, or bypass
transaction-specific account-change restrictions.

## Setup Task Skill Contract

- task_code: `PJC_ALLOW_UPDATE_OF_ACCTS_PROJECT_DISTRIBUTIONS_PROFILE_OPT`
- task_name: `Allow Account Updates on Project-Related Distributions`
- parent_skill_id: `erp.project-financial-management.project-costing-base`
- pillar: `ERP`
- offering: `Project Financial Management`
- functional_area: `Project Costing Base`
- functional_area_code: `ORA_PJC_PROJ_COSTING_BASE_FA`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill to view or maintain Site and User overrides for `Allow Account
Updates on Project-Related Distributions`.

## Hybrid Profile-Option Contract

- Fixed profile option: `PJC_ALLOW_ACCOUNT_OVERRIDE`
- Supported levels: `SITE` and `USER`; `PRODUCT` is not supported.
- `set` accepts explicit `enable` or `disable`, mapped to `Y` or `N`.
- A User request requires an exact target-environment UserName-to-UserGuid
  reference lookup before preview. Zero, multiple, approximate, or failed
  resolution blocks the operation.
- For User `remove`, delete only the exact resolved User item. Never replace a
  removal with a blank value. An already-absent User override is a no-op.
- A User `Y` or `N` takes precedence over Site. After a User change or removal,
  verify both the persisted User state and the relevant Site fallback.
- Delegate all profile and user REST operations to
  `core.fusion-api.apps-common.profile-options`; never create a local client,
  construct URLs, or manage OAuth.
- Before a mutation, require current-state reads, an immutable exact preview,
  explicit approval, a single mutation, and independent readback. Do not retry
  a create, update, or delete automatically.

Read task-local resources in this order before acting:

1. `ora-resource/ora_input_validation.md`
2. `ora-resource/ora_reference_lookups.md`
3. `ora-resource/ora_dependency_readiness.md`
4. `ora-resource/ora_defaulting_rules.md`
5. `ora-resource/ora_design_enforcement.md`
6. `ora-resource/ora_error_handling.md`
7. `ora-resource/ora_rule_registry.json`

## Setup Task Metadata

- Task name: `Allow Account Updates on Project-Related Distributions`
- Task code: `PJC_ALLOW_UPDATE_OF_ACCTS_PROJECT_DISTRIBUTIONS_PROFILE_OPT`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y`. Use FSM CSV only for an explicitly
requested export, validation, or migration import; it is not the default route
for targeted Site/User maintenance.

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import an explicitly requested, validated, and approved FSM CSV package
   with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Project Financial Management`
- Functional area / Setup Object: `Project Costing Base`
- Setup task name: `Allow Account Updates on Project-Related Distributions`
- Setup task code: `PJC_ALLOW_UPDATE_OF_ACCTS_PROJECT_DISTRIBUTIONS_PROFILE_OPT`




## Supported Operations

1. `view`: Read Site state and, when a UserName is supplied, exact User
   identity and User override through Apps Common.
2. `set`: Create or update the selected Site or exact User value after approval.
3. `remove_user_override`: Delete only the exact approved User override after
   showing its fallback Site value; never delete the Site value.
4. `export`, `validate`, or `import`: Follow the explicit FSM CSV workflow.

## Preflight and Failure Handling

Preview and execution are separate phases. The task-rule graph validates inputs,
reads, dependencies and design to return preview-ready facts; it never executes a
mutation. Preparing this read-only preview requires no mutation approval. Missing
approval leaves execution pending, not preview blocked. Immediately before the
Apps Common Profile Options execution workflow, require explicit approval bound
to that exact preview and refresh the approved baseline. A changed target, value,
identity, capability or operation invalidates approval. View and exact no-op never
consume mutation approval. Delegate privilege handling to the selected provider;
a known authorization denial remains a blocker, and a successful GET does not
prove write authorization.

Begin through the implementation router and the selected project workflow.
Before any external read or write, verify the registered target environment,
exact task identity, selected Apps Common capability, phase-appropriate authorization and
the requested operation. For direct profile access, bind the request to
PJC_ALLOW_ACCOUNT_OVERRIDE and the selected SITE or USER level. For USER,
resolve one exact target UserName-to-UserGuid identity and preserve Site
fallback evidence. Reject PRODUCT scope and Site deletion.

For `view`, report the exact observed state, absence or capability limitations;
do not request a desired value, write privilege or mutation approval. A failed,
partial, ambiguous or wrong-target read is unknown state, never verified absence.
For `set` only, require explicit enable/disable intent normalized to Y/N and
an enabled/updatable target level. An exact current/desired match is a verified
no-op. For `remove_user_override`, require no replacement value; preserve exact
User identity, current override and Site fallback checks, and treat verified
absence as a no-op. An actual Set or removal requires writable capability and a preview
bound to the selected environment, profile, level, resolved identity, method
and exact payload, with explicit approval immediately before delegation.
Explicit `export`, `validate` and `import` requests follow their FSM workflow
and its own inputs/privileges/approval gates, not the direct Set requirements.
Refresh material baseline facts before dispatch; drift invalidates approval.
The owning capability retains authentication and transport. Never substitute
a guessed REST endpoint, browser action or migration import after a failure.

Classify input validation, catalog mismatch, auth/authz, transport/environment,
Fusion API, process timeout, process failed, artifact persistence and approval
blockers separately. A 401/403 does not establish which privilege is missing.
Only the selected Core service may perform its documented bounded recovery for
a read. Never automatically replay a create, update or delete, including after
authentication rejection, timeout or a lost response. Retain the original
operation and any returned identifiers; reconcile independently before a
separately approved correction. An accepted write followed by failed readback
or output persistence remains a possible side effect, not a safe retry.

For a profile change, complete only after the owning capability's independent
readback matches the exact approved scope/value and preserved state. For an
explicit FSM import, Data Loader owns the source capture, Task Hook findings,
single approval and submission; accepted initiation is in progress. Select its
status workflow only on a later results request, retaining the original process
identity, finite wait limits and available process logs. Never infer transaction
behavior from configuration readback or report a failed/partial import as
successful setup.

Persist a sanitized diagnostic through the declared project services with
status, stage, failure class, recommended action, task, environment, operation,
safe artifact references and available external identifiers. Preserve verified
partial successes with an errors array. Redact credentials, tokens, private
keys, authorization headers and protected response bodies; keep raw sensitive
responses outside reusable/tracked skill files. Artifact persistence failure
blocks a completion claim and never authorizes another mutation.

## Runtime Boundary

The effective profile allows account updates only when the originating
transaction independently permits them. A profile update does not grant a
general account-override entitlement or modify historical distributions.
