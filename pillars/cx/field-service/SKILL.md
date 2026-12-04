---
skill_id: "cx.field-service"
name: "Field Service"
description: "Coordinates CX implementation guidance for the Field Service offering."
layer: "pillar"
pillar: "CX"
offering: "Field Service"
source_catalog: "knowledge/setup-task-catalog/effective/Offerings_catalog.json"
type: "orchestration"
execution_mode: "assisted"
owner_team: "CX Field Service pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "field_service_requirements"
outputs:
  - "offering_scope"
  - "functional_area_skill_plan"
  - "token_usage_record"
depends_on:
  - "shared.project-intake.scope-definition"
  - "shared.implementation-planning.offering-task-map-builder"
uses_core:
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
  - "scope"
  - "skill_path"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "scope"
    default_location: "project/{project_id}/artifacts/pillars/cx/field-service/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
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
  - "Persists local offering scope and token-usage metadata in the selected project workspace."
required_privileges: []
---

# Field Service

## Purpose

Coordinates implementation work for offering `Field Service` (`ORA_FIELD_SERVICE`) under the `CX` pillar.

## Routing Responsibility

Resolve the requested functional area against the effective catalog and route to
its existing child `SKILL.md`. If the catalog entry has no packaged child skill,
report the missing route and stop before execution.

## Functional Areas From Effective Catalog

Source: `knowledge/setup-task-catalog/effective/offering-functional-area-task-catalog.json`
Offering code: `ORA_FIELD_SERVICE`
Functional area count: `4`
Setup task count: `32`

- `ORA_SVC_COMPANY_PROFILE`: Company Profile
- `ORA_ASK_USERS_AND_SECURITY`: Users and Security
- `ORA_FFS_FA_MOBILE_EXPERIENCE`: Mobile Experience
- `ORA_FFS_FA_SCHEDULING_AND_DISPATCH`: Scheduling and Dispatch

## Execution Responsibility Boundaries

This offering skill owns scope, catalog navigation and delegation to the selected
functional-area skill. Execution routes belong to the individual task workflows;
there is no offering-wide direct-API, Data Loader or ESS default.

The six packaged direct Spectra Configuration API tasks are owned by
[Scheduling and Dispatch](scheduling-and-dispatch/SKILL.md). Its local runtime
owns their workbook validation, immutable previews, task approval, no-retry
execution and verification through the declared Core clients.

[Users and Security](users-and-security/SKILL.md) retains its task-specific
Data Loader, FSM and ESS delegation. It does not import or invoke the Scheduling
and Dispatch API runtime. Catalog tasks without a packaged workflow remain
explicit planning gaps; an API route must not be inferred for them.

Keep general project initialization, prevalidation, authentication and Run Book
creation in their selected router/shared/Core workflows. Each execution model
retains its own input, identity, privilege, approval, failure and security checks.
An unsupported task route blocks only the selected task; do not substitute a
sibling functional area's executor.
