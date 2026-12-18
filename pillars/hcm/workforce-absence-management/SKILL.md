---
skill_id: "hcm.workforce-absence-management"
name: "Workforce Absence Management"
description: "Coordinates HCM Workforce Absence Management implementation guidance and routes work to developer-created functional-area skills."
layer: "pillar"
pillar: "HCM"
offering: "Workforce Absence Management"
type: "orchestration"
execution_mode: "assisted"
owner_team: "HCM Workforce Absence Management pillar team"
version: "0.5.1"
inputs:
  - "implementation_objective"
  - "project_context"
  - "hcm_scope"
  - "workforce_absence_management_requirements"
outputs:
  - "workforce_absence_management_scope"
  - "functional_area_skill_plan"
  - "workforce_absence_management_work_products"
  - "token_usage_record"
depends_on:
  - "hcm.workforce-absence-management.absence-management-common.manage-descriptive-flexfields"
  - "hcm.workforce-absence-management.absence-management-common.manage-value-sets"
  - "hcm.workforce-absence-management.absence-management-common.manage-common-lookups"
  - "shared.project-intake.scope-definition"
  - "shared.implementation-planning.offering-task-map-builder"
uses_core:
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
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "scope"
    default_location: "project/{project_id}/artifacts/pillars/hcm/workforce-absence-management/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "setup_task_sequence"
    default_location: "project/{project_id}/artifacts/pillars/hcm/workforce-absence-management/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/hcm/workforce-absence-management/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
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

# Workforce Absence Management

## Purpose

Coordinates HCM Workforce Absence Management implementation guidance across functional areas, setup tasks, and standard implementation activities.

## When to Use

Use this offering-level skill after Workforce Absence Management is in scope and before routing to a specific functional-area skill.

## Catalog Identity

- Pillar: `HCM`
- Pillar slug: `hcm`
- Offering code: `ORA_WORKFORCE_ABSENCE_MANAGEMENT`
- Offering slug: `workforce-absence-management`
- Offering folder: `pillars/hcm/workforce-absence-management`
- Offering mapping source: `knowledge/setup-task-catalog/effective/pillars-offerings-mapping.json`
- Setup task catalog source: `knowledge/setup-task-catalog/effective/offering-functional-area-task-catalog.json`

## Product Guidance Consumption

**Use when:** analyzing user input, planning, creating, changing, or validating
Workforce Absence Management setup, including a standalone setup-task request.
Every implemented task must apply this contract and its own task-specific
Product Guidance Consumption section before preparing the design or payload.

1. Read the **Absence Management Setup Document** entry in the existing
   [Absence Management reference catalog](../../../knowledge/product-guidance/pillars/hcm/absence-management/reference.md#absence-management-setup-document).
   The knowledge folder retains its legacy name; keep the current offering and
   task identities above. Consult the linked public Oracle setup document and
   the applicable topics in its implementation guide. Use the latest available
   documentation and record its release applicability; examples from a different
   release do not establish capabilities in the selected environment.
2. Map the request to the task's business purpose, supplied choices, effective
   dates, legislation and dependencies where applicable. For maintenance,
   compare the current configuration with the requested resulting state using
   only the selected task's declared reads after its readiness checks. Mark
   current state unverified during offline planning. Ask only for unresolved
   decisions that affect the requested design.
3. Use Oracle's [setup sequence](https://docs.oracle.com/en/cloud/saas/human-resources/faiam/how-you-set-up-absence-management.html)
   to identify applicable prerequisites: common configuration, formulas and
   rates; plans, certifications and reasons; types and their associations; then
   categories and type associations. At offering level, hand cross-task planning
   to the existing functional-area and dependency-resolver workflows. A
   standalone task checks only the dependencies required by its request; the
   sequence does not require creating every component or re-running setup.
4. Use the guide's [setup-task topics](https://docs.oracle.com/en/cloud/saas/human-resources/faiam/setup-tasks-for-implementing-absence-management.html)
   to explain the applicable product rules and map them to the task's existing
   validations. In the task's existing plan, validation result or decision
   record, retain the source topic links, applicability, requested outcome,
   dependency status, unresolved choices and supported next step. Preserve the
   user's supplied choices and final decision. An unresolved requirement or
   source conflict must be reported before the affected execution step.
5. Product documentation supplies design guidance. Execution remains subject
   to the task's catalog, current metadata, ora-resource rules, profile checks,
   provider capabilities, Run Book requirements and approval gates. Do not
   derive API fields or DAT columns from this guide, add live lookups, create
   dependencies implicitly, or substitute a REST, browser or import route.
   Record missing source guidance or an unsupported operation as a workflow gap
   and stop the affected step through the existing diagnostic workflow.

New task skills under this offering must include an explicit reference-catalog
link, a task-specific **Use when** rule and the applicable consumption behavior.
Catalog registration alone does not complete task guidance integration.

## Routing Responsibility

Apply the [Absence execution routing boundaries](absence/references/execution-routing.md)
when selecting a business-object executor or an Application Common Features
provider. Business-data Data Loader instructions do not replace a common
feature's separately selected configuration or deployment workflow.

This skill routes control to functional-area skills created by developers under this folder. Route to existing functional-area skills using the catalog-backed path pattern:

```text
pillars/hcm/workforce-absence-management/{functional-area-slug}/
```

When a requested functional area is not yet present under this offering, use the setup catalog below to identify the matching functional area and report the missing child skill as a capability gap. Stop that route until a reviewed child skill is available.

## Absence DFF Configuration Routing

For any Absence DFF definition request, including employee absence recordings
(`ANC_PER_ABS_ENTRIES_DFF`), route to
[Absence Management Common → Manage Descriptive Flexfields](absence-management-common/manage-descriptive-flexfields/SKILL.md).
Use its delivered-DFF table to distinguish categories, plans, reasons, types,
certifications, type-reason associations and recordings. The common task
retains the Absence offering context and delegates technical execution to
`core.fusion-api.apps-common` →
`core.fusion-api.apps-common.descriptive-flexfields`.

A request to populate an already deployed segment on a setup object or employee
absence record uses the respective object's declared value workflow. Do not
route DFF definitions to Compensation, infer a new setup-task skill for
recordings, or treat a business-record value endpoint as definition setup.

## Absence Value Set Routing

For explicit value-set definition inspection or valid-value management, route
to [Absence Management Common → Manage Value Sets](absence-management-common/manage-value-sets/SKILL.md).
That task retains the Absence context and invokes
`core.fusion-api.apps-common` → `core.fusion-api.apps-common.value-sets`.
Follow the selected provider's supported operations; child-value support does
not establish support for creating or changing the definition.

An existing value-set assignment to a DFF segment uses the Absence DFF task
above. Ordinary task LOV selections and already deployed flexfield record
values keep the owning business-object workflow. Value-set management is an
explicit dependency when requested, not an unconditional prerequisite for all
six Absence setup skills.

## Absence Common Lookup Routing

For explicit common lookup type or code configuration, route to
[Absence Management Common → Manage Common Lookups](absence-management-common/manage-common-lookups/SKILL.md).
That task keeps the Absence context and follows the direct
`core.fusion-api.apps-common` → `core.fusion-api.apps-common.lookups` route.
Standalone lookup operations do not invoke the setup-task planner or another
offering's lookup skill. Use the core provider's declared Common lookup
operations, identity, privilege and approval checks.

Ordinary LOV selection keeps each setup skill's current field-specific
resolver. Lookup configuration is a separate explicit request or dependency;
an empty or invalid LOV does not authorize creating or changing its codes.

## Implemented Functional Areas

- [Absence](absence/SKILL.md)
- [Absences Additional](absences-additional/SKILL.md)
- [Absence Management Common](absence-management-common/SKILL.md)

## Taxonomy Migration

The former `hcm.absence-management` skill hierarchy is replaced by the
catalog-backed `hcm.workforce-absence-management` hierarchy. Treat the path,
skill-ID, and project-output changes as a breaking migration for existing
consumers.

| Legacy identity | Current identity |
| --- | --- |
| `hcm.absence-management.absence` | `hcm.workforce-absence-management.absence` |
| `hcm.absence-management.absences-additional` | `hcm.workforce-absence-management.absences-additional` |
| `hcm.absence-management.common` | `hcm.workforce-absence-management.absence-management-common` |
| `hcm.absence-management.absence.leave-agreements` | `hcm.workforce-absence-management.absences-additional.leave-agreements` |

New project outputs use
`project/{project_id}/artifacts/pillars/hcm/workforce-absence-management/`.
Existing project artifacts under the legacy path remain historical records and
must not be moved or overwritten implicitly.

The HCM dependency graph retains `hcm.absence-management.absence` and
`hcm.absence-management.absences-additional` as stable internal graph-node
identifiers. Treat those values as legacy graph keys, not as current skill
manifest IDs. Current skill and parent-skill references continue to use the
`hcm.workforce-absence-management` taxonomy.

## Inputs

- `implementation_objective`
- `project_context`
- `hcm_scope`
- `workforce_absence_management_requirements`

## Outputs

- `workforce_absence_management_scope`
- `functional_area_skill_plan`
- `workforce_absence_management_work_products`
- `token_usage_record`

## Functional Areas From Catalog

Source: `knowledge/setup-task-catalog/effective/offering-functional-area-task-catalog.json`
Offering code: `ORA_WORKFORCE_ABSENCE_MANAGEMENT`
Functional area count: `12`
Setup task count: `33`

- `ORA_ABSENCE_MANAGEMENT_COMMON`: Absence Management Common
- `ORA_ABSENCE_MANAGEMENT_ENTERPRISE`: Absence Management Enterprise
- `ORA_ABSENCE_MANAGEMENT_LEGAL_AND_LEGISLATIVE_ORGANIZATIONS`: Absence Management Legal and Legislative Organizations
- `ORA_ABSENCE_MANAGEMENT_ELEMENTS_EARNINGS_AND_DEDUCTIONS`: Absence Management Elements, Earnings and Deductions
- `ORA_ABSENCE_MANAGEMENT_PERSON_RECORD`: Absence Management Person Record
- `ORA_ABSENCE_MANAGEMENT_EMPLOYMENT_ACTIONS_FRAMEWORK`: Absence Management Employment Actions Framework
- `ORA_ABSENCE_MANAGEMENT_BENEFITS_ELIGIBILITY`: Absence Management Benefits Eligibility
- `ORA_ABSENCE_MANAGEMENT_WFM_COMMON`: Absence Management WFM Common
- `ORA_ABSENCE_MANAGEMENT_PAYROLL_TOOLS`: Absence Management Payroll Tools
- `ORA_ABSENCE_MANAGEMENT_PAYROLL_RATES_AND_VALUES`: Absence Management Payroll Rates and Values
- `ORA_ABSENCE`: Absence
- `ORA_ABSENCES_ADDITIONAL`: Absences Additional

## Implementation Notes

- Keep offering-level planning, scope decisions, sequencing, and cross-functional-area handoffs in this skill.
- Put functional-area-specific implementation guidance in generated child skills under this offering folder.
- Require catalog-aligned, reviewed child skills before routing functional-area execution.
- Require source-grounded `ora-resource/` guidance in each child skill before its declared execution steps.
- Do not create setup-task-specific skills directly under this offering folder unless the user explicitly requests nested task-level skill generation through the pillar skill generator.
