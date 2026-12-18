---
skill_id: hcm.learning-management.learning-assignment
name: Learning Assignment Implementation Guidance
description: Coordinates the two nested Learning Assignment task skills, full lifecycle/audience scope, source-backed validation and explicit unresolved execution contracts.
layer: pillar
pillar: HCM
offering: Learning Management
functional_area: Learning Assignment
functional_area_code: ORA_LEARNING_ASSIGNMENT
type: planning
execution_mode: hybrid
owner_team: HCM learning management pillar team
version: "0.14.3"
inputs:
  - implementation_objective
  - project_context
  - learning_assignment_scope
  - learning_assignment_requirements
outputs:
  - functional_area_setup_plan
  - configuration_guidance
  - validation_checkpoints
  - skill_run_record
  - token_usage_record
depends_on:
  - "shared.baseline-assessment.topology-manager.environment-info"
  - shared.implementation-planning.offering-task-map-builder
  - shared.implementation-planning.task-dependency-resolver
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
    default_location: project/{project_id}/artifacts/pillars/hcm/learning-management/learning-assignment/current/
    versioning_policy: major-new-version-minor-confirm-update
  - artifact_type: configuration_blueprint
    default_location: project/{project_id}/artifacts/pillars/hcm/learning-management/learning-assignment/current/
    versioning_policy: major-new-version-minor-confirm-update
  - artifact_type: design_decision
    default_location: project/{project_id}/decisions/
    versioning_policy: append-only
  - artifact_type: validation_result
    default_location: project/{project_id}/artifacts/pillars/hcm/learning-management/learning-assignment/current/
    versioning_policy: major-new-version-minor-confirm-update
  - artifact_type: skill_run
    default_location: project/{project_id}/state/runs/
    versioning_policy: append-only
  - artifact_type: token_usage_record
    default_location: project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md
    versioning_policy: append-only
required_setup_tasks:
  - CUSTOM_LEARNING_ASSIGNMENT_PROFILES
  - CUSTOM_LEARNING_RECORDS
applicability:
  industries:
    - All
  countries:
    - All
  fusion_releases:
    - "26.10 or newer"
side_effects:
  - Persists sanitized plans and task-run diagnostics; child workflows own any separately approved external operations.
required_privileges: []
---

# Learning Assignment

When this skill uses Core workbook parsing or Data Loader, select the
[Learning parser/session adapter](../learning-management-common/references/interactive-import.md#learning-parser-transport).
Retain the task's declared execution route and approval gates.

## FA pod release support

Supported pod release: **26.10 or newer**. Before pod-specific routing, setup
guidance or live work, apply [Learning REST/release support](../learning-management-common/references/pod-release-support.md).
Use the Environment Information skill for `releaseVersion` and `releaseName`;
compare the selected REST resources with the canonical map. Local explanations
and source preparation may continue without a pod lookup, with support unverified.
Release eligibility does not waive this skill's operation, privilege or approval checks.

## Purpose and delivery boundary

Route Learning Assignment requests through the two nested skills below. This
area is **Partially available** for administrator catalog-assignment creation and operation-specific
preflight under the [delivery contract](../learning-management-common/references/delivery-coverage.md).
A controlled administrator voluntary course assignment to one individual has
verified profile, criterion and learner-assignment readback. Administrator voluntary
Once creation for one direct-report hierarchy is also supported, with five
Active/Created results observed after omitting the generated criterion ID. See
the [direct-report contract](references/direct-reports-contract.md). Administrator voluntary
Once organization-hierarchy creation (`ORA_DEST_ORG`) also has acceptance: one
Active profile and 27 unique Active/Created records reconciled to the server
audience count. See the [organization-hierarchy contract](references/organization-hierarchy-contract.md). The [administrator create matrix](references/administrator-create-contract.md) now
supports required/voluntary, Once/Continuous and courses/learning paths/self-paced
items for the released audience shapes, plus [Event assignments](references/event-create-contract.md)
with Once processing and a specific due date when Required, including [Analysis report criteria](references/analysis-report-qualification.md), existing [Worker assignment filtered lists](references/worker-filtered-list-contract.md), [Learning assignments filtered list](references/learning-filtered-list-contract.md) and [one profile combining Person, FILE, Directs, Org and existing User Groups](references/mixed-audience-contract.md). Existing [User Groups](references/user-group-contract.md) resolve by name/number, show participant counts and retain native group references for Continuous evaluation; empty groups do not establish a nonempty audience; missing groups cannot be created here. These added combinations have source and
regression evidence; historical live acceptance remains limited to the reported
scenarios. Other audiences, actors and lifecycle operations retain their
[pending contracts](references/capability-matrix.md). Learning Records prepares
historical completions, enrollments, maintenance and course renewals through its
[business workflow](learning-records/references/record-workflow.md). Include assignment preparation in the setup journey and route direct
catalog-assignment requests here rather than rejecting the whole area as future
work. The Profiles task has a complete registry with operation/audience release guards. Learning Records has an authored HDL task plan. Each proposed batch requires a qualified administrator baseline, its native template and a match to the current Core capture. Learning Assignment does not select readiness or task-rule waivers. Qualified creates use the unchanged Core preview and its normal approval flow; scoped readiness is not authorization to load.

## Setup Tasks

1. [Learning Assignment Profiles](learning-assignment-profiles/SKILL.md) — CUSTOM_LEARNING_ASSIGNMENT_PROFILES; REST learningAssignmentProfiles; Core Data Loader creation, edits and Active-profile cancellation, plus separate explicit processing guidance. Includes supported direct-report, full organization-hierarchy and person-list file creates with operation-specific guards.
2. [Learning Records](learning-records/SKILL.md) — CUSTOM_LEARNING_RECORDS. Route learner history, activity attempts, Active assignments, maintenance and history-first renewals here.

## Workflow

For catalog-assignment creation, first apply the Profiles child's
[released route policy](references/released-create-compatibility.md), then use its
[guided intake](references/friendly-intake.md). Carry known answers into that
workflow separately for every requested profile; offer current lookup meanings and supported business choices for
selection, and ask only the unresolved conditional questions. Use per-profile
answer state; explicitly confirm concrete values and named profiles before
sharing any business input or default across profiles. Clarify hierarchy
coverage and manager inclusion before the first load preview.
For conversational intake, retain one `AudienceDraft` with every requested type
and entry. Offer Add another / Edit or remove / Done even after a single report
is selected. Require its complete current bindings in connected preparation and
proposal selection; see the [intake guard](references/friendly-intake.md#retain-and-check-the-complete-audience).

Reuse the selected project and exact objective. Read [source evidence](references/sources.md), [coverage and pending items](references/capability-matrix.md), and the selected child. Preserve every requested operation and all supported audience methods; evaluate only applicable shared prerequisites. Reuse Core services and the existing Learning ESS approval policy. Do not treat taxonomy order as a verified cross-task execution sequence. Obtain task dependency planning through the existing shared owners when needed.

## Ownership and persistence

HCM Learning owns this consumer workflow; FSCR Core, HCM Security and HCM Tool retain their provider responsibilities. SME, Core and QA review the declared scope and operation-specific acceptance. Keep the full nine-dependency inventory in capability-matrix.md; a source-site Cleared badge is not proof of a delivered provider or current tenant setup. Persist sanitized design decisions, coverage, failures, run references and token estimates through the manifest services. Never persist rosters, learner identities, payloads, Core preview IDs, credentials or token material.

## Completion

A clean business validator, compiled graph, source observation or accepted load is not completed setup. Child workflows disclose validation, load, processing and readback separately. Unresolved authoring contracts remain blocking and are listed with an owner and next action; continue independent supported planning work.

## Dependency ownership and audit names

The HCM dependency audit uses the names in the first column. Resolve them to
the current owners below; legacy names are not additional executable skills.
Only dependencies required by the selected, supported operation apply. Provider
availability alone does not establish operation-specific execution readiness.

| Audit dependency name | Current owner | Use and boundary |
| --- | --- | --- |
| `core.fusion-api.apps-common.profile-options` | [core.fusion-api.apps-common.profile-options](../../../../core/fusion-api/apps-common/profile-options/SKILL.md) | Profile definitions and values; only when the selected task requires them. |
| `core.fusion-api.apps-common.profile-options.lookup` | [core.fusion-api.apps-common.lookups](../../../../core/fusion-api/apps-common/lookups/SKILL.md) | Legacy audit name; lookups are a sibling of profile-options. |
| `core.fusion-api.apps-common.profile-options.value-sets` | [core.fusion-api.apps-common.value-sets](../../../../core/fusion-api/apps-common/value-sets/SKILL.md) | Legacy audit name; value sets are a sibling of profile-options. |
| `core.fusion-api.apps-common.profile-options.descriptive-flex` | [core.fusion-api.apps-common.descriptive-flexfields](../../../../core/fusion-api/apps-common/descriptive-flexfields/SKILL.md) | Legacy audit name; use the descriptive flexfields owner. |
| `hcm.hcm-tool.hcm-filtered-lists` | Unavailable provider | No matching skill exists in this repository. Creating/editing filtered-list definitions remains blocked pending its HCM Tool owner; consuming existing Worker or Learning lists follows references/worker-filtered-list-contract.md or references/learning-filtered-list-contract.md; do not substitute person lookup, security profiles or a generic REST call. |

## Diagnostic redaction

Redact credentials, access tokens, private keys, signed URLs and sensitive person
or business payloads from diagnostics, previews and durable project records.
Record only sanitized stage, failure class, environment identity, artifact
references, external request IDs and recommended next action. Preserve partial
successes without copying learner data into repository artifacts.
