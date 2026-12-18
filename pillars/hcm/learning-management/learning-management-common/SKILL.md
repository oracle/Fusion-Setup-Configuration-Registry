---
skill_id: "hcm.learning-management.learning-management-common"
name: "Learning Management Common Implementation Guidance"
description: "Explain, plan and validate Oracle Learning Common setup: profile choices, lookups, value sets, DFFs, search and audit. Use the packaged decision guidance and public Oracle documentation for setup questions; route tenant inspection and approved changes through the selected core or shared provider."
layer: "pillar"
pillar: "HCM"
offering: "Learning Management"
functional_area: "Learning Management Common"
functional_area_code: "ORA_LEARNING_MANAGEMENT_COMMON"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM learning management pillar team"
version: "0.3.4"
inputs:
  - "implementation_objective"
  - "project_context"
  - "target_bound_pod_release_evidence"
  - "learning_management_common_scope"
  - "learning_management_common_requirements"
  - "source_documents_and_business_decisions"
  - "verified_baseline_and_provider_readiness_when_available"
  - "foundation_setup_inputs"
  - "current_configuration_evidence"
  - "learning_setup_capabilities_in_scope"
outputs:
  - "learning_delivery_map"
  - "pod_release_assessment"
  - "functional_area_setup_plan"
  - "configuration_guidance"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
  - "workforce_readiness_summary"
  - "learning_common_proposal"
  - "foundation_configuration_proposal"
  - "setup_capability_assessment"
  - "learning_setup_inventory"
  - "security_decision_handoff"
depends_on:
  - "shared.baseline-assessment.topology-manager.environment-info"
  - "shared.implementation-planning.offering-task-map-builder"
  - "shared.implementation-planning.task-dependency-resolver"
  - "shared.setup-export.functional-area-export"
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "shared.best-practices.security-role-guidance"
uses_core:
  - "core.auth.fusion-oauth-authentication"
  - "core.fusion-api.rest-api-client"
  - "core.project-mgmt.artifact-version-manager"
  - "core.project-mgmt.artifact-registry-manager"
  - "core.project-mgmt.project-state-manager"
  - "core.diagnostics.role-access-check"
  - "core.data-loader"
  - "core.fusion-api.apps-common"
  - "core.fusion-api.apps-common.profile-options"
  - "core.fusion-api.apps-common.lookups"
  - "core.fusion-api.apps-common.value-sets"
  - "core.fusion-api.apps-common.descriptive-flexfields"
  - "core.fusion-api.audit-setup"
  - "core.fusion-api.ess-job-submitter"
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
  - "design_decisions"
  - "configuration_blueprints"
  - "validation_results"
  - "reports"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "report"
    default_location: "project/{project_id}/artifacts/pillars/hcm/learning-management/learning-management-common/current/learning-setup-inventory.json"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "report"
    default_location: "project/{project_id}/artifacts/pillars/hcm/learning-management/learning-management-common/current/learning-setup-inventory.md"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "setup_task_sequence"
    default_location: "project/{project_id}/artifacts/pillars/hcm/learning-management/learning-management-common/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/hcm/learning-management/learning-management-common/current/foundation-configuration-proposal.json"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/learning-management/learning-management-common/current/foundation-validation.json"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "FND_MANAGE_PROFILE_OPTIONS"
  - "FND_MANAGE_ADMINISTRATOR_PROFILE_VALUES"
  - "FND_MANAGE_COMMON_LOOKUPS"
  - "FND_MANAGE_VALUE_SETS"
  - "FND_MANAGE_DESCRIPTIVE_FLEXFIELDS"
  - "ORA_FND_GLOBAL_SEARCH_CONFIGURATIONS"
  - "ORA_FND_SUGGESTION_GROUPS"
  - "ORA_FND_MANAGE_INDEX_CONFIGURATION"
  - "FND_MANAGE_AUDIT_POLICIES"
  - "ORA_GMS_MANAGE_AUDIT_TYPES"
applicability:
  industries:
    - "All"
  countries:
    - "All"
  fusion_releases:
    - "26.10 or newer"
side_effects:
  - "When selected by an exact-approved SPL or CAP native-file workflow, transfers an attachment using Core OAuth and origin-bound whole-file or chunk transport, verifies its bytes, and creates no learning item, criterion or membership."
  - "Writes sanitized plans, decisions, validation results and run records in the active implementation project."
  - "External reads, exports, imports, deployments and writes occur only through a separately selected provider workflow and its gates."
required_privileges:
  - "None for offline planning; exact environment and operation privileges must pass the selected provider's preflight before external access."
---

# Learning Management Common Implementation Guidance

When this skill uses Core workbook parsing or Data Loader, select the
[Learning parser/session adapter](references/interactive-import.md#learning-parser-transport).
Retain the task's declared execution route and approval gates.

## FA pod release support

Supported pod release: **26.10 or newer**. Before pod-specific routing, setup
guidance or live work, apply [Learning REST/release support](references/pod-release-support.md).
Use the Environment Information skill for `releaseVersion` and `releaseName`;
compare the selected REST resources with the canonical map. Local explanations
and source preparation may continue without a pod lookup, with support unverified.
Release eligibility does not waive this skill's operation, privilege or approval checks.

Apply [combined setup and ESS approval](references/ess-follow-up-approval.md) to this skill’s declared one-time follow-ups. Include exact jobs in the final preview and continue automatically under that approval; honor setup-only and stop requests.

## Transport and pre-import checks

For Learning environment prevalidation and task registration checks, first read
[Data Loader registration discovery](references/data-loader-registration-discovery.md).
Resolve each required business object through Core's targeted finder instead of
requiring full-catalog enumeration. Preserve exact discriminator, schema and
operation checks; this rule does not select a load or metadata-regeneration step.

Read [Learning transport recovery and import checks](references/transport-and-import-checks.md) before
login, live lookup or import preparation, including direct invocation.
Do not export solely for duplicate detection. Optional duplicate hints
are bounded and nonblocking; required identity and create-only guards
retain their task contracts. Use the same guidance for proxy recovery
and evidence-based post-import outcome reporting. After an accepted load, follow
[automatic Data Loader monitoring](references/data-loader-monitoring.md):
check every 30 seconds, announce how to stop, and require no extra status prompt.

## Learning-specific runtime adapters

The following adapters belong to Common and do not change shared Core services:

- `scripts/attachment_upload.py` implements the SPL deferred transfer selected
  by [large-file routing](../learning-catalog/manage-self-paced-learning/references/deferred-upload.md).
  Above 20,000,000 bytes, prepare an immutable plan, obtain exact transfer
  approval and send each write once. SPL selects `server_acknowledgement`:
  accepted upload/reassembly completes the transfer without a verification
  download. Retain local source length/SHA256 and the complete accepted journal.
  Core owns login, token caching and origin-bound transport. Retain existing
  receipt labels for recovery. `--dry-run` prepares only; `--verify-only` is GET
  recovery for retained verification plans without upload replay.
  `--reconcile-upload` derives a new completion receipt locally from an exact
  accepted journal blocked only on download. The 2 GB local guard is not a certified limit.
  CAP native files also reuse this transport for bounded ASCII CSVs, with exact
  transfer approval, returned geometry, independent byte verification and separate
  attachment-link approval. Transfer alone creates no criterion or membership.
- `scripts/learning_data_loader.py` composes Core's unchanged interactive session
  through its existing factory and transport callbacks. Learning callbacks add
  closed-connection classification around Core reads, upload and initiation;
  they preserve the failed stage and uncertain outcome without retrying or
  replacing any public Core function. Learning workbook/load consumers select
  private Core providers with the [independent parser transport](references/interactive-import.md#learning-parser-transport).
  Core retains input capture, parsing rules, Task Hook, approval and submission.
  Follow the [Core compatibility boundary](references/interactive-import.md#core-reuse-and-learning-compatibility)
  when an installed Core capability is missing; keep Core source unchanged.
- `scripts/learning_ess_recent.py` exposes `recent_requests(core, props, token,
  job_definition=..., since_minutes=60)` for the selected ESS preflight. Core
  builds and sends the read. Common accepts `items: null` only with integer
  `count: 0`; malformed or incomplete results remain unknown and block dependent
  submissions. A recent lookup is not proof that an automatic job cannot exist.

After accepted imports, Common selects the separate monitoring step described
above. The Learning-specific automatic-monitoring policy and combined ESS
approval override live under Learning Management, not in Core skill guidance.

## Purpose

Own Learning-specific decisions for shared application foundations, not new
transport, authentication or permission-assignment implementations. This is an
assisted functional-area skill, not a claim that every listed task has an
end-to-end live execution contract.

The `references/` and `scripts/` folders also contain offering-wide Learning
contracts and local helpers used by Catalog, Resources and Audience. Their
placement here does not transfer task ownership or bypass a child's workflow.

## When to Use

Use this functional-area skill for questions about Learning Common setup or profile choices, as well as scoped planning, baseline export, import sequencing and validation.

For implementation work, enter through the repository implementation router and
reuse the selected project. Select the response mode below before loading execution detail.

## Start With the User's Question

For “what learning profile options need configuration?” or “how do I set up
Learning Common?”, first read [setup guidance](references/setup-guidance.md)
and the relevant task file. Answer with applicable decisions, recommended
starting points, prerequisites, navigation and a validation outcome. Do not
replace that guidance with a flat list of codes or a documentation summary.

| Intent | Read and do |
| --- | --- |
| Explain what to configure | Read [setup guidance](references/setup-guidance.md); for profiles also read [administrator values](manage-administrator-profile-values.md). Give guidance without requiring a pod, login, project creation or a live baseline. Mark recommendations as provisional where tenant evidence matters. |
| Inspect what is configured or missing | Follow [workflow](references/workflow.md) and [setup inventory](references/setup-inventory.md), selecting the declared provider and its read prerequisites. Unread values remain Not validated. |
| Prepare or apply a change | Follow the task, resource plan and provider workflow. Use the exact current-to-proposed preview and existing approval gates. |

Use [public sources and scope](references/taxonomy-and-sources.md) to verify
product behavior and release-sensitive details. Packaged recommendations are
implementation advice, not Oracle defaults or evidence of current tenant state.
Customer-facing citations must point to public Oracle documentation. Do not
require a customer to retrieve unavailable authoring material.

## Catalog Metadata

- Pillar: `HCM`
- Offering: `Learning Management` (`ORA_LEARNING_MANAGEMENT`)
- Functional area / Setup Object: `Learning Management Common` (`ORA_LEARNING_MANAGEMENT_COMMON`)

## Setup Tasks

1. [Manage Profile Options](manage-profile-options.md) (`FND_MANAGE_PROFILE_OPTIONS`)
2. [Manage Administrator Profile Values](manage-administrator-profile-values.md) (`FND_MANAGE_ADMINISTRATOR_PROFILE_VALUES`)
3. [Manage Common Lookups](manage-common-lookups.md) (`FND_MANAGE_COMMON_LOOKUPS`)
4. [Manage Value Sets](manage-value-sets.md) (`FND_MANAGE_VALUE_SETS`)
5. [Manage Descriptive Flexfields](manage-descriptive-flexfields.md) (`FND_MANAGE_DESCRIPTIVE_FLEXFIELDS`)
6. [Manage Applications Core Global Search Configurations](manage-applications-core-global-search-configurations.md) (`ORA_FND_GLOBAL_SEARCH_CONFIGURATIONS`)
7. [Manage Applications Core Global Search Suggestion Groups](manage-applications-core-global-search-suggestion-groups.md) (`ORA_FND_SUGGESTION_GROUPS`)
8. [Manage Search Indexes](manage-search-indexes.md) (`ORA_FND_MANAGE_INDEX_CONFIGURATION`)
9. [Manage Audit Policies](manage-audit-policies.md) (`FND_MANAGE_AUDIT_POLICIES`)
10. [Manage Audit Types](manage-audit-types.md) (`ORA_GMS_MANAGE_AUDIT_TYPES`)

## Inputs

- `implementation_objective`
- `project_context`
- `learning_management_common_scope`
- `learning_management_common_requirements`
- Relevant business decisions or supported source files, and verified baseline
  evidence when available; files are not approval or proof of tenant state.

## Outputs

- `functional_area_setup_plan`
- `configuration_guidance`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`
- `learning_common_proposal`: versioned, sanitized JSON current-to-proposed rows.
- `learning_setup_inventory`: item-by-item requirements, configured state,
  confirmed gaps and unverified items in JSON and a readable report, delivered
  before change proposals for tenant-specific setup/review assessments; not
  required for a general setup explanation.
- `security_decision_handoff`: persona/action/data-scope decisions, unresolved
  questions and acceptance cases, not a role-assignment payload.

## Read Order and Ownership

1. For a broad setup request, read [offering-wide intake and response](references/setup-capability-handoffs.md#offering-wide-intake-and-response),
   and use its concise delivery-filtered Learning journey with Learning
   Resources as the recommended starting point. Use the complete functional-area map and C1–C8 assessment
   internally to identify applicable foundations and handoffs for the selected
   available step. Introduce supporting tasks when relevant; leave child-task
   detail for that step or an explicit request. Common owns its foundations and
   hands other work back to the offering's selected child. For a specific
   Common request, select the corresponding task above without expanding scope.
2. Read [Common workflow](references/workflow.md) for intake, provider selection,
   proposal JSON, approval, reconciliation and project compatibility. Detailed
   profile/lookup review buckets and source conflicts live in their task files.
   Apply its [validation and confirmation summary](references/workflow.md#implementer-facing-validation-and-confirmation)
   for accepted inputs, actionable gaps and provider-resolved operation counts.
   For a tenant-specific setup/review assessment or a requested configured/missing list, read
   [setup inventory](references/setup-inventory.md) and deliver the selected
   assessment's inventory before proposing changes. The opening journey does
   not require completing the full offering assessment first. A partial
   assessment still lists unverified areas;
   counts or a change-only table do not replace the item-by-item report.
   Before asking whether Global Human Resources is implemented, use the
   read-only [workforce readiness](references/workforce-readiness.md) contract.
   Report only aggregate active-worker counts and preserve unverified access as
   an evidence gap. This check does not make Global HR a Learning runtime
   dependency or authorize worker creation.
3. Read only the selected task's Markdown guidance. For access design also read
   [security decisions](references/security-decisions.md); HCM Security Profile,
   HCM Data Role, HCM Tool and CAP retain separate ownership.
   For DFF verification, use the task's [export and evidence contract](references/dff-verification.md);
   preparing an export and assessing its returned data are separate stages.
4. Before task-node validation, read the
   [execution guide](references/task-node-execution.md),
   run the [Learning rule reader](scripts/rule_execution_plan.py) for the exact task, and load only its rows/source anchors
   from [ora-resource](ora-resource/ora_input_validation.md). Incomplete contracts
   remain incomplete; this documentation move does not bypass their gates.
5. Read the selected provider SKILL.md and required references before external
   steps. Core owns service versions, clients and execution mechanics.

## Dependencies and Design Pattern

Use the [dependency and provider map](references/dependencies.md) to select
the shared services, task provider and conditional business prerequisites.
Select providers from Learning’s own task scope and operation contracts.
Structural examples from another offering are not Learning prerequisites.

The numbered task list is catalog order, not an approved execution sequence.
Resolve dependencies through the [Learning rule reader](scripts/rule_execution_plan.py); legacy graph nodes
do not establish prerequisites for this functional area. Missing execution
contracts remain explicit and are not made executable by regeneration.

## Common Taxonomy and Related Setup

The ten task files above retain their generated identities and flags. The
[complete taxonomy](references/taxonomy-and-sources.md) also includes Data Load
and Migration, Background Process, and Visual Builder/Redwood Extension
foundations; their [non-FSM handoffs](references/setup-capability-handoffs.md#non-fsm-foundation-handoffs)
do not create additional FSM task codes.

Search task files preserve the blank-business-object guard. Audit Types
retains its catalog-owner clarification requirement. Profile enablement does
not complete integration, extension, security, template or process setup.

`foundation_configuration_proposal` is the compatibility name for
`learning_common_proposal`. Return `setup_capability_assessment` to the offering
parent with selected routes, readiness, missing decisions and next actions.
Read the workflow's [existing-project compatibility rules](references/workflow.md#existing-project-compatibility-and-completion)
before creating a new version; do not delete prior offering-level artifacts.

## Completion verification

Verify the selected task through its declared provider and retained target evidence.
Report unresolved scope and per-operation outcomes. Keep Learning Audience and
Catalog Administration Profiles contracts unchanged; hand off only when requested.

Learning uses [local runtime support](references/local-runtime-support.md) for
private workbook staging, OS adapters and exact Core provider selection.
