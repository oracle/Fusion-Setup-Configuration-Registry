---
skill_id: "hcm.performance-management.performance-template.performance-templates"
name: "Performance Templates Setup Task Guidance"
description: "Provides task-specific setup guidance for Performance Templates under the Performance Template functional area."
layer: "pillar"
pillar: "HCM"
offering: "Performance Management"
functional_area: "Performance Template"
functional_area_code: "ORA_PERFORMANCE_TEMPLATE"
task_code: "HRA_MANAGE_PERFORMANCE_TEMPLATES"
task_name: "Performance Templates"
parent_skill_id: "hcm.performance-management.performance-template"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM performance management pillar team"
version: "0.4.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "core.fusion-api.apps-common.lookups"
  - "core.fusion-api.apps-common.profile-options"
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
  - "hcm.performance-management.performance-document-type.performance-document-types"
  - "hcm.performance-management.performance-process-flow.performance-process-flows"
  - "hcm.performance-management.performance-role.performance-roles"
  - "hcm.performance-management.performance-template-section.performance-template-sections"
  - "hcm.hcm-tool.questionnaire.questionnaires"
  - "hcm.benefits-configuration.benefits-eligibility.eligibility-profiles"
  - "hcm.goal-management.review-period.review-periods"
  - "hcm.goal-management.goal-plan.goal-plans"
  - "hcm.hcm-tool.approval-rules.configure-rules"
  - "hcm.hcm-tool.approval-task.configure-task"
  - "hcm.compensation.workforce-compensation-plan.workforce-compensation-plans"
  - "hcm.hcm-tool.profile-rating-model-configuration"
  - "hcm.hcm-tool.profile-types-and-content-section-configuration"
  - "hcm.hcm-tool.profile-management-data-load-migration-and-maintenance"
  - "hcm.hcm-tool.profile-management-content-library-configuration.content-items"
  - "hcm.hcm-tool.profile-management-content-library-configuration.content-types"
  - "hcm.hcm-tool.profile-management-content-library-configuration.instance-qualifiers"
  - "hcm.goal-management.performance-library-goals.goal-library"
  - "hcm.goal-management.development-library-goals.goal-library"
  - "hcm.global-payroll.payroll-tools.fast-formulas"
  - "hcm.performance-management.performance-management-common.manage-administrator-profile-values"
uses_core:
  - "core.project-mgmt.artifact-version-manager"
  - "core.project-mgmt.artifact-registry-manager"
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
  - "setup_task_sequence"
  - "configuration_blueprints"
  - "validation_results"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/hcm/performance-management/performance-template/performance-templates/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/performance-management/performance-template/performance-templates/current/"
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
    - "Current Oracle Fusion Cloud release"
side_effects: []
required_privileges: []
---

# Performance Templates Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Performance Templates` under `Performance Template`.

## Setup Task Skill Contract

- task_code: `HRA_MANAGE_PERFORMANCE_TEMPLATES`
- task_name: `Performance Templates`
- parent_skill_id: `hcm.performance-management.performance-template`
- pillar: `HCM`
- offering: `Performance Management`
- functional_area: `Performance Template`
- functional_area_code: `ORA_PERFORMANCE_TEMPLATE`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Performance Templates` under `Performance Template`.

Apply the [Performance Management](../../SKILL.md) Infer First Intake Policy before requesting setup fields. Preserve stated business decisions in the configuration blueprint, use task-declared lookups for reference values, and identify integrations or operating-process requirements as related work rather than as missing template fields.

### Business-decision provenance

Treat a setup choice as confirmed only when the user explicitly selects it or
it was already an established user decision in the supplied conversation.
Current target configuration, a comparator value, or the assistant's own
recommendation is evidence for a review, not user confirmation. When the user
asks to compare candidates before choosing, keep that choice unresolved until
the user answers. Any later blueprint or review-only preview must label the
candidates and the pending decision; it must not promote the current value or
the recommendation to a confirmed choice.

## Setup Task Metadata

- Task name: `Performance Templates`
- Task code: `HRA_MANAGE_PERFORMANCE_TEMPLATES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## Dependency orchestration

Apply [conditional dependency planning](../../performance-guidance-dependencies.md)
before using the shared task-dependency-resolver. Its graph links order selected
owner work; they do not select optional features, create prerequisites, or prove
the readiness of the reference this template actually consumes.

The manifest lists conditional providers, not mandatory setup work for every template.
Resolve all references used by the final requested configuration, including retained,
inherited, defaulted and copied values. Feature/profile dependencies apply only to
the affected branch. Broader alerts, approvals, journeys and security configuration
is separate related work unless an actual requested feature requires it.

1. Run the local task graph through reference reads and dependency classification.
   Require a unique eligible match with complete pagination and environment-bound
   evidence. A zero-match eligible list alone does not establish that an object
   needs creation: use the owner's duplicate guard to distinguish absent objects
   from existing inactive, ineffective or incompatible objects. Failed or partial
   reads, ambiguity and unsupported providers are blockers, never creation signals.
2. For proven absence, return `PT.PREREQUISITE_HANDOFF` with the dependency category,
   consumer field/parent, exact business keys, requested operation and intent,
   target environment, resolver/result and evidence references, proposed owner,
   missing business decisions, and a fingerprint of the template request to resume.
   Keep sanitized handoff/evidence in the active project's validation/run artifacts.
   Do not invent dates, rating levels, questionnaire questions, formula text or
   eligibility criteria to satisfy a dependency. Reuse a valid existing value or
   obtain the missing decision when creation is not part of the requested scope.
3. The active orchestrator invokes the owner below outside the template node graph.
   Recursively resolve that owner's prerequisites under its own contract. Detect
   cycles and unsupported operations; stop with the concrete owner/operation gap.
   Use its selected route, inputs, privilege checks, validation and approval gate.
   For mutations outside `core.data-loader` or `core.runbook`, obtain explicit
   approval immediately before execution for the exact environment, operation and
   immutable payload. Those two core routes retain their own authoritative gates;
   never duplicate approval or reuse template approval for another provider.
4. Confirm terminal provider completion and its saved result, then perform a fresh
   consumer lookup in the same environment. Reconcile business keys, generated
   identities, dates, eligibility and parent context. Profile configuration success
   requires fresh effective-value evidence for the consuming session; configured
   value alone is insufficient. Never auto-enable profiles or equate a failed read
   with N. Unsupported qualifier/subscription creation remains a reported blocker.
5. Resume from reference resolution against the unchanged request fingerprint,
   rerun defaults and all applicable validation, then build/validate the final
   template FSM archive. Changed requests require a new plan and applicable approval.
   Preserve completed provider work and partial-success diagnostics; do not replay
   completed creation, retry uncertain mutations or delete prerequisites as rollback.

| Dependency | Owning skill | Supported handoff and boundary |
|---|---|---|
| Document types | [hcm.performance-management.performance-document-type.performance-document-types](../../performance-document-type/performance-document-types/SKILL.md) | Validated FSM; resolve root and period date policies separately. |
| Process flows | [hcm.performance-management.performance-process-flow.performance-process-flows](../../performance-process-flow/performance-process-flows/SKILL.md) | Validated FSM; verify required tasks and flags after import. |
| Performance roles | [hcm.performance-management.performance-role.performance-roles](../../performance-role/performance-roles/SKILL.md) | Validated FSM; resolve role type and dates. |
| Section definitions | [hcm.performance-management.performance-template-section.performance-template-sections](../../performance-template-section/performance-template-sections/SKILL.md) | Validated FSM; verify section type and inherited content. |
| Questionnaires | [hcm.hcm-tool.questionnaire.questionnaires](../../../hcm-tool/questionnaire/questionnaires/SKILL.md) | Owner HDL workflow, including required question/template/category dependencies; verify subscriber, status, latest version and scoring. |
| Eligibility profiles | [hcm.benefits-configuration.benefits-eligibility.eligibility-profiles](../../../benefits-configuration/benefits-eligibility/eligibility-profiles/SKILL.md) | Owner native Benefits Plan Copy workflow only for supported requested product usage; consumer must still resolve A, APS and PRTP eligibility. |
| Review periods | [hcm.goal-management.review-period.review-periods](../../../goal-management/review-period/review-periods/SKILL.md) | Validated FSM through the Goal Management owner. |
| Synchronized goal-plan matching | [hcm.goal-management.goal-plan.goal-plans](../../../goal-management/goal-plan/goal-plans/SKILL.md) | Only for synchronized goal sections in period context. Read the selected active plan, review period, Evaluation Type and document-type association through the owner's declared read contract; a requested setup or synchronization change requires its separate workflow. Missing synchronization-process verification remains unsupported, not permission to schedule a job. |
| Approval-management configuration | [hcm.hcm-tool.approval-task.configure-task](../../../hcm-tool/approval-task/configure-task/SKILL.md) and [hcm.hcm-tool.approval-rules.configure-rules](../../../hcm-tool/approval-rules/configure-rules/SKILL.md) | Only when the selected flow includes approvals. Verify the exact approved process/task configuration and rules; requested changes use the respective owner's existing approval, not template approval. |
| Compensation calibration or consumption | [hcm.compensation.workforce-compensation-plan.workforce-compensation-plans](../../../compensation/workforce-compensation-plan/workforce-compensation-plans/SKILL.md) | Only when explicitly enabled in the approved design. A profile value does not verify the selected compensation plan/cycle or rating-consumption mapping. The current owner lacks a calibration-specific verification contract; report that unsupported prerequisite and hold only the affected design, without inventing a read/write route. |
| Rating models and levels | [hcm.hcm-tool.profile-rating-model-configuration](../../../hcm-tool/profile-rating-model-configuration/SKILL.md) | Create or reuse the complete model with ordered levels; no unsupported update of existing models/levels. |
| Profile types, content sections and subscriptions | [hcm.hcm-tool.profile-types-and-content-section-configuration](../../../hcm-tool/profile-types-and-content-section-configuration/SKILL.md) | Only the owner-supported create-only FSM scope; unsupported type/subscription changes remain blocked. |
| Profiles and model-profile content | [hcm.hcm-tool.profile-management-data-load-migration-and-maintenance](../../../hcm-tool/profile-management-data-load-migration-and-maintenance/SKILL.md) | Owner TalentProfile HDL workflow; require supported profile type and child components. |
| Competency content items | [hcm.hcm-tool.profile-management-content-library-configuration.content-items](../../../hcm-tool/profile-management-content-library-configuration/content-items/SKILL.md) | Owner-supported content-item workflow; verify selected reference section and dates. |
| Content types | [hcm.hcm-tool.profile-management-content-library-configuration.content-types](../../../hcm-tool/profile-management-content-library-configuration/content-types/SKILL.md) | Resolve seeded supported types; never auto-create seeded content types. |
| Qualifier sets and qualifiers | [hcm.hcm-tool.profile-management-content-library-configuration.instance-qualifiers](../../../hcm-tool/profile-management-content-library-configuration/instance-qualifiers/SKILL.md) | Currently review-only for mutation: standalone migration is disabled despite catalog flags. Report creation blocker; do not synthesize an import. |
| Performance library goals | [hcm.goal-management.performance-library-goals.goal-library](../../../goal-management/performance-library-goals/goal-library/SKILL.md) | Owner selects supported REST or explicitly routed greenfield HDL; FSM must not create new library goals. |
| Development library goals | [hcm.goal-management.development-library-goals.goal-library](../../../goal-management/development-library-goals/goal-library/SKILL.md) | Owner selects supported REST or explicitly routed greenfield HDL; verify development subtype. |
| Fast formulas | [hcm.global-payroll.payroll-tools.fast-formulas](../../../global-payroll/payroll-tools/fast-formulas/SKILL.md) | Require owner to establish supported formula type, payload and execution route; a declared HDL mode alone is insufficient. |
| Effective profile options | [hcm.performance-management.performance-management-common.manage-administrator-profile-values](../../performance-management-common/manage-administrator-profile-values/SKILL.md) | Read exact effective values; only requested configuration changes use the owner workflow. Reverify effective session after changes. |

Template roles, role actions, sections, periods, period questionnaire/eligibility
associations, process-task alerts and due dates are template-owned child records.
Create them in the validated parent/child FSM graph, not as standalone prerequisites.
Lookup codes and capability results are reference evidence, not creatable setup
objects. Copy-from-profile and copy-from-section require complete source content,
correct parent/reference section, compatible rating models and validation of every
copied content reference; never accept a truncated expanded child collection.

## CSV Export, Import, and Validation Workflow

For General/Process creates or changes, run the local
`PT.PREFLIGHT_GENERAL_PROCESS` gate after fresh declared reads and dependency
resolution, before applying defaults or preparing an import archive:

```text
python pillars/hcm/performance-management/performance-template/performance-templates/scripts/validate_general_process.py <ephemeral-preflight-input.json>
```

See [preflight input](ora-resource/ora_input_validation.md#generalprocess-preflight-input)
and [edit gates](ora-resource/ora_design_enforcement.md#general-and-process-edit-gates).
On blocked or needs_verification, stop and report the field, observed restriction
or missing evidence, and next action; do not import to discover a known lock.
Apply locks only to actual requested changes, preserving unchanged locked fields
in the complete FSM graph. Recheck if the request or read evidence changes and
retain all subsequent task/default/archive validation. A wholly unchanged
request needs no import. This gate does not replace the existing read-only REST,
unsupported-deletion, privilege, Data Loader approval or ESS monitoring policies.

For Sections/Content changes, run `PT.PREFLIGHT_SECTIONS_CONTENT` next, using
`scripts/validate_sections_content.py <ephemeral-preflight-input.json>` and the
[Sections/Content input contract](ora-resource/ora_input_validation.md#sectionscontent-preflight-input).
Apply the [field-specific edit gates](ora-resource/ora_design_enforcement.md#sections-and-content-edit-gates)
before archive preparation. New sections and changed child collections must
retain complete membership; omission cannot delete an existing row. Keep the
existing copy-source/reference checks and corrected dependent defaulting.
On blocked or needs_verification stop with the specific reason; rerun after
any documented correction or refreshed evidence. A tab's no_change result does
not discard changes in another tab. Deletion and live REST writes remain disabled.

For Periods creates/changes, run `PT.PREFLIGHT_PERIODS` next with
`scripts/validate_periods.py <ephemeral-preflight-input.json>` and the
[Periods input contract](ora-resource/ora_input_validation.md#periods-preflight-input).
Also run it when parent date/type changes affect existing periods. Use the
owning period's document flag for the [Periods edit gates](ora-resource/ora_design_enforcement.md#periods-edit-gates),
not template-wide in-use/document flags. Stop on blocked or needs_verification
before archive preparation and explain the specific restriction or missing
evidence. Materialize reported default/dependent impacts in the existing
defaulting step, retaining the complete FSM graph and final archive validation.
Defaults are evaluated on an in-memory copy only; this script is not an import
or payload writer. Unchanged fields do not trigger locks. Keep existing lookup,
global name uniqueness, identity, unsupported-deletion and approval safeguards.

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. After preparing the final FSM archive, run the pillar-local CSV archive
   validator against those exact bytes:

   ```text
   python pillars/hcm/performance-management/performance-template/performance-templates/scripts/validate_performance_templates_csv.py <final-fsm-archive.zip>
   ```

   The command accepts either the final ZIP or its extracted folder. A nonzero
   exit blocks the import: correct the reported CSV members and rows, rebuild
   the archive, and restart validation. Do not run it against a comparator or
   an earlier draft, and do not change the archive after it passes; any change
   requires another validation run.
5. Run the offering-wide foreign-key validation gate described in
   [CSV Import Guidance](../../csv_import_guidance.md), using
   `--task-code HRA_MANAGE_PERFORMANCE_TEMPLATES` and a fresh reference bundle
   that declares every applicable document type, process flow, role, section,
   questionnaire, and other external reference tuple.
6. Import the same validated FSM archive with `core.data-loader`.

Apply the offering-wide [CSV Import Guidance](../../csv_import_guidance.md)
when preparing an import archive.

Use this task metadata when invoking those skills:

- Offering: `Performance Management`
- Functional area / Setup Object: `Performance Template`
- Setup task name: `Performance Templates`
- Setup task code: `HRA_MANAGE_PERFORMANCE_TEMPLATES`

## CSV Export Result Summary

After a successful export, inspect every `*.csv` member in the downloaded ZIP
or extracted folder. Count data rows only, excluding the header row, and exclude
non-CSV files. Include this in the final response with comma-formatted counts:

The ZIP contains **<total> total data records** across its CSV files.

| File | Records |
| --- | ---: |
| `<CSV filename>` | `<data-row count>` |

## Execution policy: FSM writes and read-only REST

All Performance Template creation and updates, including every child resource,
use the validated FSM CSV archive workflow above through `core.data-loader`.
REST writes are disabled even when explicitly requested or previously approved.
This includes POST create, PATCH/PUT update, DELETE, upsert, batch mutations,
duplicate/delete actions, and template ESS submission actions. Do not substitute
an ad hoc REST call, generic REST client, provider mutation adapter, or browser
edit for a missing or failed FSM route.

Apply this policy to related setup prepared during template work as well:
document types, Section Definitions, performance roles, and review periods must
use their owning task's validated FSM import workflow. Missing CSV support or an
unsupported effect is an execution-route blocker; record it and stop. FSM import
merges rows, so omitting a row must never be presented as deletion. A deletion
or other unsupported effect requires a separately supported non-REST workflow.

When adding a role to an existing template, do not create a new template-role child by itself.
Collect the intended section membership before any write, then materialize the
role and its section role actions in one validated FSM graph.

Core OAuth, FSM import/export, and ESS job-submission/monitoring services remain
available as declared by their workflows. Their transport does not authorize
writes through the template adapters. Other prerequisite categories use only their
explicit owning-task routes in Dependency orchestration above.

The task-local adapters are read-only:

- `scripts/performance_template_rest.py` allows target-Describe-validated
  collection/item GETs and only the read-only POST actions
  `getFastFormulaList` and `findByAdvancedSearchQuery`.
- `scripts/related_fixture_rest.py` allows declared metadata, reference lookups,
  exact setup-item reads, duplicate probes, and the fixed metadata-validated
  read-only `isProfileV2Enabled` capability action. `setup_preview` and
  `setup_execute` reject all writes before authentication or network access.

See [`ora-resource/ora_rest_execution.md`](ora-resource/ora_rest_execution.md)
and its JSON contract for the read-only allowlist. Both preview and execution
reject writes, including saved previews and approvals from the old contract.
A `mutation: false` label or approval cannot enable a write. Use fresh read
previews for comparison, dependency resolution, and post-import verification.

### Read-only template comparisons

When a user asks which existing templates are suitable starting points or asks
to compare templates, preserve the exact business state returned by the
task-declared reads in the user-facing answer. For every shortlisted template,
state the exact `DateFrom` and `DateTo`, status, template type, `InUseFlag`,
`DocumentExistsFlag`, and `PeriodExistsFlag`, then describe only configuration
differences actually read. Identify requested child areas that were not
inspected. A year, "current," "active through" without the start date, or an
inferred lifecycle description does not replace the exact dates and status.

### Related reference-object metadata and lookup route

Use the allowlisted `ora-resource/related_fixture_routes.json` contract through
`scripts/related_fixture_rest.py`. Metadata is an independent read-only route;
fetch only declared Describe paths and validate the selected environment and
returned resource identity. No prior Describe is required for metadata reads.

Reference lookups must fetch every page and resolve one exact valid match,
including identity, required values, and the route-specific date/status policy. Zero or multiple
matches stop the dependent request. Preserve provider ownership: review periods
belong to Goal Management task `ORA_HRG_MANAGE_REVIEW_PERIODS`; document types,
Section Definitions, and roles belong to their registered Performance Management
tasks. Read-only lookup/Describe metadata never authorizes provider REST CRUD.

For date-sensitive reference selection, follow the
[UI Date Selection Contract](ora-resource/ora_reference_lookups.md#ui-date-selection-contract).
Pass the template dates to the declared range-filtered routes, use the separate
period document-type route for period children, and refresh reference selection
when template dates change.


## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the parent functional-area skill `hcm.performance-management.performance-template` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Post-import verification

After Fusion reports an import as successful, include this clickable verification link in the final result: [Open Performance Templates]({restBaseUrl}/fscmUI/redwood/performance/performance-templates/template-search). Resolve `{restBaseUrl}` from the active target Fusion environment and remove any trailing slash; never hard-code an environment URL. The link lets the user verify the data and must not be opened automatically or used to imply an import succeeded before Fusion reports success.
