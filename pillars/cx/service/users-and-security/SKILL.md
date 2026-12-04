---
skill_id: "cx.service.users-and-security"
name: "Users and Security Implementation Guidance"
description: "Provides CX Service implementation guidance for the Users and Security functional area."
layer: "pillar"
pillar: "CX"
offering: "Service"
functional_area: "Users and Security"
functional_area_code: "ORA_ASK_USERS_AND_SECURITY"
type: "planning"
execution_mode: "assisted"
owner_team: "CX service pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "users_and_security_scope"
  - "users_and_security_requirements"
outputs:
  - "functional_area_setup_plan"
  - "configuration_guidance"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.implementation-planning.offering-task-map-builder"
  - "shared.implementation-planning.task-dependency-resolver"
  - "shared.setup-export.functional-area-export"
uses_core:
  - "core.project-mgmt.artifact-version-manager"
  - "core.project-mgmt.artifact-registry-manager"
  - "core.project-mgmt.project-state-manager"
  - "core.diagnostics.role-access-check"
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
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "setup_task_sequence"
    default_location: "project/{project_id}/artifacts/pillars/cx/service/users-and-security/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/cx/service/users-and-security/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/cx/service/users-and-security/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "PER_MANAGE_USERS"
  - "PER_USER_AND_ROLES_SYNCHRONIZE_DETAILS"
  - "ORA_ASE_MANAGE_SECURITY_PREFERENCES"
  - "ORA_ASE_IMPORT_USERS_AND_ROLES"
  - "ORA_ASE_IMPORT_USER_LOGIN_HISTORY"
  - "PER_MANAGE_JOB"
  - "PER_MANAGE_HCM_ROLE_PROVISIONING_RULES"
  - "ASXS_MANAGE_JOB_ROLES"
  - "ASXS_MANAGE_DUTIES"
  - "ASXS_MANAGE_DATA_SECURITY_POLICIES"
  - "PER_MANAGE_DATA_ROLE_AND_SECURITY_PROFILES"
  - "HZ_MANAGE_RESOURCE_ROLES"
  - "PER_MANAGE_ENTERPRISE_HCM_INFORMATION"
applicability:
  industries:
    - "All"
  countries:
    - "All"
  fusion_releases:
    - "Current Oracle Fusion Cloud release"
side_effects: []
required_privileges: []
---

# Users and Security Implementation Guidance

## Purpose

Provides CX Service implementation guidance for the Users and Security functional area.
## When to Use

Use this functional-area skill after Service scope is confirmed and the project
needs Users and Security task planning, sequencing, or routing. Each task delegates
to its existing Security Console, HCM, or Customer Data Management owner.

## Catalog Metadata

- Pillar: `CX`
- Offering: `Service` (`ORA_SVC`)
- Functional area / Setup Object: `Users and Security` (`ORA_ASK_USERS_AND_SECURITY`)
## Setup Tasks

1. [Manage Users](manage-users/SKILL.md) (`PER_MANAGE_USERS`)
2. [Run User and Roles Synchronization Process](run-user-and-roles-synchronization-process.md) (`PER_USER_AND_ROLES_SYNCHRONIZE_DETAILS`)
3. [Manage Applications Security Preferences](manage-applications-security-preferences.md) (`ORA_ASE_MANAGE_SECURITY_PREFERENCES`)
4. [Import Users and Roles into Application Security](import-users-and-roles-into-application-security.md) (`ORA_ASE_IMPORT_USERS_AND_ROLES`)
5. [Import User Login History](import-user-login-history.md) (`ORA_ASE_IMPORT_USER_LOGIN_HISTORY`)
6. [Manage Job](manage-job.md) (`PER_MANAGE_JOB`)
7. [Manage HCM Role Provisioning Rules](manage-hcm-role-provisioning-rules.md) (`PER_MANAGE_HCM_ROLE_PROVISIONING_RULES`)
8. [Manage Job Roles](manage-job-roles.md) (`ASXS_MANAGE_JOB_ROLES`)
9. [Manage Duties](manage-duties.md) (`ASXS_MANAGE_DUTIES`)
10. [Manage Data Security Policies](manage-data-security-policies.md) (`ASXS_MANAGE_DATA_SECURITY_POLICIES`)
11. [Manage Data Role and Security Profiles](manage-data-role-and-security-profiles.md) (`PER_MANAGE_DATA_ROLE_AND_SECURITY_PROFILES`)
12. [Manage Resource Roles](manage-resource-roles.md) (`HZ_MANAGE_RESOURCE_ROLES`)
13. [Manage Enterprise HCM Information](manage-enterprise-hcm-information.md) (`PER_MANAGE_ENTERPRISE_HCM_INFORMATION`)

## Inputs

- `implementation_objective`
- `project_context`
- `users_and_security_scope`
- `users_and_security_requirements`
## Outputs

- `functional_area_setup_plan`
- `configuration_guidance`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`
## Implementation Notes

Use the flat task metadata files for task identity and routing. Manage Users remains
a nested task skill and delegates to
`cx.customer-data-management.resources.manage-resources`. Follow each task's Route To
section and retain the originating Service task identity and project context.
Execution, approvals, and resource contracts belong to the receiving skill.
Track token usage for project artifacts and skill runs using the manifest policy.
