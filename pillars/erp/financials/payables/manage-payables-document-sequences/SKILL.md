---
skill_id: "erp.financials.payables.manage-payables-document-sequences"
name: "Manage Payables Document Sequences Setup Task Guidance"
description: "Prepares and validates Payables document sequence definitions and application-level, Business Unit, Ledger or Legal Entity assignments with Manual or Automatic methods; routes approved FSM imports through Data Loader and verifies saved setup by export."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Payables"
functional_area_code: "FIN_PAYABLES_DEPLOYED"
task_code: "AP_MANAGE_PAYABLES_DOCUMENT_SEQUENCES"
task_name: "Manage Payables Document Sequences"
parent_skill_id: "erp.financials.payables"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: "FND_APP_DOCSEQ"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "0.1.15"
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
uses_core:
  - "core.fusion-api.fsm-rest-client"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/payables/manage-payables-document-sequences/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/payables/manage-payables-document-sequences/current/"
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
side_effects:
  - "Writes task plans and validation evidence under the selected project workspace."
  - "Delegates authorized task exports to the shared exporter and approved native FSM imports to core.data-loader; performs no direct setup writes."
# Operation-specific access requirements are documented under Required Privileges.
required_privileges: []
---

# Manage Payables Document Sequences Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Payables Document Sequences` under `Payables`.

## Setup Task Skill Contract

- task_code: `AP_MANAGE_PAYABLES_DOCUMENT_SEQUENCES`
- task_name: `Manage Payables Document Sequences`
- parent_skill_id: `erp.financials.payables`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Payables`
- functional_area_code: `FIN_PAYABLES_DEPLOYED`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: `FND_APP_DOCSEQ`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Payables Document Sequences` under `Payables`.

## Setup Task Metadata

- Task name: `Manage Payables Document Sequences`
- Task code: `AP_MANAGE_PAYABLES_DOCUMENT_SEQUENCES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: `FND_APP_DOCSEQ`

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y`. Use the following scope and qualification
checks when routing task setup data work:

1. Read the [determinant-to-object mapping](ora-resource/ora_reference_lookups.md#export-object-mapping)
   and resolve whether the user needs this generic task package or a complete
   inventory across determinant scopes. Revalidate the required task/object pairs
   through `core.fusion-api.fsm-rest-client` under the selected project workflow.
2. Follow [FSM export approval](#fsm-export-approval) before routing the selected
   tasks through `shared.setup-export.task-level-export`. The project router
   coordinates the selection and approval. A request for all determinant scopes
   includes Manage Payables Document Sequences, Manage Document Sequences,
   Manage Ledger Document Sequences, Manage Legal Document Sequences, and
   Manage Business Unit Document Sequences unless the user narrows the scope.
   For a generic-task-only request, do not add the common or
   determinant-specific exports. Manage Document Sequences is common
   application-level coverage only; it has no write contract in this skill. For
   the common task and common ledger/legal/BU tasks, qualify the requested
   Payables application filter before reporting Payables-only results.
3. For populated setup values, use the shared skill's explicit data-export mode.
   Inspect package metadata, application scope, root/child objects and row counts
   against the requested determinant coverage. The generic task can complete
   successfully while omitting ledger/legal-entity/business-unit sequences.
   Return a partial inventory when coverage is missing or unverified; a missing
   name or an empty assignment CSV does not establish absence in Fusion.
4. Validate setup data with `shared.validation.setup-data-validator` and references
   with `shared.validation.reference-data-validator`. Apply the
   [scoped uniqueness and reporting policy](ora-resource/ora_design_enforcement.md#scoped-uniqueness-and-reporting)
   to fresh target definitions across applicable applications and determinant
   scopes. Require assignment evidence when the operation needs assignment,
   overlap or preservation checks. Missing enterprise/seed-set columns alone
   do not block package validation; disclose unrestricted uniqueness separately.
5. Apply the [operation qualification](ora-resource/ora_design_enforcement.md#operation-qualification)
   for the requested action. Select the [definition-create route](ora-resource/ora_reference_lookups.md#definition-create-routing)
   independently from numbering Type: the generic create contract covers
   Automatic, while native BU definition-only creation supports Automatic,
   Gapless and Manual. Use [generic assignment and definition updates including field clears](ora-resource/ora_reference_lookups.md#generic-payables-writes),
   and [BU assignment and definition operations](ora-resource/ora_reference_lookups.md#business-unit-writes).
   Application-level, Ledger, Legal Entity and BU assignment creation on an existing Automatic definition supports
   an explicitly requested Manual or Automatic transaction-creation method with
   EndDate omitted; follow the [assignment contract](ora-resource/ora_reference_lookups.md#manual-or-automatic-assignment-with-enddate-omitted).
   A definition-only create on either route requires no assignment; BU scope
   alone does not require a specific BU identity or determinant value. Apply
   [Required Privileges](#required-privileges), current reference and conflict
   checks, then use the active project's `core.data-loader` session for immutable
   preview and contextual approval. A source export or approval for a different package does not approve a new write.
6. After an approved import, use Core status/error retrieval and retain the
   applicable FSM ProcessLog. Follow [FSM export approval](#fsm-export-approval)
   for the fresh exact-task populated export and
   compare every supplied definition value, requested settings and unchanged
   baseline. Report unexported fields separately. No automatic retry, deletion,
   reset or reseed is permitted after a failed or uncertain write.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `Payables`
- Setup task name: `Manage Payables Document Sequences`
- Setup task code: `AP_MANAGE_PAYABLES_DOCUMENT_SEQUENCES`

These identity values apply to the generic Payables task only. For a separately
selected determinant-specific export, resolve that task's own metadata and
project output path; do not send the Payables task code with another object's
assumed schema.

### FSM export approval

Before starting a new FSM export, ask for approval using only the selected FSM
task display names from the [export object mapping](ora-resource/ora_reference_lookups.md#export-object-mapping).
For a single task, use this form:

> Approve exporting **Manage Ledger Document Sequences**?

For multiple tasks, ask “Approve exporting these FSM tasks?” followed by a
bulleted list of their names. Include each selected sequence task and any
requested or required reference export, such as Manage Document Sequence
Categories. Wait for the user's reply.

Use one approval for the displayed batch. If the router already presented those
exact exports and received approval, use that decision. A determinant choice,
blueprint approval, or import approval does not authorize an export. On a
partial approval, submit only the approved tasks and report any coverage gaps.
If the user declines or has not answered, leave the proposed jobs unsubmitted.
Ask before adding jobs or changing the environment, mode, or filters. A fresh
post-import verification export also requires approval. Checking an existing
process follows the shared exporter's polling and timeout instructions.

## Assignment-Creation Scope

Creating assignments is supported for **application-level**, **Business Unit**, **Ledger** and
**Legal Entity** document-sequence determinants. Each scope supports the
**Manual** (`M`) and **Automatic** (`A`) assignment methods. These methods
describe transaction creation and are independent of the definition's
Automatic, Gapless or Manual numbering Type.

Application-level assignments use the generic Payables task with DocSeqWS,
an included empty DeterminantValue and no ledger, legal entity or BU identity.
Use the selected scope's native FSM package and
[assignment contract](ora-resource/ora_reference_lookups.md#supported-assignment-scopes-and-methods).
The qualified Manual/Automatic import pattern uses an existing Automatic
definition and supports an omitted EndDate. Retain reference, overlap,
Core validation, exact-package approval and independent readback checks.
Assignment setup support does not depend on proving runtime invoice numbering;
review ledger policy when applicable without treating missing BU coverage in
older product guidance as an unsupported-assignment finding.

## Definition-Create Scope

Numbering Type, determinant scope and assignment presence are independent.
The generic Payables task with DocSeqWS supports the application-level,
Automatic definition-only create contract. The native BU task with DocSeqBUWS
supports BU-scoped definition-only creation for Automatic A, Gapless G and
Manual M. Follow the selected [route and field contract](ora-resource/ora_reference_lookups.md#definition-create-routing)
and [BU create contract](ora-resource/ora_reference_lookups.md#bu-definition-create-contract).
Preserve the requested numbering Type and apply its own field/default rules;
do not default InitialValue for Manual.

| Behavior | Contract |
|---|---|
| Entire AuditTableName column omitted | Supported when no audit setting is requested; saved export value may be empty. Do not demand a table or invent a fallback. |
| StartDate | Use yyyy/MM/dd and compare saved readback independently. |
| EndDate and TableName omitted | Supported for the qualified create pattern; saved export values may be empty. |
| WHO/history inputs omitted | System-managed creation/update history is not user input. |
| DbSequenceName omitted | System-generated; not exposed by the generic export, but exposed by the BU export. |

The effective input contract still requires Name, ApplicationId, ModuleId, Type,
StartDate and the two flags, with only the documented creation defaults applied.
Resolve application/module references in the target; do not copy another
environment's identifiers. Preserve exact native package metadata and member
names, omit generated fields, and include no assignment data rows for a
definition-only request. Omission means removing the column, not supplying a
blank cell or the literal `NULL`.

For existing Automatic definitions, use the route-specific write contracts
above. On the generic route an explicit empty definition `EndDate` or
`AuditTableName` cell clears the value. Verify it in a fresh export. Other fields,
numbering types and routes require evidence for the requested operation.

## Determinant-Specific FSM Operations

This skill supplies the guidance for generic, Ledger, Legal Entity and Business
Unit document-sequence export/import requests. It does not invoke or require
separate determinant-specific pillar skills. Select the FSM task code from the
[explicit task and package contracts](ora-resource/ora_reference_lookups.md#determinant-fsm-task-and-package-contracts).

| Selected scope | FSM task code |
|---|---|
| Generic / application-level | AP_MANAGE_PAYABLES_DOCUMENT_SEQUENCES |
| Common application-level coverage (export only) | FND_MANAGE_DOCUMENT_SEQUENCES |
| Ledger | ORA_FND_MANAGE_DOCUMENT_SEQUENCES_LEDGER |
| Legal entity | ORA_FND_MANAGE_DOCUMENT_SEQUENCES_LEGAL |
| Business unit | ORA_FND_MANAGE_DOCUMENT_SEQUENCES_BU |

1. Resolve each requested scope and verify its exact task/object relationship.
   Follow [FSM export approval](#fsm-export-approval) for data and template jobs.
   Export populated records through `shared.setup-export.task-level-export`
   with that scope's `--task-code` and explicit data mode. Obtain schema-only
   packages through the same service's template mode when needed. The common
   application-level task is export-only evidence: do not route its archive to
   `core.data-loader` as a Payables write.
2. Evaluate this skill's references, inputs, defaults and design rules against
   the selected scope. Resolve application/module, category and determinant
   references in the target; check parent/application consistency, current
   name collisions and assignment overlaps before preparing a candidate.
3. Retain the selected task's native `ASM_SETUP_CSV_METADATA.xml`, service,
   CSV member names and parent/child hierarchy. Use its exact selector field.
   Do not relabel a Ledger/Legal/BU archive as a generic Payables import.
4. Pass the native package to `core.data-loader` under the selected project's
   active Run Book, using its real task context and canonical sequence. The
   Run Book task association and the archive's FSM task/service are distinct:
   keep both unchanged and visible to validation. Never fabricate a context,
   suppress task guidance or change a task code to bypass a Core binding error.
5. Evaluate the captured package with this skill's rule resources, then follow
   Core's immutable preview/approval, upload, initiation and status workflow.
   A missing determinant-specific pillar skill is not an execution prerequisite;
   an actual schema, reference, access, Core binding or approval failure is.
6. Obtain export approval for the readback, then re-export the same selected FSM task in the target and independently compare
   intended definitions, assignments and preserved baseline. Keep per-package
   results separate and reconcile uncertain outcomes before any new write.

These instructions select the matching backend task through native package
metadata and shared/Core services. They do not make the generic backend process
other determinant objects. Determinant-specific live import qualification is
limited to its documented operation contract; the generic create pattern does not certify every
scope, operation, Run Book association or production target.

## Required Privileges

Privilege checks depend on the requested operation; local planning alone does
not require Fusion access.

- **Task UI access:** `FND_APP_MANAGE_DOCUMENT_SEQUENCE_PRIV` — Manage Application
  Document Sequence — grants access to the Manage Payables Document Sequences
  task flow.
- **FSM CSV import REST access:** Before routing an import to `core.data-loader`,
  verify that the executing identity has `ASM_SUBMIT_IMPORT_SETUP_DATA_PROCESS_PRIV`
  — Submit Import Setup Data Process — or an alternative grant through
  `ASM_SETUP_AND_MAINTENANCE_PRIV` — Setup and Maintain Applications — or
  `ASM_SUBMIT_EXPORT_SETUP_DATA_PROCESS_PRIV` — Submit Export Setup Data Process.
  These are alternative grants to `setupTaskCSVImports`; do not require all three.

REST resource access does not establish complete downstream authorization or
write readiness. Qualify any additional business-object or data-access checks
for the selected operation and target environment. Do not treat the UI privilege
as a confirmed additional CSV import prerequisite. Preserve the remaining
writable-contract, assignment and independent-readback gates. Return access
failures through the selected Core workflow; do not submit an import to test
privileges.

## Resource Read Order and Readiness

1. [Input validation](ora-resource/ora_input_validation.md)
2. [Reference lookups and export object mapping](ora-resource/ora_reference_lookups.md)
3. [Dependency readiness](ora-resource/ora_dependency_readiness.md)
4. [Creation defaults](ora-resource/ora_defaulting_rules.md)
5. [Design enforcement and operation qualification](ora-resource/ora_design_enforcement.md)
6. [Error handling](ora-resource/ora_error_handling.md)
7. [Compiled task-rule registry](ora-resource/ora_rule_registry.json)

The reference resource owns the verified package shapes, matching rules and
saved-state checks. The compiled registry is ready for normal planning.
Target access, visibility, conflict checks and exact-package approval still
apply to each execution. At runtime follow the
[Data Loader task-rule execution guide](../../../../../core/data-loader/references/task-rule-registry-execution.md)
and its explicit readiness-override mechanism when applicable. Re-evaluate the
exact requested operation and do not extend another execution's exception or
approval. A registry, successful job or documentation change alone does not
establish current target readiness. Preserve existing project skill revisions
and approvals until their owning workflow explicitly refreshes them.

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

Use the parent functional-area skill `erp.financials.payables` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
