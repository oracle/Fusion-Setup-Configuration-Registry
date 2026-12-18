---
skill_id: "hcm.hcm-tool.approval-rules"
name: "Approval Rules Implementation Guidance"
description: "Provides HCM HCM Tool implementation guidance for the Approval Rules functional area."
layer: "pillar"
pillar: "HCM"
offering: "HCM Tool"
functional_area: "Approval Rules"
functional_area_code: "CUSTOM_APPROVAL_RULES"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM hcm tool pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "approval_rules_scope"
  - "approval_rules_requirements"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/hcm-tool/approval-rules/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/hcm/hcm-tool/approval-rules/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/hcm-tool/approval-rules/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "CUSTOM_CONFIGURE_RULES"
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

# Approval Rules Implementation Guidance

## Purpose

Provides HCM HCM Tool implementation guidance for the Approval Rules functional area.

## When to Use

Use this functional-area skill after HCM Tool scope is confirmed and the project needs approval rules setup planning, baseline export, import sequencing, or validation checkpoints.

## Catalog Metadata

- Pillar: `HCM`
- Offering: `HCM Tool` (`CUSTOM_HCM_TOOL`)
- Functional area / Setup Object: `Approval Rules` (`CUSTOM_APPROVAL_RULES`)

## Setup Tasks

1. [Configure Rules](configure-rules/SKILL.md) (`CUSTOM_CONFIGURE_RULES`)

## Right-Hand Attribute Operands

When a rule's right-hand operand is an attribute reference rather than a String literal or number, follow the same attribute-operand pattern as the left-hand side. Use the nested [Configure Rules guidance](configure-rules/SKILL.md#right-hand-attribute-operands) for operand classification, identifiers, type, expression text, and validation. Do not encode an attribute reference as quoted literal text. Preserve the existing condition-grouping, preview, approval, and verification gates.

## Complex Conditions with Attributes and Constants

Use [Configure Rules](configure-rules/SKILL.md#complex-condition-construction) to create or update conditions combining task payload attributes, String or numeric constants, and nested AND/OR groups. The generic contract is a condition tree with explicit group nodes, expression leaves, parent references, and links; changing expression text or leaf connectives alone is insufficient. Apply it to the exact target process and ruleset rather than copying PeopleProcessRule identifiers or business values. Verify operands and operator compatibility, preserve requested grouping and unrelated rule configuration, and retain complete-rule-file preview, approval, and read-back gates.

## Date Comparison Conditions

Apply [Configure Rules date guidance](configure-rules/SKILL.md#date-comparison-conditions) to every approval process supported by this workflow that exposes compatible task date attributes and the registered rule-file action. Resolve the process, ruleset, rule, attribute mapping, operator, and date from the current request and target metadata; none is fixed to a particular process or worked example. Use the generic direct-date write template `<resolved date attribute label> <supported date operator> <YYYY-MM-DD>`, typed Calendar metadata, and semantic read-back verification. Always normalize supported constant-first date comparisons to attribute-first form, swapping operands and reversing relational operators; equality and inequality retain their operator. Preserve grouping and disclose the equivalent normalized condition before a write. Do not replay nested Duration.compare/XMLDate functions on the affected writer. A new target does not require a prior successful date write for that exact process when its mappings/types and the shared action contract are confirmed. Preserve full-payload preview and approval gates.

## Inputs

- `implementation_objective`
- `project_context`
- `approval_rules_scope`
- `approval_rules_requirements`

## Outputs

- `functional_area_setup_plan`
- `configuration_guidance`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the generated nested setup-task skills for task-level planning, sequencing, setup-data routing, and validation. Track token usage for any generated project artifact or skill-run record using the manifest policy.
