---
skill_id: "erp.project-financial-management.project-billing-base.manage-rate-change-reasons"
name: "Manage Rate Change Reasons Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Rate Change Reasons under the Project Billing Base functional area."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Billing Base"
functional_area_code: "ORA_PJB_PROJ_BILLING_BASE_FA"
task_code: "PJB_MANAGE_DISCOUNT_REASONS"
task_name: "Manage Rate Change Reasons"
parent_skill_id: "erp.project-financial-management.project-billing-base"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP project financial management pillar team"
version: "0.1.1"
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
  - "core.fusion-api.apps-common.lookups"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-billing-base/manage-rate-change-reasons/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-billing-base/manage-rate-change-reasons/current/"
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
  - "Writes sanitized task planning and validation evidence through project services; any future Fusion import requires the owning Data Loader workflow and its approval gate."
required_privileges:
  - "Applicable FSM import/export, lookup/translation and profile-read privileges; the selected current operation enforces authorization."
---

# Manage Rate Change Reasons Setup Task Guidance

For native FSM execution follow this task's [public Core import handoff](references/core-import-handoff.md), including retained preflight, final-archive rule evaluation, preview, approval and archive verification. This handoff uses the current installed public Core contracts; local validation does not authorize submission.

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Rate Change Reasons` under `Project Billing Base`.

## Setup Task Skill Contract

- task_code: `PJB_MANAGE_DISCOUNT_REASONS`
- task_name: `Manage Rate Change Reasons`
- parent_skill_id: `erp.project-financial-management.project-billing-base`
- pillar: `ERP`
- offering: `Project Financial Management`
- functional_area: `Project Billing Base`
- functional_area_code: `ORA_PJB_PROJ_BILLING_BASE_FA`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Rate Change Reasons` under `Project Billing Base`.

## Setup Task Metadata

- Task name: `Manage Rate Change Reasons`
- Task code: `PJB_MANAGE_DISCOUNT_REASONS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y`. This advertises catalog capability only. The Readiness and Scope gate below blocks runtime validation, preview and import until qualification is complete. Once that gate passes, route setup data work through the relevant owning workflows:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Project Financial Management`
- Functional area / Setup Object: `Project Billing Base`
- Setup task name: `Manage Rate Change Reasons`
- Setup task code: `PJB_MANAGE_DISCOUNT_REASONS`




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

Use the parent functional-area skill `erp.project-financial-management.project-billing-base` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.


## Readiness and Scope

Status: assisted task contract for customer CREATE, explicit UPDATE and
nonmutating validation of those intents. Supported non-key fields are Meaning,
Description, DisplaySequence, EnabledFlag, Tag and dates under an unchanged code.
The dependency contract requires genuine compatible task-native FSM sources and
complete current programmatic evidence for the selected operation. Missing,
failed, stale, incompatible or contradictory runtime evidence blocks the
operation before preview; successful compilation is not business validation or
permission to import. Alternate naming modes and unqualified representations
remain outside the supported profile. No private service/model source acquisition
is required from a customer to use the declared public-owner workflow.

The fixed standard type is PJB_DISCOUNT_REASON, application view 0 and set 0.
Preserve predefined/unknown-provenance reasons and existing parent metadata.
Exclude DELETE, recoding, type metadata, native translations, DFFs and lookup
extensions. This task maintains the reason list; it does not change a rate,
contract, bill/revenue plan, invoice, revenue or project cost transaction.

Read current target metadata through the selected export workflow. A newer
release or compatible optional column is not by itself a failure. Preserve
current headers and unrequested values; stop only the affected operation when
an actual contract is incomplete or incompatible. Template acquisition proves
schema only, not import acceptance, current values or saved-state verification.

## Aligned request and preparation contract

Use operation create, update or validate with records, run_id and intended_use_date; validate also requires intended_operation create or update. Apply the input resource to the entire batch. An exact existing CREATE match is a no-op; a conflicting CREATE is blocked. All-no-op returns ALREADY_CONFIGURED; validate returns VALIDATED_NO_IMPORT. Neither requires native exports or generates a ZIP/preview/import after the normal ready-plan gate. These terminals require the normal ready-plan and applicable input/reference/design checks; no readiness override is part of the supported workflow.

Read [native FSM preparation](references/native-fsm-contract.md) and [assisted Task Hook execution](references/task-hook-evaluation.md) before preparation. Business mapping/evaluation follows these agent instructions, using documented public workflow interfaces. No framework-private function calls or task-local loader/auth/REST adapter are introduced. Shared validators perform only their declared common checks; core.data-loader.task-hook dispatches this task’s rules, whose predicates the agent must actually evaluate. A ready Hook plan is not a business-rule pass.

## Resource Read Order

1. [Input validation](ora-resource/ora_input_validation.md)
2. [Reference lookups](ora-resource/ora_reference_lookups.md)
3. [Defaulting](ora-resource/ora_defaulting_rules.md)
4. [Dependency readiness](ora-resource/ora_dependency_readiness.md)
5. [Design enforcement](ora-resource/ora_design_enforcement.md)
6. [Errors and execution gate](ora-resource/ora_error_handling.md)
7. Generated task-local ora_rule_registry.json, through the current owning
   validator's task-plan workflow and task-node execution guide.

Require an unchanged, ready compiled plan and the source tables for every
reachable node before runtime validation or handoff. The planner must produce a normal ready plan; input-only observations do not
certify current business state or authorize a write.

## Execution Ownership and Preconditions

Use the named shared/core skills through their defined workflows or agent
instructions. Never call framework Python functions directly, import their modules,
wrap private helpers or introduce a task-local execution adapter. This task
provides rules and identity; the assisted agent instructions in references/native-fsm-contract.md own business-to-native mapping; core.data-loader owns technical source validation,
immutable-source validation, preview, contextual approval, submission and
reconciliation through its public workflow. Retain the active project/Run Book
and exact task context when that workflow requires them; no duplicate approval
step replaces its authoritative gate.

Template/spec acquisition belongs to shared.setup-export.task-level-export.
Populated setup data requires explicitly authorized scope. Use its own
workflow for authentication and process results; store native ZIPs/logs under
the selected project's exports directory. Tokens stay in the authentication
service's approved private cache outside the repository. Read-only external
operations also require a selected route, target identity and privileges.

Use the owning Apps Common standard-lookup workflow for the declared code and
translation reads and the Profile Options workflow for current naming-mode
metadata. These read contracts were exercised during qualification. Every
runtime operation must still acquire complete current evidence for its selected
identity and context. Reads never authorize an alternate write route. FSM
Import/Export remains the configuration route; no UI dependency is permitted.

## Completion, Recovery and Evidence

Report exact task, status, current node, completed checks, sanitized facts,
blocking items, affected codes/fields, verified effects, owner, next action and
resume context. Distinguish prepared, previewed, accepted, terminal and
independently verified states. ALREADY_CONFIGURED is a preparation policy requiring
complete current-state comparison; native no-op behavior is not certified.

Independent completion must compare requested and preserved parent/code fields
and relevant language state; consumer availability is a separate check after
required sign-out/sign-in. Keep partial successes and errors. On timeout retain
environment, task, process/request identifier, elapsed wait, last status and the
owner's next-check path. Never automatically replay an uncertain submission,
assume package atomicity or infer absence from a failed read. Persist sanitized
results, run references and estimated token usage through project services.

## Validation and Review Gates

Offline manifest/resource/registry checks are distinct from functional tests.
Happy path and isolated target qualification require separate explicit approval.
UI use is limited to separately authorized development qualification. Customer
prompt execution must not open, inspect or depend on a UI.
Bounded authoring qualification observed UI defaults/date checks and native
CREATE, sparse UPDATE and empty Description behavior. Final acceptance is
based on the native receipt, exact saved-state readback and populated FSM
export for the selected operation. Scoped observations do not establish
universal release, language or consumer behavior. Current compatibility and
approval checks remain mandatory.

Required merge reviewers: PFM Pillar Lead or SME, FSCR A-Team/core reviewer and
QA for native operation qualification. Technical source review, design approval,
runtime approval and merge authorization are separate. No task/audit result
authorizes Git push or publication to a document service.

## Customer Prompt Execution Contract

Use FSM Import/Export as the configuration route. The owning Apps Common workflow may perform declared read-only reference/provenance checks. No UI lookup, screenshot, browser session, manual task completion or UI confirmation is a customer runtime prerequisite or fallback. A programmatic evidence gap returns the affected technical blocker.

Before the owning Data Loader previews an artifact, evaluate all applicable task rules: input shape and required fields; exact task/type/code identity; complete current native baseline; customer ownership; CREATE absence or exact-match/no-op reconciliation and UPDATE existence; code and display collisions within the request and saved setup; resulting dates including preserved boundaries; explicit changed versus omitted fields; and preservation of parent, seed, omitted Tag and unrelated state. Report independent issues together and mark dependent checks not assessed. Invalid business input must stop before upload.

Before the final preview and approval, compare the preparation baseline with a fresh programmatic read. A changed requested or preserved value invalidates preparation and requires a new preview through the owner. After approval, use the owner-verified immutable artifact and envelope without refreshing lookups or rerunning rules; any changed context or artifact requires a new owner validation/approval lifecycle. This narrows the race window; FSM provides no qualified conditional-write token here. Do not promise atomic concurrent protection. Exact matching state yields ALREADY_CONFIGURED without export, ZIP or upload only after every relevant field and coverage condition has passed. validate returns VALIDATED_NO_IMPORT; both outcomes require the normal ready-plan and relevant business checks.

The Data Loader owns immutable-archive approval, submission and job reconciliation. Inspect the dataset status value, errors and process log; table headings, request acceptance, absent results and a zero count are not terminal success. After every terminal import result, compare every requested code and preserved field independently, including apparently successful neighbors. Exact readback plus populated FSM export establish saved setup acceptance. Label suffixes, truncation, unexpected defaults or partially applied requests fail exact acceptance even when processing succeeds. Never replay a whole uncertain or mixed-result package; prepare only the reconciled remaining delta through the same workflow.

## Structured results

Return validation_result aligned with schemas/validation-result.schema.json and a skill run aligned with schemas/skill-run.schema.json, with task identity, current/terminal node, evaluated outcomes, per-code changes/defaults/preserved fields, no-ops, blockers, evidence references, verified side effects and one safe next action. Keep owner preflight, preview, approval and envelopes protected and outside business reports. Availability for intended_use_date is separate from saved configuration and uses only the owning billing consumer predicate; never copy Revenue Categories consumer logic.
