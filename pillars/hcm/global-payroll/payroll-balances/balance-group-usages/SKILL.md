---
skill_id: "hcm.global-payroll.payroll-balances.balance-group-usages"
name: "Balance Group Usages Setup Task Guidance"
description: "Prepare and validate Balance Group Usage Create, Update, and single-file HDL Delete operations, automatically resolving the usage format and complete child scope."
layer: "pillar"
pillar: "HCM"
offering: "Global Payroll"
functional_area: "Payroll Balances"
functional_area_code: "ORA_PAYROLL_BALANCES"
task_code: "ORA_PAY_MANAGE_BALANCE_GROUP_USAGES"
task_name: "Balance Group Usages"
parent_skill_id: "hcm.global-payroll.payroll-balances"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "HDL"
businessObject: "Balance Group Usage"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM global payroll pillar team"
version: "0.3.1"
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
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
  - "core.fusion-api.rest-api-client"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/global-payroll/payroll-balances/balance-group-usages/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/global-payroll/payroll-balances/balance-group-usages/current/"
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
    - "11.13.27.01.0 or later"
side_effects: []
required_privileges: []
---

# Balance Group Usages Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Balance Group Usages` under `Payroll Balances`.

## Setup Task Skill Contract

- task_code: `ORA_PAY_MANAGE_BALANCE_GROUP_USAGES`
- task_name: `Balance Group Usages`
- parent_skill_id: `hcm.global-payroll.payroll-balances`
- pillar: `HCM`
- offering: `Payroll`
- functional_area: `Payroll Balances`
- functional_area_code: `ORA_PAYROLL_BALANCES`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Minimum Release Availability

This task requires the exact target environment's current release to be
**11.13.27.01.0 or later**, inclusive. Before every task-specific operation,
including balance and reference reads, metadata requests, sample generation,
export, validation, preparation, preview, or import, execute BGU.LOOKUP_RELEASE
and BGU.CHECK_RELEASE from the compiled ora-resource graph. The lookup contract
is owned by ora-resource/ora_reference_lookups.md; eligibility policy is owned
by ora-resource/ora_design_enforcement.md.

A lower release makes the task unavailable. Missing, invalid, or failed release
verification blocks execution. Both paths stop at BGU.RELEASE_BLOCKED; no waiver,
alternate route, or registry-readiness override may bypass eligibility.
Informational help may explain availability without executing the task. This
controls FSCR task availability and does not change Fusion server-side API
permissions.

## Usage

Use this skill when creating, updating, deleting through HDL, planning, sequencing, exporting, importing, or validating setup data for `Balance Group Usages` under `Payroll Balances`.

## Setup Task Metadata

- Task name: `Balance Group Usages`
- Task code: `ORA_PAY_MANAGE_BALANCE_GROUP_USAGES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`

## CSV Export, Import, and Validation Workflow

First pass the Minimum Release Availability gate for the exact target environment.

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Global Payroll`
- Functional area / Setup Object: `Payroll Balances`
- Setup task name: `Balance Group Usages`
- Setup task code: `ORA_PAY_MANAGE_BALANCE_GROUP_USAGES`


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

## Preserve supplied field-value pairs

Preserve each supplied key and its literal value. A documented same-field label
alias such as Usage Code to BalanceGroupUsageCode is allowed; assigning that
value to GroupUsageName, replacing underscores with spaces, changing case, or
using a similar export name as the code is not. Unknown or ambiguous mappings
and missing fields require the user's correction or explicit mapping.

A failed code lookup does not authorize interpreting the value as a name.
A supplied name does not authorize filling a code field unless the user requests
or approves that resolution. Metadata-defined reference-ID resolution retains
the supplied input separately. Only a documented same-key source mapping can
establish code identity or absence from a source-column comparison. An explicit
user-supplied code/name association is handled separately below; it never
relabels a name column as a code column. These rules apply to Create, Update, Delete,
and status analysis and supersede earlier automatic fallback/copying defaults.

### Usage code and name may identify the same record

BalanceGroupUsageCode and GroupUsageName are distinct fields and may differ.
A difference in their text is not itself an identity conflict. If the user
explicitly states that a supplied code and a supplied name identify the same
usage in the selected LDG, retain that association for this task. Resolve exactly
one current record by that exact name and LDG, obtain its format and complete
child evidence, and preserve the original code in HDL. Do not demand matching
name/code strings or ask again for an already supplied association. Conflicting
server evidence, duplicate names, or incomplete scope still require resolution.
This does not make an export name column a code column or authorize automatic
space/underscore conversion. Use [the identity association rules](ora-resource/ora_reference_lookups.md#explicit-code-and-name-association).

### Additional usage lookup criteria

When BalanceGroupCode and FormatType are supplied or verified for the selected
usage, retain them as additional exact match criteria alongside LDG and the
usage code/name association. They narrow the record search; they do not change
the target metadata's HDL user-key definition or become mandatory inputs for
all deletions. Use [additional criteria and linked usage IDs](ora-resource/ora_reference_lookups.md#additional-match-criteria-and-linked-usage-id)
to retrieve BalGrpUsageId through the confirmed full group/usage lookup when
available. Report the resolved ID separately from the supplied code. A successful
lookup is not a new authorization to retry a previously failed load.

## Balance Group reference intake

For Create or Update, verify the supplied LegislativeDataGroupName and exact
BalanceGroupCode against the selected environment. Delete uses its own identity
rules and does not require a create-only balance-group reference.

1. Verify one exact accessible LDG and retain its exact name and ID.
2. Verify the supplied BalanceGroupCode by exact comparison with BaseGroupName
   under the documented balance-group lookup. Preserve the supplied code.
3. Zero, incomplete, or ambiguous code matches block preparation. Do not retry
   that same value as a GroupName or substitute a different code.
4. Name-to-code resolution requires an explicitly supplied balance-group name
   and explicit authorization for that mapping. Resolve one applicable identity,
   retain the original name and returned code separately, and do not overwrite
   a conflicting supplied code. Never use GroupUsageName as the balance-group name.

The direct lookup includes exact LDG, matching legislation-wide, and applicable
global groups. Collapse identical repetitions by BalanceGroupId and apply scope
precedence. A setup export is not required when the documented lookup establishes
the exact supplied code or an explicitly authorized name-to-code resolution.

Use [the reference lookup rules](ora-resource/ora_reference_lookups.md).
Reference verification is not load approval.

## Mapping-complete HDL Create and Update

Support parent-only TABLE and parent-plus-item MATRIX sources through the normal
core.data-loader session. Once required values map to target-supported fields,
generate and validate the exact source and continue automatically through the
frozen preview to submission. Ask only for unresolved mappings, missing required
business values, or actual conflicting input; reuse an already established exact
mapping rather than asking again.

For MATRIX, require every requested item's BalanceDimensionCode, SourceType and
Position, and preserve them exactly. Perform a reference lookup only when its
confirmed contract can answer the supplied key. If an optional dimension-code
lookup or position-runtime precheck is unavailable, record it as deferred to
Fusion's import/load validation and continue; do not require authoring a new
lookup or a user waiver first. Normal target schema, action, datatype and source
shape validation still apply. A complete lookup proving an invalid reference is
a correction issue, not an unavailable check. Do not infer codes from names,
renumber positions or create placeholder IDs. The absence of local prechecks
never establishes successful creation.

Treat a phrase such as static sort order inside Description as description text.
Do not invent a ReportSortCode, create a sort, or ask for sort settings unless
sorting configuration is actually requested. Delete scope/order checks remain
unchanged. A skill-editing request alone does not authorize an external load;
when this update steers an already active HDL request, resume that authorized
request after completing the update, without another confirmation.

## Sorting HDL

The current environment's new-sort convention uses identical SortName and
ReportSortCode and requires successful loading of that exact source before
dependent BGU submission. This convention does not authorize copying between
fields or rewriting the user's values.

- Preserve SortName and ReportSortCode independently as supplied. If one is
  missing, request it or obtain explicit authorization to use one exact value
  for both. Never fill the missing counterpart automatically.
- If both supplied fields differ, preserve both and explain the current
  environment's reference constraint; resolve it with the user before preparation.
- Validate method, level, order, and supported item identities. Name and Value
  sorting require no ReportSortItem rows; Static Order requires validated items.
- Confirm terminal success for every expected sort in the exact approved source,
  with no applicable errors, before dependent BGU submission using its identical
  supplied/explicitly approved ReportSortCode and verified LDG.
- Reusing an existing sort uses a confirmed reference lookup when available.
  If only optional lookup mechanics are unavailable and its supplied code maps
  completely, record reference validity as deferred to Fusion; do not ask for
  a waiver. Do not rename it, force code/name equality, invent an ID, or use an
  unrelated load as proof. A known invalid lookup result still needs correction.
- If a reference still fails, inspect stored code/ID and LDG through a confirmed
  read contract before any correction or retry. No silent substitutions.

See [input validation](ora-resource/ora_input_validation.md),
[dependency readiness](ora-resource/ora_dependency_readiness.md), and
[design enforcement](ora-resource/ora_design_enforcement.md).

## Standard HDL Delete

Delete is supported alongside Create and Update through core.data-loader. Read [Delete input and action validation](ora-resource/ora_input_validation.md#delete-input-and-action-validation), [Delete evidence and lookup scope](ora-resource/ora_reference_lookups.md#delete-evidence-and-lookup-scope), [Delete dependency order](ora-resource/ora_dependency_readiness.md#delete-dependency-order), [Delete design rules and combined example](ora-resource/ora_design_enforcement.md#delete-design-rules), and [Delete errors and loader handoff](ora-resource/ora_error_handling.md#delete-errors-and-loader-handoff).

- An explicit HDL Delete request authorizes the required metadata reads, exact-record lookups, necessary task-scoped setup-data export, native source generation, validation and submission. Ask only for an unresolved mapping, identity, access or required input after the declared lookup routes.
- LegislativeDataGroupName and BalanceGroupUsageCode are sufficient business inputs for prompt-driven usage deletion. Resolve the current FormatType and complete child set automatically with resolve_existing_usage_state; do not require the user to say MATRIX or supply derived child values. A supplied keyed source retains its listed scope.
- Enter BGU.VALIDATE_DELETE and confirm DELETE support, supported attributes and a complete selected key for each included component against target metadata. Do not impose create-only balance-group, format, sort or dimension-creation requirements.
- Default to one native BalanceGroupUsage.dat and one loader submission for the selected usage. Include every verified BalanceGroupUsageItem DELETE first, followed by the BalanceGroupUsage DELETE in the same file. For each child include LegislativeDataGroupName, the selected parent key, SourceType, Position and BalanceDimensionCode. Preserve supported requested columns even when they are not key attributes.
- Preserve actual positions and literal HDL values. Resolve export encodings through confirmed mappings or proven prior HDL values in the same environment/reference context; retain raw and HDL values separately. A missing mapping is a lookup issue, not a reason to omit SourceType or Position.
- With complete evidence of zero children, generate only the parent section in that same single-file workflow. A TABLE label alone does not prove zero children. Never fabricate child rows, parent MERGE rows, IDs or source-system keys.
- Interpret “children first, then parent” as the combined file layout by default. Do not turn those words or generic HDL instruction-order guidance into a requirement for two loads or a pre-submission post-child export. File layout does not itself promise runtime processing order.
- Use separate child and parent loads only when the user explicitly requests separate submissions or a verified BGU-specific requirement mandates them; record the selecting instruction or evidence. In that separate-stage mode, require terminal child success, no applicable errors and fresh complete zero-child evidence before releasing the parent. Never automatically retry a failed or uncertain write.
- Generate the actual native source deliverable after identity, scope, field mapping and DELETE-key validation. Report its path; a proposed source is not a generated file.
- Validate the complete combined source in one standard core.data-loader session with the selected task context. Freeze its preview and release that exact session automatically under the explicit HDL request without another approval question. Preserve captured native bytes, section order and columns. Generate-only requests stop at the source.
- Report generation, validation, accepted submission and completed deletion distinctly. A skill-edit request alone does not authorize a live load or resubmission.

## Implementation Notes

Use the parent functional-area skill `hcm.global-payroll.payroll-balances` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
