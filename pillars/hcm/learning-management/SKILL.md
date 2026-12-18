---
skill_id: "hcm.learning-management"
name: "Learning Management"
description: "Scope Oracle Learning implementation work and route setup to Learning Management Common and the owning functional-area skills. Keeps offering-level decisions and work-product references; detailed setup guidance lives in the selected child."
layer: "pillar"
pillar: "HCM"
offering: "Learning Management"
type: "orchestration"
execution_mode: "assisted"
owner_team: "HCM Learning Management pillar team"
version: "0.4.5"
inputs:
  - "implementation_objective"
  - "project_context"
  - "target_bound_pod_release_evidence"
  - "hcm_scope"
  - "learning_management_requirements"
  - "foundation_setup_inputs"
  - "current_configuration_evidence"
  - "learning_setup_capabilities_in_scope"
outputs:
  - "learning_delivery_map"
  - "pod_release_assessment"
  - "learning_management_scope"
  - "functional_area_skill_plan"
  - "learning_management_work_products"
  - "setup_capability_assessment"
  - "foundation_configuration_proposal"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
  - "workforce_readiness_summary"
depends_on:
  - "shared.baseline-assessment.topology-manager.environment-info"
  - "shared.project-intake.scope-definition"
  - "shared.implementation-planning.offering-task-map-builder"
  - "hcm.learning-management.learning-management-common"
uses_core:
  - "core.runbook"
  - "core.project-mgmt.project-workspace-initializer"
  - "core.project-mgmt.project-state-manager"
  - "core.project-mgmt.artifact-registry-manager"
  - "core.project-mgmt.artifact-version-manager"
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
  - "scope"
  - "skill_path"
  - "setup_task_sequence"
  - "design_decisions"
  - "configuration_blueprints"
  - "validation_results"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "scope"
    default_location: "project/{project_id}/artifacts/pillars/hcm/learning-management/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "setup_task_sequence"
    default_location: "project/{project_id}/artifacts/pillars/hcm/learning-management/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/hcm/learning-management/current/"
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
    - "26.10 or newer"
side_effects:
  - "Persists offering scope, routing decisions and child work-product references in the active project; does not execute Fusion setup changes."
required_privileges: []
---

# Learning Management

When this skill uses Core workbook parsing or Data Loader, select the
[Learning parser/session adapter](learning-management-common/references/interactive-import.md#learning-parser-transport).
Retain the task's declared execution route and approval gates.

## FA pod release support

Supported pod release: **26.10 or newer**. Before pod-specific routing, setup
guidance or live work, apply [Learning REST/release support](learning-management-common/references/pod-release-support.md).
Use the Environment Information skill for `releaseVersion` and `releaseName`;
compare the selected REST resources with the canonical map. Local explanations
and source preparation may continue without a pod lookup, with support unverified.
Release eligibility does not waive this skill's operation, privilege or approval checks.

Learning owns this offering's release eligibility and next-action decisions.
Carry the observed release version/name, target binding and derived
eligible/unsupported/unverified decision into child handoffs. Recommend
compatible actions through their existing readiness checks; retain unsupported
requirements with their minimum release and unverified support with its evidence
gap. Continue independent local planning when release evidence is unavailable.
Use the canonical Learning map rather than adding product thresholds or fixed
delivery-status lists to generic routers.

Apply [combined setup and ESS approval](learning-management-common/references/ess-follow-up-approval.md) to this skill’s declared one-time follow-ups. Include exact jobs in the final preview and continue automatically under that approval; honor setup-only and stop requests.

## Transport and pre-import checks

Read [Learning transport recovery and import checks](learning-management-common/references/transport-and-import-checks.md) before
login, live lookup or import preparation, including direct invocation.
Do not export solely for duplicate detection. Optional duplicate hints
are bounded and nonblocking; required identity and create-only guards
retain their task contracts. Use the same guidance for proxy recovery
and evidence-based post-import outcome reporting. After an accepted load, follow
[automatic Data Loader monitoring](learning-management-common/references/data-loader-monitoring.md):
check every 30 seconds, announce how to stop, and require no extra status prompt.

## Purpose and Entry

Coordinate offering scope and route work to the responsible functional area.
For implementation work, enter through
[Implementation Router](../../../router/implementation-router/SKILL.md) and
reuse the selected project's objective, decisions and evidence. This parent
does not own profile, lookup, flexfield or other setup procedures.

Before pod-specific Learning setup guidance, retrieve the current release through
Environment Information and derive the
[delivery map](learning-management-common/references/delivery-coverage.md) from
the canonical [REST/release map](learning-management-common/references/rest-release-map.json).
Use that result for customer-facing availability; no fixed delivery status or
catalog row overrides the resource's release floor. For a general
“set up Learning” request, present only the available ordered journey in
[offering-wide intake and response](learning-management-common/references/setup-capability-handoffs.md#offering-wide-intake-and-response).
Recommend beginning with [Learning Resources](learning-resources/SKILL.md), then
continue through the available Catalog tasks, Learning Assignment and Recommendations readiness
in the delivery contract. Reuse
saved progress and honor a user's selected starting point or narrower request.
Show business outcomes and the next available step; keep catalog codes, skill
IDs and the complete routing map internal unless the user
explicitly requests taxonomy or roadmap details.

For a broad setup assessment, have Common apply its aggregate workforce
readiness contract before asking whether Global Human Resources is implemented.
Report the worker-type counts when verified, or one evidence gap when not. Do
not expose people, make workforce setup a fifth Learning stage, or create a
worker through this offering skill.

Bring in [Learning Management Common](learning-management-common/SKILL.md) and
other supporting providers for the selected area's prerequisites and decisions.
Their dependency checks still precede the affected execution. Common owns its
foundations and returns handoffs for capabilities owned elsewhere. Self-Paced
Learning and Catalog Administration Profiles both belong in Learning Catalog;
a delivery preference alone does not select the entire implementation scope.
The journey guides planning; each child determines supported operations and
readiness. It does not authorize configuration changes or catalog creation.

## Catalog Identity

For a request to create a Learning Run Book, use the existing implementation
router, project initialization/planning and `core.runbook` workflow. Carry the
selected Learning task into that plan; a runbook request is not a request for a
Word document unless the user explicitly requests a document. For Learning
Catalog tasks, read the
[Run Book handoff contract](learning-catalog/references/runbook-handoff.md).
Keep Run Book creation separate from execution of its setup tasks: unresolved
load prerequisites belong in the plan and do not authorize a load.

Before Learning environment prevalidation, apply Common's
[Data Loader registration discovery](learning-management-common/references/data-loader-registration-discovery.md).
Use the targeted Core finder for each required business object; a broad catalog
enumeration can omit registrations beyond the server's collection limit.
This Learning-specific registration rule also applies on direct task invocation.

- Pillar: `HCM`
- Offering: `Learning Management` (`ORA_LEARNING_MANAGEMENT`)
- Offering mapping: `knowledge/setup-task-catalog/effective/pillars-offerings-mapping.json`
- Task hierarchy: `knowledge/setup-task-catalog/effective/offering-functional-area-task-catalog.json`

## Routing Responsibility

| Requested work | Route |
| --- | --- |
| Common foundations or foundation assessment | [Learning Management Common](learning-management-common/SKILL.md); its task Markdown files own the detailed setup decisions and its references own intake, proposals and handoffs. |
| Learning resources | [Learning Resources](learning-resources/SKILL.md) for instructors, classrooms and training suppliers. This is the default first step when project state does not select another available capability. |
| Catalog administration profiles, Self-Paced Learning, Events, Courses, Learning Paths, Official Communities, Categories or Topics | Route to the corresponding [Learning Catalog](learning-catalog/SKILL.md) child and preserve that child's supported operations and approval gates. Block only unsupported operations. |
| Catalog assignments and Learning Assignment Profiles | Route to [Learning Assignment](learning-assignment/SKILL.md) and its Profiles child. Partially available: Administrator-created required or voluntary assignments for courses, learning paths and self-paced items, with Once or Continuous processing. Released shapes are one individual, person-file, Direct reports or full Org (ORA_DEST_ORG) criterion, or explicit root-only. Require exact catalog identity, complete required initial/subsequent due rules, explicit Continuous withdrawal policy, current target checks, unwaived Core validation and normal preview approval. Continuous readback covers the observed initial snapshot; native Learning Records has its own HDL operation contract. |
| Learning Records | Route through [Learning Assignment](learning-assignment/SKILL.md) to the Records child for its current native HDL workflow. Its operation, metadata, baseline and readback gates still block unqualified actions. |
| Recommendations | Route to [Recommendations](recommendations/SKILL.md) and Manage Recommendation Profiles for supported creation through Core Data Loader, preserving operation-specific readiness and approval gates. Individual withdrawal remains planning only pending its protected-action contract. |
| Learning Configurations | Derive release eligibility from `learningConfigurations`; when eligible route to [Learning Configurations](learning-configurations/SKILL.md) and its selected task. |
| Learning Audience | Derive eligibility from its selected REST resources and route to [Learning Audience](learning-audience/SKILL.md), preserving task-specific contracts. |
| External Providers | Derive eligibility from `learningProviderConfigurations`; route requirements to [External Providers](external-providers/SKILL.md). Its current advisory owner provides no live operation contract. |
| Access Groups | Derive eligibility from `learningAccessGroups`; when compatible identify the missing owning task/operation contract before execution. Do not invent an executor. |
| Security profiles/data roles, HCM Tool, locations or Common setup | Invoke only as a dependency of a selected available capability or for an explicit foundation request. Common may capture related design questions; it does not become their executor. |

Pass known inputs and unresolved questions to the selected child; do not ask
for decisions already recorded. A missing user attribute calls for a focused
question while independent valid work continues. A missing or ambiguous
technical route stops the affected external operation, not all planning.
Do not use a browser, generic REST call or loader as an undeclared fallback.

Do not invoke a generator during an implementation merely because a child is
missing. Record the missing capability and the owner/next action. Route an
explicit repository-authoring request to the repository maintainer workflow;
do not change an existing task representation implicitly.

## Inputs and Outputs

The parent accepts the implementation objective, project context, HCM scope
and Learning requirements. Forward existing `foundation_setup_inputs`,
`current_configuration_evidence` and `learning_setup_capabilities_in_scope`
to Common without turning supplied files into a tenant baseline or approval.

Return `learning_management_scope`, `functional_area_skill_plan` and
`learning_management_work_products` with each selected child, readiness,
safe artifact references and next action. For existing callers,
`setup_capability_assessment`, `foundation_configuration_proposal` and
`validation_checkpoints` expose the corresponding Common/child work-product
references; their content is produced and maintained by that child.

## Functional Areas From Catalog

Internal taxonomy and eventual-scope reference; it is not a delivery matrix.
Use the linked delivery contract for the opening setup response. Show this
complete map only when explicitly requested, with current pod release eligibility
and any concrete operation-readiness gaps from the owning workflows.

Source: `knowledge/setup-task-catalog/effective/offering-functional-area-task-catalog.json`
Offering code: `ORA_LEARNING_MANAGEMENT`
Functional area count: `11`
Setup task count: `37`

- `ORA_LEARNING_MANAGEMENT_COMMON`: Learning Management Common
- `ORA_LEARNING_MANAGEMENT_HCM_SECURITY_PROFILE`: Learning Management HCM Security Profile
- `ORA_LEARNING_MANAGEMENT_HCM_TOOL`: Learning Management HCM Tool
- `ORA_LEARNING_MANAGEMENT_LOCATIONS`: Learning Management Locations
- `ORA_LEARNING_CONFIGURATIONS`: Learning Configurations
- `ORA_LEARNING_RESOURCES`: Learning Resources
- `ORA_LEARNING_AUDIENCE`: Learning Audience
- `ORA_LEARNING_CATALOG`: Learning Catalog
- `ORA_LEARNING_ASSIGNMENT`: Learning Assignment
- `ORA_RECOMMENDATIONS`: Recommendations
- `ORA_EXTERNAL_PROVIDERS`: External Providers

## Persistence and Completion

Persist offering scope, task selection and child artifact references using
the manifest's project locations. Child-specific proposals, decisions and
validation results follow the child's workspace contract. Reuse earlier
project artifacts rather than deleting or silently moving them. Register
artifacts, update state, record the run and append/report token usage.

Completion means the requested scope is routed with clear ownership, existing
decisions and evidence passed through, and each unresolved item has an owner
and next action. It does not mean Fusion configuration has been executed.
External operations follow the selected child's preflight, approval,
verification and diagnostic rules; this refactor adds no live execution route.
Do not persist sensitive data, rosters, credentials or raw responses.
