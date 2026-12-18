---
skill_id: "hcm.succession-management-and-talent-pool.succession-management-foundation"
name: "Succession Management Placeholder"
description: "Redirects every Succession Management use case to the Succession Management and Talent Pool Common skill and its task skills."
layer: "pillar"
pillar: "HCM"
offering: "Succession Management and Talent Pool"
functional_area: "Succession Management"
functional_area_code: "ORA_SUCCESSION_MANAGEMENT_SUCCESSION_MANAGEMENT"
type: "orchestration"
execution_mode: "advisory"
owner_team: "HCM succession management and talent pool pillar team"
version: "0.2.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "succession_management_foundation_scope"
  - "succession_management_foundation_requirements"
outputs:
  - "common_skill_handoff"
depends_on:
  - "hcm.succession-management-and-talent-pool.succession-management-and-talent-pool-common"
uses_core: []
persists_project_state: false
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

# Succession Management Placeholder

## Purpose

Redirect every Succession Management use case to
[Succession Management and Talent Pool Common](../succession-management-and-talent-pool-common/SKILL.md)
(`hcm.succession-management-and-talent-pool.succession-management-and-talent-pool-common`). This placeholder preserves the foundation skill's discovery
identity; all use-case handling belongs to that Common folder and its skills.

## When to Use

Use this entry point when the user selects Succession Management or this foundation skill.
For every request, direct the user to Common and the applicable Common task.

## Redirect workflow

1. Preserve the original request, requested operation, scope, selected target
   and existing project context.
2. Direct the user to the [Common skill](../succession-management-and-talent-pool-common/SKILL.md).
   Common selects and handles the use case through its existing task skills.
3. Preserve the selected Common skill's supported operations, prerequisites,
   approvals, validation and persistence requirements. This placeholder does
   not prepare a setup plan, execute configuration, invoke a shared/Core or
   HCM Tool provider, create project artifacts or update project state.
4. If Common has no matching supported task or operation, return
   `PROVIDER_SKILL_UNAVAILABLE` with the original use case and next Common-owner
   action. Keep the request with Common for resolution; do not select an
   alternative provider directly from this placeholder.

## Common task skills

All task links remain within `succession-management-and-talent-pool-common`.

- [Manage Profile Options](../succession-management-and-talent-pool-common/manage-profile-options/SKILL.md)
- [Manage Administrator Profile Values](../succession-management-and-talent-pool-common/manage-administrator-profile-values/SKILL.md)
- [Manage Common Lookups](../succession-management-and-talent-pool-common/manage-common-lookups/SKILL.md)
- [Manage Standard Lookups](../succession-management-and-talent-pool-common/manage-standard-lookups/SKILL.md)
- [Manage Value Sets](../succession-management-and-talent-pool-common/manage-value-sets/SKILL.md)
- [Manage Descriptive Flexfields](../succession-management-and-talent-pool-common/manage-descriptive-flexfields/SKILL.md)
- [Manage Reference Data Sets](../succession-management-and-talent-pool-common/manage-reference-data-sets/SKILL.md)
- [Manage Audit Policies](../succession-management-and-talent-pool-common/manage-audit-policies/SKILL.md)
- [Manage Audit Types](../succession-management-and-talent-pool-common/manage-audit-types/SKILL.md)

## Related skills — reference only

These previously supplied PMC reference labels remain informational. They do
not register aliases, declare executable provider dependencies, establish
Common capability or select a route outside Common. Every use case must enter
through Common, including requests without an implemented Common handler.

| Supplied reference label (reference only) | Common handling |
| --- | --- |
| `core.fusion-api.apps-common.profile-options` | [Manage Profile Options](../succession-management-and-talent-pool-common/manage-profile-options/SKILL.md) and [Manage Administrator Profile Values](../succession-management-and-talent-pool-common/manage-administrator-profile-values/SKILL.md) |
| `core.fusion-api.apps-common.value-sets` | [Manage Value Sets](../succession-management-and-talent-pool-common/manage-value-sets/SKILL.md) |
| `core.fusion-api.apps-common.descriptive-flexfields` | [Manage Descriptive Flexfields](../succession-management-and-talent-pool-common/manage-descriptive-flexfields/SKILL.md) |
| `core/fusion-api/apps-common/references/reference-data-sets` | [Manage Reference Data Sets](../succession-management-and-talent-pool-common/manage-reference-data-sets/SKILL.md). The supplied provider path does not exist; its equivalence to the Common task is unconfirmed. Follow the Common task's actual supported contract. |
| `core.fusion-api.apps-common.lookups` | [Manage Common Lookups](../succession-management-and-talent-pool-common/manage-common-lookups/SKILL.md) and [Manage Standard Lookups](../succession-management-and-talent-pool-common/manage-standard-lookups/SKILL.md) |
| `hcm.hcm-tool.alert-foundation` | [Common scope review](../succession-management-and-talent-pool-common/SKILL.md). No matching Common task is currently registered; report the unsupported use case through Common. |
| `hcm.hcm-tool.profile-management-content-library-configuration` | [Common scope review](../succession-management-and-talent-pool-common/SKILL.md). No matching Common task is currently registered; report the unsupported use case through Common. |
| `hcm-tool: profile-types-and-content-section-configuration` | [Common scope review](../succession-management-and-talent-pool-common/SKILL.md). No matching Common task is currently registered; report the unsupported use case through Common. |
| `core/fusion-api/ess-job-submitter` | [Common scope review](../succession-management-and-talent-pool-common/SKILL.md). No matching Common task is currently registered; report the unsupported use case through Common. |

## Inputs

Preserve the implementation objective, existing project context and the
original foundation scope and requirements declared in the manifest.

## Outputs

Return `common_skill_handoff` identifying the Common skill and, when applicable,
its selected task skill, together with the original request and resume context.
Do not claim that the requested setup was executed or validated by this
placeholder. Common owns any required run records, artifacts and token-usage
tracking under the selected workflow; this redirect writes no independent state.
