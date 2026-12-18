---
skill_id: "hcm.talent-review-setup.talent-review-common.manage-descriptive-flexfields"
name: "Manage Descriptive Flexfields Setup Task Guidance"
description: "Routes Talent Review meeting and template DFF segment specifications to Apps Common Descriptive Flexfields for design, package preparation, validation, approved import, and deployment."
layer: "pillar"
pillar: "HCM"
offering: "Talent Review Setup"
functional_area: "Talent Review Common"
functional_area_code: "ORA_TALENT_REVIEW_COMMON"
task_code: "FND_MANAGE_DESCRIPTIVE_FLEXFIELDS"
task_name: "Manage Descriptive Flexfields"
parent_skill_id: "hcm.talent-review-setup.talent-review-common"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "orchestration"
execution_mode: "hybrid"
owner_team: "HCM talent review setup pillar team"
version: "0.3.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "fusion_environment_context"
  - "requested_operation"
  - "dff_segment_or_context_specification"
  - "execution_options"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "resolved_dff_blueprint"
  - "validation_result"
  - "execution_result"
  - "diagnostics"
  - "audit_summary"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "core.fusion-api.apps-common.descriptive-flexfields"
uses_core:
  - "core.fusion-api.apps-common.descriptive-flexfields"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/talent-review-setup/talent-review-common/manage-descriptive-flexfields/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/talent-review-setup/talent-review-common/manage-descriptive-flexfields/current/"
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
  - "Delegates target reads, task export, candidate preparation, approved FSM import, and separately approved deployment to Apps Common Descriptive Flexfields and its declared providers."
  - "Persists safe returned blueprints, validation results, execution references, and skill-run/token-usage records in the selected project."
required_privileges:
  - "Privileges required by the common DFF provider for the selected target, setup export, value-set reads, import, and deployment."
---

# Manage Descriptive Flexfields Setup Task Guidance

## Purpose

Accept Talent Review DFF segment requirements and act as a thin caller of
`core.fusion-api.apps-common.descriptive-flexfields`. Talent Review supplies
the business-object mapping, task context, project persistence, and functional
verification context. The common provider owns the DFF design and execution
workflow, including agent-assisted candidate package preparation.

## Setup Task Skill Contract

- task_code: `FND_MANAGE_DESCRIPTIVE_FLEXFIELDS`
- task_name: `Manage Descriptive Flexfields`
- parent_skill_id: `hcm.talent-review-setup.talent-review-common`
- pillar: `HCM`
- offering: `Talent Review Setup`
- functional_area: `Talent Review Common`
- functional_area_code: `ORA_TALENT_REVIEW_COMMON`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when a user asks to inspect or configure Talent Review meeting or
template DFFs, including creating a segment from supplied field details. Read
[dependency routing](../../dependent-setup-routing.md) before selecting an
operation; taxonomy membership alone does not require this dependency.

## Talent Review DFF Targets

| Exact flexfield code | Business scope | Functional verification context |
| --- | --- | --- |
| `HRR_MEETINGS` | Talent Review meeting fields | Meeting information in Talent Review meeting configuration |
| `HRR_DASHBOARD_TMPLS_B` | Talent Review template fields | Talent Review template configuration |

Use an explicitly supplied code unchanged. When the user identifies meeting or
template fields unambiguously, use the corresponding mapping above. Ask which
object is intended only when neither the code nor business scope resolves it.
Handle requests for both objects separately. This mapping selects the requested
DFF; the common provider must still verify its exact target identity and
application ID from the selected environment's authoritative export/metadata.

## Setup Task Metadata

- Task name: `Manage Descriptive Flexfields`
- Task code: `FND_MANAGE_DESCRIPTIVE_FLEXFIELDS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## Provider Delegation Workflow

Read and invoke the [common DFF skill](../../../../../core/fusion-api/apps-common/descriptive-flexfields/SKILL.md),
including its **Segment and Context Design** workflow, before processing a
segment create or update. Use its linked defaulting and validation references;
do not copy their rules into this skill.

### Preflight

Before any target lookup, package preparation, import, or deployment, require
and follow the common provider's preflight checks for the selected environment,
authenticated identity, required privileges, requested operation, exact DFF and
application identity, catalog eligibility, and safe artifact destinations.
Confirm the project context and preserve preview-only versus live execution
intent in the handoff. Resolve target identities only through the provider's
declared workflow; do not add independent lookup or execution routes.

Stop at the relevant provider gate when a prerequisite is missing, ambiguous,
unverified, or unsupported. Return the failed check and safe next action;
do not bypass validation or infer approval. Data Loader owns import approval,
and the common provider owns its separate deployment approval.

### Redaction

Never print or persist credentials, client secrets, access or refresh tokens,
authorization headers, cookies, or token-cache contents in chat, logs, reports,
or project artifacts. Redact sensitive setup payload values from diagnostics
and relay only sanitized failure summaries, safe endpoint paths, approved
artifact references, and external process or job identifiers when available.
Follow the common provider's artifact-handling rules for setup content; do not
copy raw sensitive payloads into this skill or its diagnostic records.

### Request Handoff

Pass the following to the common provider, retaining supplied values and the
original business request:

| Provider input/context | Talent Review handoff |
| --- | --- |
| `fusion_environment_context` | Selected target environment; let the provider apply its identity, access, and authentication checks. |
| `dff_task_context` | `FND_MANAGE_DESCRIPTIVE_FLEXFIELDS`, `Manage Descriptive Flexfields`, offering `Talent Review Setup`, functional area `Talent Review Common` / `ORA_TALENT_REVIEW_COMMON`, selected DFF code, and the positive task sequence resolved by the active project workflow. The provider rechecks catalog eligibility and execution context. |
| Requested operation | Explicit business intent, such as create a global segment or update an identified context-sensitive segment. Preserve preview-only versus live execution intent and any requested monitoring. |
| `dff_segment_or_context_specification` | Segment scope and supplied context, name, code, API name, data type, table column, value set, prompts, display type, sequence, and any other requested properties. Forward partial specifications as partial; common defaulting and validation determine what remains missing. |
| `candidate_fsm_zip` | Supplied archive reference when present. A user describing a new segment need not supply a prebuilt ZIP. |
| `flexfield_deployment_context` | Selected DFF and any supplied deployment settings; authoritative application identity must be resolved by the provider rather than inferred locally. |
| `execution_options` and project context | Selected project, execution intent, safe artifact destinations, and existing relevant evidence/receipts. Preserve the common provider's approval boundaries. |

For a creation request, delegate the complete common workflow: obtain the native
task-scoped baseline through the shared exporter, resolve the design and value
set, present the blueprint, prepare the candidate through the common skill's
agent-assisted workflow, validate it, and route approved import through Data
Loader. After successful import, use the common deployment workflow with its
separate approval. A preview-only request stops before submission.

Do not classify creation as unsupported merely because no ZIP was supplied or
no dedicated builder script exists. The common workflow derives the native
package structure from the actual task export. If that run cannot establish
the required structure, identity, or other prerequisite, return its specific
blocker and evidence; do not invent package members or bypass validation.

### Ownership and Result Handling

The common provider owns defaulting, reference resolution, column/sequence
checks, native package preparation, validation, and its export/import/deployment
handoffs. This Talent Review skill does not implement a ZIP builder, duplicate
those rules, invoke Data Loader directly, or introduce a separate REST/browser
route. The catalog flags above do not authorize an alternate execution route.

Present the common provider's supplied/defaulted/pending blueprint values and
relay its missing-input questions. Preserve explicit user values until the
provider reports a correction requiring user input. Return its validation
findings without relaxing failed checks. Let Data Loader own import approval;
do not add a duplicate approval or treat blueprint review as import approval.

Return import, deployment, and functional verification as separate outcomes.
Preserve requested completion monitoring through the common workflow; do not
report segment creation as successful solely because an upload or import was
accepted. Use the declared provider status route to establish completion.

Persist safe returned blueprints, validation results, execution/audit references,
and unresolved issues through this skill's declared project outputs. Register
artifacts, record the run, and append token usage using the existing project
services. Keep raw sensitive setup content, credentials, and tokens out of
project artifacts and tracked repository files; follow the selected provider's
artifact-handling rules.

## Talent Review Verification and Failure Handling

After successful import and deployment, verify the requested field in the
meeting or template configuration identified above, including its prompt,
display behavior, validation, and value persistence when applicable. Execute
only a verification route declared by the active workflow; otherwise report
functional verification pending and identify the relevant page for user review.

Propagate the common provider's classified failures, stage, safe diagnostics,
artifact references, external process/job IDs, and recommended next action.
Do not independently retry an uncertain import or deployment. On timeout,
retain the last status and elapsed wait and return the provider's status-check
path. Missing or ambiguous input returns `input_validation`; unavailable or
unsupported provider capabilities follow the dependency-routing blocker.

## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`
- `fusion_environment_context`
- `requested_operation`
- `dff_segment_or_context_specification`
- `execution_options`

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `resolved_dff_blueprint`
- `validation_result`
- `execution_result`
- `diagnostics`
- `audit_summary`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the parent functional-area skill `hcm.talent-review-setup.talent-review-common` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
