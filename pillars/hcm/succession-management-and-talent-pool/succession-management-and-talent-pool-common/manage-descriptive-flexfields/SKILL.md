---
skill_id: "hcm.succession-management-and-talent-pool.succession-management-and-talent-pool-common.manage-descriptive-flexfields"
name: "Manage Descriptive Flexfields Setup Task Guidance"
description: "Routes Talent Pool and Succession DFF segment specifications to Apps Common Descriptive Flexfields for design, package preparation, validation, approved import, and deployment."
layer: "pillar"
pillar: "HCM"
offering: "Succession Management and Talent Pool"
functional_area: "Succession Management and Talent Pool Common"
functional_area_code: "ORA_SUCCESSION_MANAGEMENT_COMMON"
task_code: "FND_MANAGE_DESCRIPTIVE_FLEXFIELDS"
task_name: "Manage Descriptive Flexfields"
parent_skill_id: "hcm.succession-management-and-talent-pool.succession-management-and-talent-pool-common"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "orchestration"
execution_mode: "hybrid"
owner_team: "HCM succession management and talent pool pillar team"
version: "0.2.1"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/succession-management-and-talent-pool/succession-management-and-talent-pool-common/manage-descriptive-flexfields/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/succession-management-and-talent-pool/succession-management-and-talent-pool-common/manage-descriptive-flexfields/current/"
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

Accept Talent Pool and Succession DFF segment requirements and act as a thin
caller of `core.fusion-api.apps-common.descriptive-flexfields`. This skill
supplies the business-object mapping, task context, project persistence, and
functional verification context. The common provider owns the DFF design and
execution workflow, including candidate package preparation against the native
task export.

## Setup Task Skill Contract

- task_code: `FND_MANAGE_DESCRIPTIVE_FLEXFIELDS`
- task_name: `Manage Descriptive Flexfields`
- parent_skill_id: `hcm.succession-management-and-talent-pool.succession-management-and-talent-pool-common`
- pillar: `HCM`
- offering: `Succession Management and Talent Pool`
- functional_area: `Succession Management and Talent Pool Common`
- functional_area_code: `ORA_SUCCESSION_MANAGEMENT_COMMON`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when a user asks to inspect or configure Talent Pool details,
Talent Pool member details, Succession plans, or candidate DFFs, including
creating a segment from supplied field details. Select this dependency when
the request names it or a consuming requirement needs it; its presence in the
offering taxonomy alone does not make DFF configuration mandatory.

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

Use an explicitly supplied flexfield code unchanged. When the business scope
unambiguously identifies one of the entities below, use its mapped code. Ask
which object is intended only when neither code nor business scope resolves
it; report conflicting inputs rather than silently switching objects. Handle
requests for multiple DFFs separately. The common provider must still verify
the exact target identity and application ID from the selected environment's
authoritative export/metadata.

### Request Handoff

Pass the following to the common provider, retaining supplied values and the
original business request:

| Provider input/context | Succession and Talent Pool handoff |
| --- | --- |
| `fusion_environment_context` | Selected target environment; let the provider apply its identity, access, and authentication checks. |
| `dff_task_context` | `FND_MANAGE_DESCRIPTIVE_FLEXFIELDS`, `Manage Descriptive Flexfields`, offering `Succession Management and Talent Pool`, functional area `Succession Management and Talent Pool Common` / `ORA_SUCCESSION_MANAGEMENT_COMMON`, selected DFF code, and the positive task sequence resolved by the active project workflow. The provider rechecks catalog eligibility and execution context. |
| Requested operation | Explicit business intent, such as create a global segment or update an identified context-sensitive segment. Preserve preview-only versus live execution intent and any requested monitoring. |
| `dff_segment_or_context_specification` | Segment scope and supplied context, name, code, API name, data type, table column, value set, prompts, display type, sequence, and any other requested properties. Forward partial specifications as partial; common defaulting and validation determine what remains missing. |
| `candidate_fsm_zip` | Supplied archive reference when present. A user describing a new segment need not supply a prebuilt ZIP. |
| `flexfield_deployment_context` | Selected DFF and any supplied deployment settings; authoritative application identity must be resolved by the provider rather than inferred locally. |
| `execution_options` and project context | Selected project, execution intent, safe artifact destinations, and existing relevant evidence/receipts. Preserve the common provider's approval boundaries. |

For a creation request, delegate the complete common workflow: obtain the native
task-scoped baseline through the shared exporter, resolve the design and value
set, present the blueprint, prepare the candidate against the native package
contract, validate it, and route approved import through Data Loader. After
successful import, use the common deployment workflow with its separate
approval. A preview-only request stops before submission.

Do not classify creation as unsupported merely because no ZIP was supplied or
no dedicated builder script exists. Derive the candidate's native structure
through the common provider from the actual task export. If that run cannot
establish the required structure, identity, or other prerequisite, return its
specific blocker and evidence; do not invent package members or bypass
validation.

### Ownership and Result Handling

The common provider owns defaulting, reference resolution, column/sequence
checks, native package preparation, validation, and its export/import/deployment
handoffs. This pillar skill does not implement a ZIP builder, duplicate those
rules, invoke Data Loader directly, or introduce a separate REST/browser route.
The catalog flags above do not authorize an alternate execution route.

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

## Succession Descriptive Flexfields

Use this task to define company-specific segments for the succession entities documented in Oracle's [Descriptive Flexfields for Succession Management](https://docs.oracle.com/en/cloud/saas/talent-management/fahsm/descriptive-flexfields-for-succession-management.html):

| Flexfield | Information to design and verify |
|---|---|
| `HRM_PLANS` | Succession plan details displayed in the **Plan Info** section. |
| `HRM_PLAN_CANDIDATES` | Candidate details displayed in the **Candidates** section. |

Capture each requested attribute, its validation and display properties, and its intended page section before changing the flexfield. After setup, verify that the relevant plan or candidate page presents the intended fields and validation. The guide identifies these two flexfields but does not prescribe segment names, value sets, or deployment steps; resolve those from the approved design and applicable flexfield guidance.

## Talent Pool Descriptive Flexfields

The supplied Oracle guide **Implement talent pools for Redwood** (`G58510-01`,
2026), section **Descriptive flexfields for talent pools**, identifies these
entities. Oracle's public [Descriptive Flexfields for Talent Pools](https://docs.oracle.com/en/cloud/saas/talent-management/fatrs/descriptive-flexfields-for-talent-pools.html)
also documents the mapping.

| Flexfield | Information to design and verify |
|---|---|
| `HRT_POOLS_B` | Talent pool details displayed in the **Pool Info** section. |
| `HRT_POOL_MEMBERS` | Member details displayed in the **Members** section. |

Select the entity from the requested business attribute: pool-wide information
belongs to the pool DFF and per-member information to the member DFF. If the
intended entity is unclear, resolve it before package preparation. Preserve the
succession DFF mappings above for succession requirements.

The guide identifies entities and page sections; it does not prescribe segment
names, context codes, value sets, table columns, or application IDs. Resolve
these through the reviewed design and the common DFF service using the exact
task-scoped export/metadata. Do not substitute succession identifiers or create
example segments automatically.

## Preflight and Functional Verification Checkpoints

1. Confirm the intended DFF, target environment, task identity, required
   implementation privileges, and whether the change concerns global segments,
   a context, or context-sensitive segments.
2. Return the common service's resolved blueprint for review, including supplied,
   derived, and pending values. Apply its requirements for segment names/codes,
   API identifiers, table columns, prompts, display types, sequence, context,
   and value sets. Do not duplicate or relax those rules here.
3. Stop on unresolved identifiers, incompatible fields/value sets, unavailable
   columns, ambiguous updates, or package-contract failures. Return redacted
   diagnostics and the required correction through the project workflow.
4. After successful approved import and deployment, verify the requested fields
   in **Pool Info** or **Members** for Talent Pool changes, or **Plan Info** or
   **Candidates** for Succession changes, as applicable. Check context visibility,
   prompts, display order, required/read-only behavior, allowed values, and
   persistence after saving and reopening. Use an approved test record and the
   active workflow's declared verification route; otherwise report functional
   verification pending and identify the relevant page for user review.

Persist the returned blueprint, validation results, deployment/status evidence,
and remaining verification issues through this task's declared workspace outputs.
Delegate failures, retries, and timeouts to the common service's policies; do not
retry imports or deployment requests independently.

## Failure Handling

Propagate the common provider's classified failures, stage, safe diagnostics,
artifact references, external process/job IDs, and recommended next action.
On timeout, retain the environment, operation, task code, process/job ID, last
status, elapsed wait, and provider status-check path. For a failed process,
return the provider's available safe ProcessLog/status evidence. Preserve partial
successes with an errors array and a failed outcome; do not resubmit an uncertain
import or deployment or attempt rollback independently.

Missing or ambiguous input returns `input_validation`. If the common provider
is absent, disabled, ambiguous, or excludes the requested operation, return
`PROVIDER_SKILL_UNAVAILABLE` with failure class `catalog_or_metadata_mismatch`,
the task, operation, scope limitation, and next owner action. Persist the gap
under the active project. Do not substitute direct REST, a browser, a loader,
or another product's DFF route.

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

Use the parent functional-area skill `hcm.succession-management-and-talent-pool.succession-management-and-talent-pool-common` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
