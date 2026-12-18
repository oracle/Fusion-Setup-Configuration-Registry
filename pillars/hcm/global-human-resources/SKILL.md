---
skill_id: "hcm.global-human-resources"
name: "Global Human Resources"
description: "Coordinates HCM implementation guidance for the Global Human Resources offering."
layer: "pillar"
pillar: "HCM"
offering: "Global Human Resources"
source_catalog: "knowledge/setup-task-catalog/effective/Offerings_catalog.json"
type: "orchestration"
execution_mode: "assisted"
owner_team: "HCM Global Human Resources pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "global_human_resources_requirements"
  - "requirement_documents"
outputs:
  - "offering_scope"
  - "functional_area_skill_plan"
  - "design_decisions"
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
  - "design_decisions"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "scope"
    default_location: "project/{project_id}/artifacts/pillars/hcm/global-human-resources/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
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
side_effects: []
required_privileges: []
---

# Global Human Resources

## Purpose

Coordinates implementation work for offering `Global Human Resources` (`ORA_GLOBAL_HUMAN_RESOURCES`) under the `HCM` pillar.

## Routing Responsibility

Route implementation work to the registered functional-area child skill identified by the effective catalog, then follow that skill's declared workflow and approval gates.

## Functional Areas From Effective Catalog

Source: `knowledge/setup-task-catalog/effective/offering-functional-area-task-catalog.json`
Offering code: `ORA_GLOBAL_HUMAN_RESOURCES`
Functional area count: `16`
Setup task count: `39`

- `ORA_GLOBAL_HUMAN_RESOURCES_COMMON`: Global Human Resources Common
- `ORA_ENTERPRISE`: Enterprise
- `ORA_LEGAL_AND_LEGISLATIVE_ORGANIZATIONS`: Legal and Legislative Organizations
- `ORA_DOCUMENT_TYPES`: Document Types
- `ORA_EMPLOYMENT_ACTIONS_FRAMEWORK`: Employment Actions Framework
- `ORA_LOCATIONS`: Locations
- `ORA_PERSON_RECORD`: Person Record
- `ORA_COLLECTIVE_AGREEMENTS`: Collective Agreements
- `ORA_SUPPLEMENTARY_ORGANIZATIONS`: Supplementary Organizations
- `ORA_DEPARTMENTS`: Departments
- `ORA_GRADES`: Grades
- `ORA_JOBS`: Jobs
- `ORA_POSITIONS`: Positions
- `ORA_HCM_TREES`: HCM Trees
- `ORA_SENIORITY_DATES`: Seniority Dates
## Implementation Notes

- Keep offering-level planning, scope decisions, sequencing, and cross-functional-area handoffs in this skill.
- Put functional-area-specific implementation guidance in the registered child skills under this offering folder.
- Route setup-task work through the registered nested task skill and its `ora-resource/` guidance.
- Do not create ad hoc setup-task routes outside the effective catalog and registered child-skill hierarchy.
- Persist every task-level best-practice decision as a `design_decision` artifact under `project/{project_id}/decisions/` without changing the shared schema. Validate it with `schemas/design-decision.schema.json` and use only its existing fields: record the recommendation ID, internal Source ID, request and evidence fingerprints, displayed recommendation, and decision mode in `context`; record the selected decision and optional rationale in `decision`; and use `created_at` and `updated_at` for decision timing. Keep Source ID internal and never persist credentials, payloads, internal Fusion identifiers, or protected runtime material.
- `CUSTOM_HCM_RESPONSIBILITIES`: HCM Responsibilities
