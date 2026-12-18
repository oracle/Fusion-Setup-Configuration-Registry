---
skill_id: hcm.learning-management.learning-configurations
name: Learning Configurations Implementation Guidance
description: Routes Learning defaults, background processing and Calendar Templates configuration through their separate business-object workflows.
layer: pillar
pillar: HCM
offering: Learning Management
functional_area: Learning Configurations
functional_area_code: ORA_LEARNING_CONFIGURATIONS
type: orchestration
execution_mode: hybrid
owner_team: HCM learning management pillar team
version: 0.3.6
inputs:
  - implementation_objective
  - project_context
  - learning_configurations_scope
  - learning_configurations_requirements
outputs:
  - functional_area_setup_plan
  - configuration_guidance
  - validation_checkpoints
  - skill_run_record
  - token_usage_record
depends_on:
  - "shared.baseline-assessment.topology-manager.environment-info"
  - core.data-loader
  - core.fusion-api.rest-api-client
  - core.fusion-api.apps-common.profile-options
uses_core:
  - core.project-mgmt.artifact-version-manager
  - core.project-mgmt.artifact-registry-manager
  - core.project-mgmt.project-state-manager
persists_project_state: true
token_usage_tracking:
  enabled: true
  granularity: per_skill_run
  artifact_type: token_usage_record
  default_location: project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md
  estimation_method: chars/4 estimate unless exact tokenizer or API accounting is available
  required_fields:
    - activity_start_time
    - skill_id
    - task
    - trigger
    - artifacts_written
    - files_read
    - estimated_input_tokens
    - estimated_output_tokens
    - estimated_total_tokens
    - estimation_method
    - notes
state_updates:
  - setup_task_sequence
  - design_decisions
  - configuration_blueprints
  - validation_results
  - token_usage_records
workspace_outputs:
  - artifact_type: setup_task_sequence
    default_location: project/{project_id}/artifacts/pillars/hcm/learning-management/learning-configurations/current/
    versioning_policy: major-new-version-minor-confirm-update
  - artifact_type: configuration_blueprint
    default_location: project/{project_id}/artifacts/pillars/hcm/learning-management/learning-configurations/current/
    versioning_policy: major-new-version-minor-confirm-update
  - artifact_type: design_decision
    default_location: project/{project_id}/decisions/
    versioning_policy: append-only
  - artifact_type: validation_result
    default_location: project/{project_id}/artifacts/pillars/hcm/learning-management/learning-configurations/current/
    versioning_policy: major-new-version-minor-confirm-update
  - artifact_type: skill_run
    default_location: project/{project_id}/state/runs/
    versioning_policy: append-only
  - artifact_type: token_usage_record
    default_location: project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md
    versioning_policy: append-only
required_setup_tasks:
  - CUSTOM_CONFIGURE_LEARNING_DEFAULTS
  - CUSTOM_CONFIGURE_BACKGROUND_PROCESSING
applicability:
  industries:
    - All
  countries:
    - All
  fusion_releases:
    - "27.01 or newer"
side_effects:
  - Prepares configuration deltas and sanitized project records; approved task execution updates existing configuration through Data Loader.
required_privileges: []
---

# Learning Configurations

When this skill uses Core workbook parsing or Data Loader, select the
[Learning parser/session adapter](../learning-management-common/references/interactive-import.md#learning-parser-transport).
Retain the task's declared execution route and approval gates.

## FA pod release support

Supported pod release: **27.01 or newer**. Before pod-specific routing, setup
guidance or live work, apply [Learning REST/release support](../learning-management-common/references/pod-release-support.md).
Use the Environment Information skill for `releaseVersion` and `releaseName`;
compare the selected REST resources with the canonical map. Local explanations
and source preparation may continue without a pod lookup, with support unverified.
Release eligibility does not waive this skill's operation, privilege or approval checks.

Route configuration requests to the task that owns the requested settings.
Both tasks use the learningConfigurations business object and update an existing
configuration. They do not create or delete configuration records.

Read [availability and intake](references/availability-and-intake.md) before offering settings. Configure Evaluation fields and the server-owned manager prerequisite evaluation type are omitted from editable templates; all remaining cataloged properties are editable subject to normal value validation.

## Purpose

Coordinate only the selected Learning configuration scope through the declared
owner workflow. Preserve existing values, request-specific readiness blockers,
current target evidence and Core's immutable approval contract.

## Preflight and failure handling

Preflight binds the active project, Run Book task, environment, principal,
selected operation and source to current metadata and privilege evidence before
any side effect. Validate exact field support, allowed values, unchanged inputs,
source paths and destination artifacts. Stop on missing or ambiguous evidence;
do not infer support from catalog presence or a previous successful request.

On failure, retain the stage, failure class, last status, accepted request IDs,
partial successes and next-check path. Never automatically retry a write or
start a replacement job after an uncertain outcome or timeout. Corrected inputs
require a fresh validation and approval preview through the owning workflow.

Redact credentials, tokens, private keys, signed URLs and sensitive person or
business payloads. Persist only sanitized diagnostics and artifact references in
the active project; never copy secrets or customer data into reusable content.

## Request routing: text and workbooks

Choose the requested outcome before offering a template. A workbook is optional;
prose, a table and structured values use the same current-state, difference,
validation, approval, submission and monitoring workflow.

| User intent | Required behavior |
|---|---|
| Show current configuration/settings | Read the selected environment through the shared Core GET route and return the requested settings with readable names. Do not generate a workbook or require update privileges for this read-only outcome. |
| Download templates | Generate the requested freshly populated template(s); do not submit a load. |
| Compare proposed values with current settings | Read current values, resolve labels and lookup names, and report only normalized differences. Do not submit unless requested. |
| Change settings in plain text or a table | Resolve the exact requested settings and values, read current values, prepare only differences, and continue directly to the single Core load approval. Do not require a workbook or ask users to repeat supplied choices. |
| Submit edited template(s) | Analyze returned values automatically and use the same sparse update workflow. |
| Approved load accepted | Automatically poll the original request within the bounded budget and verify saved values after success. |
| Check an existing load's status | Use its original receipt; do not create another load. |

When a label occurs in several sections, use the supplied section or business
context. Ask only for unresolved choices that change the intended result. For
text input, resolve current lookup meanings to codes before invoking the same
sparse validator used by workbook intake. Blank/omitted settings remain unchanged;
already matching values require no load. Read-only queries and comparisons stop
at their requested outcome; update requests proceed through validation and the
one final load approval. Unsupported fields or missing reference evidence remain
specific blockers, regardless of input format.

## Workbook requests

For "I want to update learning configuration" and equivalent general update
requests, follow [workbook intake](references/template-workflow.md): provide a
freshly populated Learning Defaults and Background Processing templates (or only
the requested task template), ask the user to edit Value cells and return either
or both files, then
automatically analyze nonblank returned values against the accessible generation
baseline or fresh current settings, prepare a sparse update, and continue to Data
Loader’s single final approval without asking users to repeat their edits. Preserve
required access/reference checks; a missing provider remains a concrete blocker.
Exact supplied changes
can proceed directly through the owning task without forcing a template.
After approved initiation, automatically monitor the original request and verify
the saved configuration using the [bounded monitoring workflow](../learning-management-common/references/load-monitoring.md).
No additional approval or user status prompt is required.

## Setup Tasks

1. [Configure Learning Defaults](configure-learning-defaults/SKILL.md) (`CUSTOM_CONFIGURE_LEARNING_DEFAULTS`)
2. [Configure Background Processing](configure-background-processing/SKILL.md) (`CUSTOM_CONFIGURE_BACKGROUND_PROCESSING`)

## Scope and routing

Read the selected child and [shared workflow](references/workflow.md).
Use defaults for catalog, learner, conversation, alert and self-service
settings; use processing for concurrency, automatic processing and run-as settings.
Keep the two tasks separate even though they share one configuration record.
A request covering both needs one coordinated delta with both task validations;
never replay a full baseline from either task over the other's fields.

These task skills replace the former planning-only task contracts. Registration
and field support must still be checked in the selected environment. This authoring
change does not establish successful execution on any customer pod. Use the
canonical REST/release map for eligibility and current target evidence for readiness.

Use the implementation router for implementation runs. Reuse the active project;
if absent, use the project service's draft-project convention and offer a rename.
Persist sanitized decision, validation and run records in the declared project
locations and report token usage. Do not retain credentials or customer data in
reusable skills or project artifacts. Keep any necessary private execution input
in the approved local session storage, outside version control and project state.

Read [contract and dependencies](references/sources-and-dependencies.md) and
[decision ownership](references/decision-ownership.md) for scope boundaries.
Only ask for missing business choices that affect the requested change. Technical
identifiers, current values and allowed lookup codes should be resolved through
the selected services rather than repeatedly requested from the user.

## Review

Reviewers: HCM Learning SME/Pillar Lead, core integration reviewer and QA;
security review for execution identity changes. Offline and live acceptance
criteria are maintained under tests. A valid rule plan is not proof of pod access.

For a request covering both tasks, use [coordinated validation](references/coordinated-validation.md) with one existing task binding and approval-bound sibling evidence.

## Dependency ownership and audit names

The HCM dependency audit uses the names in the first column. Resolve them to
the current owners below; legacy names are not additional executable skills.
Only dependencies required by the selected, supported operation apply. Provider
availability alone does not establish a supported Learning operation.

| Audit dependency name | Current owner | Use and boundary |
| --- | --- | --- |
| `core.fusion-api.apps-common.profile-options` | [core.fusion-api.apps-common.profile-options](../../../../core/fusion-api/apps-common/profile-options/SKILL.md) | Profile definitions and values; only when the selected task requires them. |
| `core/fusion-api/ess-job-submitter` | [core.fusion-api.ess-job-submitter](../../../../core/fusion-api/ess-job-submitter/SKILL.md) | Exact declared jobs only, after the owning workflow and approval gates. |
| `hcm.hcm-tool.alert-foundation` | [hcm.hcm-tool.alert-foundation](../../hcm-tool/alert-foundation/SKILL.md) | Legacy audit name; alert setup belongs to Alert Foundation. |
| `hcm.hcm-tool.approval-rules` | [hcm.hcm-tool.approval-rules](../../hcm-tool/approval-rules/SKILL.md) | Legacy audit name; approval rules belong to HCM Tool. |
| `hcm.hcm-tool.approval-task-skill` | [hcm.hcm-tool.approval-task](../../hcm-tool/approval-task/SKILL.md) | Legacy audit name; approval task configuration belongs to HCM Tool. |
| `core/fusion-api/apps-common/references/search-config` | [Learning Common global search handoff](../learning-management-common/manage-applications-core-global-search-configurations.md) | The legacy reference path is absent. Use the existing Common task guidance and its readiness checks; this is not a direct Core API route. |
| `hcm.hcm-tool.hcm-search-views-skill` | Unavailable provider | No matching skill exists in this repository. Search-view setup remains blocked pending its HCM Tool owner; global search configuration is a different capability. |

| `hcm.hcm-tool.alert` | [hcm.hcm-tool.alert-foundation](../../hcm-tool/alert-foundation/SKILL.md) | Legacy audit alias; use the same conditional Alert Foundation owner. |
| `hcm.hcm-tool.approval-rules-skill` | [hcm.hcm-tool.approval-rules](../../hcm-tool/approval-rules/SKILL.md) | Legacy audit alias; selected rule changes retain their owner and approval gates. |

## Calendar Templates

Recognize Calendar Templates, Configure Calendar Event Templates, Learner Invite
Template and Instructor Invite Template, including requests made while working
on catalog defaults. Use [Calendar Templates](references/calendar-templates.md)
for business object **Calendar Templates** (`wlfCalendarEventTemplates`).
This is a separate resource and approval-bound save from learningConfigurations;
never pass its bodies to the singleton sparse-delta validator or workbook.

For “help me with learner calendar templates,” first return the existing learner
rich and plain bodies; a rich-only request returns only rich text. The same
selection applies to instructors. Read-only requests do not require wording or
load approval. Updates PATCH existing records only, never create templates.
