---
skill_id: "erp.project-financial-management.project-foundation.specify-number-of-days-to-display-people-with-terminated-assignments"
name: "Specify Number of Days to Display People with Terminated Assignments Setup Task Guidance"
description: "Views or sets the Site-level number of days that people with terminated assignments remain selectable in supported Project person searches."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Foundation"
functional_area_code: "ORA_PJF_PROJECT_FOUNDATION_FA"
task_code: "PJF_NUMBER_DAYS_AFTER_TERMINATION_DISP_EMP_PJTS_PROFILE_OPT"
task_name: "Specify Number of Days to Display People with Terminated Assignments"
parent_skill_id: "erp.project-financial-management.project-foundation"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "orchestration"
execution_mode: "hybrid"
owner_team: "ERP project financial management pillar team"
version: "0.1.5"
inputs:
  - "fusion_environment_context"
  - "desired_terminated_assignment_display_days"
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
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
  - "core.fusion-api.apps-common.profile-options"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/specify-number-of-days-to-display-people-with-terminated-assignments/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/specify-number-of-days-to-display-people-with-terminated-assignments/current/"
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
  - "Reads the PJF_TERMINATED_EMPLOYEE_DAYS profile definition, levels, and Site value."
  - "Default REST route, after exact preview approval, delegates one Site configured-value update to the common Profile Options provider."
  - "Explicitly requested FSM route exports fresh task setup data and delegates the reviewed package to Core Data Loader's validation and approval workflow."
required_privileges:
  - "REST update only requires FND_APP_MANAGE_ALL_PROFILE_VALUES_PRIV through the Profile Options provider workflow."
  - "FSM import uses the export and Core Data Loader workflows' runtime authorization prerequisites."
---

# Specify Number of Days to Display People with Terminated Assignments Setup Task Guidance

## Purpose

Views or updates the `PJF_TERMINATED_EMPLOYEE_DAYS` profile option for `Specify Number of Days to Display People with Terminated Assignments` under `Project Foundation`.

The setting is Site-only. `0` hides the terminated-person option; a positive number makes the option available for that many days after termination where a consuming Project person search supports it. The person searching in that consumer must select the option. This configuration does not change employment, assignment, or project membership data and does not prove the downstream runtime search result.

## Setup Task Skill Contract

- task_code: `PJF_NUMBER_DAYS_AFTER_TERMINATION_DISP_EMP_PJTS_PROFILE_OPT`
- task_name: `Specify Number of Days to Display People with Terminated Assignments`
- parent_skill_id: `erp.project-financial-management.project-foundation`
- pillar: `ERP`
- offering: `Project Financial Management`
- functional_area: `Project Foundation`
- functional_area_code: `ORA_PJF_PROJECT_FOUNDATION_FA`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill to view the current Site value or set its number of days. Supply a canonical nonnegative decimal integer from `0` through `2147483647` to request a change. If the desired number of days is omitted, the skill performs a view/no-op and does not write.

Use the common `core.fusion-api.apps-common.profile-options` provider for direct profile reads. For a set request, select exactly one route in execution_options: `REST update` (default) or `FSM import` (explicit selection only). Use FSM only when the user explicitly requests FSM import. A ZIP or existing Data Loader session alone does not select FSM; retain the explicit request in the handoff. Reject unknown or conflicting selections. A failed route never switches automatically. Do not construct a direct REST client, browser flow, OAuth flow, create, delete, or clear operation in this task skill.

## Setup Task Metadata

- Task name: `Specify Number of Days to Display People with Terminated Assignments`
- Task code: `PJF_NUMBER_DAYS_AFTER_TERMINATION_DISP_EMP_PJTS_PROFILE_OPT`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## Profile-Option Execution Contract

Fixed profile option: `PJF_TERMINATED_EMPLOYEE_DAYS`.

1. Invoke the Core provider for the schema, exact profile definition `PJF_TERMINATED_EMPLOYEE_DAYS`, level capabilities, Site collection and exact `SITE` item using the ordered resolvers in `ora-resource/ora_reference_lookups.md`.
2. For a changed value, confirm that the Site level is enabled and updatable and that the target does not contradict this task's Site-only scope. Product and User levels are not valid update scopes for this task. A view or exact no-op reports observed capability restrictions without requiring write privilege or mutation approval.
3. For a requested change, validate the supplied value as canonical decimal digits only: no sign, whitespace, decimal point, blank, or null; the numerical value must be at most `2147483647`.
4. Present the exact environment, selected route, profile name, level, current value, and desired value through the selected workflow. For FSM, Data Loader owns final explicit approval after task-rule validation; that approval is not needed to pass this read-only graph.
5. Delegate one change through the selected route, then independently read back and report the stored value. A submitted FSM process is pending, not a verified update.

Do not retry a failed update automatically. Do not create a missing Site row, delete a value, or clear a value. Stop on unreadable, missing or ambiguous profile/level/value state. Disabled or non-updatable capability blocks a changed-value update; a view or exact no-op reports it without writing.

## Core Workflow Handoff

Use Codex directives to invoke `core.fusion-api.apps-common.profile-options`.
For reads and REST updates, supply the selected environment and project, fixed profile code
`PJF_TERMINATED_EMPLOYEE_DAYS`, action `view` or `update`, level `SITE`, existing
scope key `SITE`, and the exact requested days when updating. The task owns the
numeric policy and scope restrictions; Core owns authentication, authorization,
transport, approval-bound submission and technical diagnostics.

For reads, ask the provider to execute the declared resolvers in order through
its documented REST workflow. The first resolver uses the provider's documented
describe operation to confirm the child resources and fields before following
them. Use the task's schema-confirmed level mapping when parent convenience
flags are absent; retain a provider gap if the mapping cannot be established.
Do not treat a generic client's ability to accept a URL as capability evidence.

For a changed value on the `REST update` route only, hand off one existing-item update to the provider with body
`{"ProfileOptionValue":"<validated-days>"}`. Core's Site update resource is
`/fscmRestApi/resources/11.13.18.05/profileOptions/PJF_TERMINATED_EMPLOYEE_DAYS/child/siteProfileOptionValues/SITE`.
The placeholder is replaced only by the validated canonical input before preview.
Show the exact target, current and desired values, method, resource and body;
obtain fresh approval immediately before the provider's write step. Perform
the independent readback resolver after acceptance. An HTTP success alone is
not a verified update. Tell the user to sign in to Fusion again to check the
change in the next user session, as required by the provider.

The resource graph validates lookup and design evidence; its preview terminal
does not submit a change or prove that a write completed. A preview may disclose
an unresolved authorization prerequisite, but must not be labeled executable
or successful. The REST provider's write prerequisites apply only to REST update. A view or exact
no-op never reaches the mutation handoff.

Delegate execution to the owning skills' documented workflows through
Codex directives. Do not add a task-local executor, import internal framework
Python functions, call authentication helpers directly, inspect token claims or
caches, or implement an HTTP client. Do not modify Core configuration or source
to make this task run. Do not introduce user-account or role-discovery calls
as an undocumented substitute for the provider's authorization workflow.

## Preflight, Failure Handling and Evidence

Resolve the selected existing implementation project and configured environment
through the active workflow before external calls. Load the common Profile
Options provider's contract and this task's registry/resources; require exact
task identity, ready guidance and consistent source anchors. Read the exact
profile, complete level capability and configured Site row through that provider;
failed or incomplete reads never prove absence. View/no-op stays read-only.
For a changed value on either route, verify the exact existing Site identity; a missing row
blocks rather than enabling creation. For REST update only, delegate authorization handling to the
defined Profile Options provider workflow. This task performs no independent
role or privilege discovery and does not request administrator attestation as
a substitute for provider evidence. The declared REST privilege remains
a REST execution prerequisite; preserve the provider's preflight requirements.
If the REST provider requires verification but exposes no supported verification
workflow, report that provider prerequisite as unresolved and stop before writing.
Do not infer user authorization from enabled/updatable profile-level flags.
Invoke only the provider's documented workflows or commands through Codex
directives; do not import internal framework Python functions, implement a
task-local client, or invent a privilege lookup.

For REST dispatch, show the exact target, existing row, current and desired days,
operation and payload through the provider's supported preview/approval contract.
Re-read current presence/value and capabilities immediately before the one
approved update. A material change invalidates approval. Do not invent client
flags, a new endpoint or a task-local executor. Require independent exact Site
readback; report configured persistence separately from consuming-screen results.
Do not assert a live happy path merely from registry readiness or offline tests.

Classify input validation, catalog/metadata, auth/authz, transport/environment,
Fusion API, process failed, timeout, artifact persistence and approval blockers
using the owning service's actual stage. A failed/uncertain update holds further
writes: retain its safe correlation facts, reconcile through reads, and never
retry or compensate automatically. Optional FSM/export status checks use the
owning service's finite polling limits; on timeout report target, task, operation,
request/process ID, last status, elapsed wait and one safe next-check action.

Persist sanitized run/validation diagnostics in the selected project's declared
artifact locations with status, stage, failure class, message, recommended
action, environment, task identity and artifact/correlation references.
Preserve partial successes with an errors array. Failure to persist required
evidence stops the handoff; do not claim diagnostics or a successful update
were saved when they were not. Never print or persist credentials, tokens,
token-cache contents, authorization headers, private keys, raw responses or
sensitive person/customer data. Use Core's managed external token storage only.
These controls select no additional execution route and waive no existing gate.

## Explicit FSM Export and Import Workflow

`CSVExportImportSupportedFlag` is `Y`. Only when the user explicitly requests `FSM import`, use the documented
workflows below through Codex directives. REST write prerequisites do not apply.

1. Resolve the current baseline using the declared read-only provider lookups.
   Return a no-op when the exact desired value is already stored.
2. Obtain a fresh task setup-data export from the same target through
   `shared.setup-export.task-level-export`, including its preview and approval.
   Store the original ZIP under the project's `exports/` and keep it unchanged.
   Saved mappings are guidance, not an import package. Do not synthesize metadata,
   reuse stale exports or submit a lone CSV.
3. Prepare a separate review ZIP from that export. Change only ProfileOptionValue
   in the single existing matching FND_APP_PROFILE_VALUE.csv row. Preserve headers,
   row keys, audit columns and all companion members. Require byte-identical
   FND_APP_PROFILE_OPTION.csv, ORA_FND_APP_PROFILE_OPTION_LEVEL.csv,
   ASM_SETUP_CSV_METADATA.xml and any other companion members. Reject added,
   removed, duplicate or unsafe members, wrong task/environment, extra value rows,
   changed keys, definitions or levels, and an export baseline differing from
   the live Site read. Do not silently repair conflicts.
4. Retain the original-to-review comparison and exact member identities in the
   active workflow context for task-rule evaluation. Validate setup/reference
   data through `shared.validation.setup-data-validator` and
   `shared.validation.reference-data-validator` as their contracts require.
5. Hand the reviewed native FSM ZIP, exact task and target, requested days,
   baseline comparison and task-validation findings to `core.data-loader`.
   Use its documented workflow. Data Loader owns source validation, preview,
   approval, artifact integrity, submission, status and execution evidence.
6. When Data Loader requests task validation, apply this task's numeric,
   identity, activation, Site capability and single-cell/package-preservation
   rules to the supplied data and return findings only. Missing comparison
   evidence blocks the handoff. REST PATCH capability and the separate Profile
   Options write-privilege check do not apply to FSM. Do not invoke Profile
   Options action=update on this route or implement another loader.
7. Preserve Data Loader's approval and execution gates. Export/review approval
   is not import approval. If a fresh baseline shows the exact desired value
   already present, return a no-op. A material state, capability or package
   change requires fresh preparation and a new handoff; never change approved
   data or attempt a different route after a denial.
8. Report initiation as pending with its process reference. Follow Data Loader's
   status contract; check status only when that workflow or a later user request
   selects it. After confirmed completion, use the read-only provider resolvers
   for independent readback. Until then, do not claim verified success.

### Reusable FSM field mapping

The fresh export supplies the authoritative row. During the load hook, consume
the final immutable prepared FND_APP_PROFILE_VALUE.csv. Require exactly one row:

| Field | Required identity or value |
|---|---|
| FND_APP_PROFILE_OPTION.ProfileOptionName | PJF_TERMINATED_EMPLOYEE_DAYS |
| FND_APP_PROFILE_OPTION.ApplicationId | 10037 |
| LevelName | SITE |
| LevelValue | SITE |
| ProfileOptionValue | Exact validated requested days |

The companion definition must identify the same profile/application. Preserve
all other columns and companion members as above. The mapping supplies no live
current value, privileges, metadata or authorization evidence.

Use this task metadata when invoking those skills:

- Offering: `Project Financial Management`
- Functional area / Setup Object: `Project Foundation`
- Setup task name: `Specify Number of Days to Display People with Terminated Assignments`
- Setup task code: `PJF_NUMBER_DAYS_AFTER_TERMINATION_DISP_EMP_PJTS_PROFILE_OPT`




## Inputs

- `fusion_environment_context`
- `desired_terminated_assignment_display_days` — optional for a view; required for a set
- `execution_options` — set route: `REST update` by default; `FSM import` only by explicit selection
- `project_context`

## Outputs

- `profile_option_result`
- `execution_result`
- `diagnostics`
- `audit_summary`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the parent functional-area skill `erp.project-financial-management.project-foundation` for functional-area sequencing and scope decisions. The numeric policy and Site-only scope are traced to the design review for this setup task; the selected Core workflow is the execution boundary. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Data Loader handoff

Hand the reviewed native package, exact task and target, requested changes,
validation findings and supporting evidence to `core.data-loader`. Use its
documented workflow; Data Loader owns source validation, preview, approval,
artifact integrity, submission, status and execution evidence. This skill owns
only task-specific preparation and rules. Return findings when Data Loader
requests task validation; do not implement or prescribe its execution lifecycle.
Existing domain restrictions and feature-owner gates remain in force.
