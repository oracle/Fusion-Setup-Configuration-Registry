---
skill_id: "erp.financials.payables.manage-invoice-holds-and-releases"
name: "Manage Invoice Holds and Releases Setup Task Guidance"
description: "Plans, builds, validates and reconciles create and update packages for Manage Invoice Holds and Releases under Payables."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Payables"
functional_area_code: "FIN_PAYABLES_DEPLOYED"
task_code: "AP_MANAGE_INVOICE_HOLDS_AND_RELEASES"
task_name: "Manage Invoice Holds and Releases"
parent_skill_id: "erp.financials.payables"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "configuration_blueprint"
  - "offline_task_package"
  - "comparison_only_report"
  - "scoped_recovery_plan"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
  - "core.data-loader.task-hook"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/payables/manage-invoice-holds-and-releases/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/payables/manage-invoice-holds-and-releases/current/"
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
  - "Writes local setup blueprints, previews, candidate ZIPs, validation reports and recovery artifacts under the selected project workspace."
  - "Delegates approved Fusion imports to core.data-loader and Task Hook; the task adapter makes no network calls."
required_privileges: []
---

# Manage Invoice Holds and Releases Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Invoice Holds and Releases` under `Payables`.

## Setup Task Skill Contract

- task_code: `AP_MANAGE_INVOICE_HOLDS_AND_RELEASES`
- task_name: `Manage Invoice Holds and Releases`
- parent_skill_id: `erp.financials.payables`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Payables`
- functional_area_code: `FIN_PAYABLES_DEPLOYED`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Task-specific readiness and resource contract

<!-- fscr-supported-operations: create, update -->
<!-- fscr-update-fields: AP_HOLD_CODE::UserUpdateableFlag, AP_HOLD_CODE::ExternalDescription, AP_HOLD_CODE::HoldInstruction, AP_HOLD_CODE::WaitBeforeNotifyDays, AP_HOLD_CODE::ReminderDays, AP_HOLD_CODE::InitiateWorkflowFlag, AP_HOLD_CODE::UserReleaseableFlag, AP_HOLD_CODE::InactiveDate, AP_HOLD_CODE::PostableFlag, AP_HOLD_CODE::DspDescription -->

The task-owned profile holds-definition-create-and-updates-v4 normalizes, builds,
validates and reconciles create and supported update packages. It defines setup
hold/release codes; transactional invoice hold application or release belongs to
another workflow. The single package entity is AP_HOLD_CODE at
/ApprovalCodeVO/ApprovalCodeVORow, matched by exact HoldLookupCode. Supporting
lookups and accounting consumers are not additional task entities.

Allow Accounting accepts Yes or No, serialized as PostableFlag Y or N. Do not
offer code X as a user option; preserve it only as an unchanged exported value
when the request omits that field, under Input Validation.

The adapter runs offline. The declared workflow owns fresh identity checks,
Data Loader approval and execution. Status checks and reconciliation are requested
follow-up or conditional failure, uncertain-outcome and recovery steps. A valid
preview does not authorize an import or establish saved values.

### Rule ownership and read order

Load the resources in this order; each owns the detailed rules named below.

1. [Input validation](ora-resource/ora_input_validation.md): required fields,
   accepted values, optional clears, date handling and full-row CSV validation.
2. [Design enforcement](ora-resource/ora_design_enforcement.md): operation scope,
   existing-row update restrictions, pre-import field combinations and import processing.
3. [Dependency readiness](ora-resource/ora_dependency_readiness.md): task/package
   prerequisites, importer semantics and declared workflow readiness.
4. [Reference lookups](ora-resource/ora_reference_lookups.md): exact identity,
   type label/code mapping and embedded lookup behavior.
5. [Defaulting rules](ora-resource/ora_defaulting_rules.md): create defaults and
   explicit-input precedence.
6. [Error handling](ora-resource/ora_error_handling.md): diagnostics, handoff
   disclosures, process results, optional reconciliation and recovery.

### Preparation and handoff

1. For updates, follow the check order under Design Enforcement's
   [Update Restrictions](ora-resource/ora_design_enforcement.md#update-restrictions)
   before suggesting corrected values. Use the task adapter and catalog to
   validate the selected operation and prepare only the requested rows.
   Keep original inputs, applied defaults,
   sourceDrivenEffects and accountingEffects distinct
   in provenance. Show supporting lookup maintenance notices separately from
   requested text changes, including when a full-row update preserves description.
2. Validate the candidate package before handoff through the CSV workflow below.
   Enforce the design-owned pre-import consistency rules. Reject conflicting
   supplied values; derive only omitted dependent values. Lookup/accounting
   processing requires disclosure, not proof of setter order or saved state.
3. For an execution request, complete Data Loader preflight for the final ZIP,
   then use the [Task Hook](../../../../../core/data-loader/task-hook/SKILL.md)
   at handoff to resolve the compiled registry. Read its returned execution guide
   and source rules, require a current ready plan, and evaluate applicable nodes
   in prerequisite and transition order. Report missing evidence at the affected
   node; do not override readiness. Preparation-only requests stop before handoff.
4. Follow core.data-loader through accepted initiation and report its response.
   Do not automatically poll, export or reconcile afterward. Use the selected
   follow-up workflow when requested or required for a failed, uncertain or
   recovery operation; apply ora_error_handling.md to those outcomes.

Create and update have separate contracts. This adapter does not support
overriding a failed field-validation rule through implementor acceptance.
Apply its declared validation and preservation controls before handoff. The
runtime, catalog, tests and hash-bound campaign determine technical readiness;
report create and update readiness separately.

Financials / Payables is the selected authoring context. Other catalog placements
under Student Management and Procurement do not authorize cross-offering writes.
The owner_team field identifies the repository maintenance owner. Required
product reviewers are the Payables Pillar Lead or SME and an FSCR core reviewer.

### Maintenance

scripts/fsm_task_adapter.py and e2e-adapter.json are the tracked task
implementation. The developer [test catalog](../noship/tests/manage-invoice-holds-and-releases/e2e-test-catalog.json)
and regression tests reside in the Payables noship test bundle. The local
scripts/fsm_package_runtime.py is a thin
bridge to the task-owned package primitives.
Package [the local primitives script](scripts/fsm_package_primitives.py) with this
task. It owns package parsing, structural validation, candidate assembly,
comparison, safe publication and CLI diagnostics. This task extends its isolated
namespace with field validation,
date serialization, lookup/accounting disclosures and recovery rules. These local
calls do not load environment configuration, authenticate, upload or initiate a load.
Core Data Loader and Task Hook retain live execution and approval ownership.
Preserve these boundaries during regeneration.

Use `python3 scripts/fsm_task_adapter.py --help` from this task folder for the
task CLI. It binds e2e-adapter.json and applies the Holds business rules; other
contract paths are rejected. The lower-level primitives CLI requires an explicit
--contract and does not replace the task adapter's validation. Package the
complete task-owned scripts and follow
[package prerequisites](ora-resource/ora_dependency_readiness.md#package-and-runtime-prerequisites).

After changing the adapter, wrapper or primitives, run
`python3 -m unittest discover -s ../noship/tests/manage-invoice-holds-and-releases/tests`
from this task folder. The noship bundle is developer-only and is not required
by the runtime. CLI outputs must use new, distinct paths
inside --workspace (the current directory by default); reports cannot overwrite
inputs or existing artifacts.
Candidate ZIPs are published only after independent validation. Reconciliation
returns COMPARISON_ONLY for matching values, with persistenceVerified=false;
the selected workflow establishes the export's acquisition and freshness.
Full-row Holds imports perform supporting lookup maintenance even when visible
values match, so scalar equality alone does not suppress an explicitly requested
candidate.
Compile ora-resource/ora_rule_registry.json after changing canonical rule tables.

Use the [contract guide](references/contract-guide.md) to resolve local rule
identifiers in the descriptor and emitted receipts. These identifiers select
the applicable task rules; they do not certify execution outcome or saved values.

## EBS Migration to Fusion

Before processing this migration, read and apply the
[Common EBS Migration Rules](../SKILL.md#common-ebs-migration-rules).

This workflow migrates setup definitions through
`AP_MANAGE_INVOICE_HOLDS_AND_RELEASES`; transactional holds and AME
invoice-approval rules are outside its scope.

### Source XML structure

Read every record within the nested XML tags
`ApprovalCodesAM` → `HoldCodesVO` → `HoldCodesVO`; the outer `HoldCodesVO` tag
is a collection, and each inner `HoldCodesVO` tag represents one record.
Inventory actual hold/release keys, types, populated/empty fields,
duplicate keys and unsupported values.
Do not silently discard additional fields or malformed records.

### XML tag-to-CSV mapping

#### Hold and release codes — `AP_HOLD_CODE.csv`

| EBS XML tag | Fusion CSV field | Treatment |
| --- | --- | --- |
| `HoldLookupCode` | `HoldLookupCode` | Preserve the exact key and case. |
| `HoldType` | `HoldType` | Preserve the canonical code; verify UI creation eligibility for new definitions. |
| `Description` | `DspDescription` | Map to the lookup-backed description, not ExternalDescription. |
| `UserReleaseableFlag` | `UserReleaseableFlag` | Same-name mapping; existing field rules apply. |
| `UserUpdateableFlag` | `UserUpdateableFlag` | Same-name mapping; existing field rules apply. |
| `PostableFlag` | `PostableFlag` | Y/N input only; an X-to-N conversion requires the agreed user decision. |
| `InactiveDate` | `InactiveDate` | Same-name mapping; existing field rules apply. |
| `ExternalDescription` | `ExternalDescription` | Same-name mapping; existing field rules apply. |
| `HoldInstruction` | `HoldInstruction` | Same-name mapping; existing field rules apply. |
| `InitiateWorkflowFlag` | `InitiateWorkflowFlag` | Same-name mapping; existing field rules apply. |
| `ReminderDays` | `ReminderDays` | Same-name mapping; existing field rules apply. |
| `WaitBeforeNotifyDays` | `WaitBeforeNotifyDays` | Same-name mapping; existing field rules apply. |

### Excluded fields

| Source field / XML tag | Reason | Treatment or decision required |
| --- | --- | --- |
| None defined | No blanket source-field exclusion is defined for this migration. | Inventory supplied tags; resolve unsupported or unknown fields before including affected records. Do not silently discard values. |

### Data transformations

A blank or absent optional EBS element is not a request to clear a target value.
For updates omit it from requested changes and preserve the target baseline,
except for dependent changes explicitly included in the reviewed decision.
For creates leave optional blanks omitted, disclose normal create defaults and
derived values, and resolve missing required inputs; never turn blank flags or
days into N or zero. Do not use an invalid supplied value as an omission default.
Do not invent audit values, platform/seed fields or additional CSV headers.

#### Legacy Allow Accounting X — all hold types

Detect exact `PostableFlag=X` for every source type, not only release reasons.
Use the actual affected count and show the affected codes:

> We found {count} records with Allow Accounting set to X. Would you like us
> to change these values to N (No), leave the affected records pending and
> continue with the others, or pause for review?

Offer convert, leave affected records pending and continue with the others, or
pause for review. Only an explicit conversion selection supplies N to the
adapter. Never silently convert X, silently omit a supplied X to invoke the N
create default, or submit X as explicit input. Do not normalize other invalid
spellings into an approved X conversion. Existing target X may be preserved on
an otherwise eligible update by omitting that field; this is not conversion.

Converting X to N requires the user's selection; it does not establish that the
values are equivalent in every runtime path. Changing an existing target X still
requires update eligibility and has no automatic reverse candidate that writes X.

#### Release-code Yes settings and dependent effects

For creates of the five release types listed in
[Design Enforcement](ora-resource/ora_design_enforcement.md#update-restrictions), detect either
`UserReleaseableFlag=Y` or `PostableFlag=Y`. Count Yes conflicts separately from
X-only records, without double-counting a record in the Yes group. Ask:

> For release codes, Allow Manual Release and Allow Accounting cannot be set to
> Yes. We found {count} release codes with one or both settings set to Yes. Would
> you like us to change these settings to No, leave these records pending and
> continue with the others, or pause for review?

Apply this create policy only after classifying the operation. Do not rewrite
valid Yes values on other hold types. X-to-N approval does not authorize changing
a separate manual-release Y, and release-Yes approval does not authorize an X
conversion unless the same review explicitly includes it.

When the proposed effective manual-release/routing values require routing N or
blank instruction/notification/reminder values under Design Enforcement, show
all those changes in the same preview and obtain the decision for the complete
proposal. In particular, a populated instruction with blank routing is not a
universal deletion rule: distinguish create consistency, an unchanged retained
instruction, and a requested update. Never enable routing or remove source text
silently. After approval, pass the reviewed corrections to the ordinary adapter;
derive only omitted outcomes allowed by its contract.

### Data validation

Use a fresh exact-task target export and the existing identity workflow to
classify creates, existing-row updates, matching values and conflicts. No implicit
upsert. Existing keys/types cannot be changed; update eligibility uses baseline
flags, not proposed new flags. Matching visible values alone do not prove that a
requested full-row import has no lookup maintenance effects.

#### Validate source types against the target before import

For new definitions, use the verified type choices available in the Fusion UI
when creating hold and release codes as the migration allowlist. Keep hold and
release creation choices distinct, with their UI labels and verified canonical
codes. Record the applicable Fusion release, UI task/create flow, verification
date and evidence source with the list. Reuse that documented list while it
remains applicable; a REST lookup is not required and must not be called to
build or validate this migration type list. Fusion still performs its own
import-time checks.

The UI creation list has not yet been verified in this skill. Do not fill it
from memory, the sample EBS file, the five restricted release types, or types
seen in existing target records. Existing/system definitions can contain types
that are unavailable when creating a new definition. If the list or a label's
canonical code is unverified, keep the affected creates unresolved before
candidate approval. Obtain the missing UI evidence without inventing mappings.
A verified release-specific creation list belongs in the migration guidance;
sample record names, counts and one-off exceptions do not.

Show the verified UI creation choices and compare each distinct proposed create
type by its exact canonical code. Report a customer-facing table with source
type, affected codes/count, compatibility (accepted, unsupported, or unresolved)
and proposed action. Inventory existing definitions separately: preserve their
types and apply the ordinary update rules, rather than rejecting an existing
system type solely because it is absent from the UI create list. Accepted means
eligible under the documented creation choices, not complete row validation or
guaranteed import success.

For unsupported create types, ask whether to select an appropriate verified UI
type, leave affected records pending and continue with the others, or pause for
review. Explain the business meaning of proposed replacements; never choose a
type by spelling similarity or silently replace a source type. Apply approved
mappings to the normal field and combination checks, including release rules.
An unresolved list supplies no replacement choices until the UI evidence is
available. Record the decision and recheck resulting included create types
against the verified list before package approval.

Offline adapter success checks type shape and local combinations only; it does
not establish UI creation eligibility. Record the migration check separately in
the task validation evidence. Do not defer it to the live import.

### User decisions and unresolved records

Batch related questions and combine overlapping changes into one consistent
per-record decision. Show business labels alongside source and target field names.

#### Restricted existing Fusion settings and other unresolved input

Show differing EBS/target settings that cannot be changed through this task and
ask whether to keep the Fusion settings and continue, leave affected records
pending and continue with the others, or pause for review. Keeping target values
means omitting the restricted requested changes; it does not waive validation
or certify those source values migrated. Record every retained difference.
Do not change updateability first to evade a baseline restriction. Apply the
same review discipline to duplicate keys, type conflicts, missing required data,
invalid domains or unknown mappings; do not guess corrected values or offer an
unsupported update as an executable choice.

Report retained target differences as well as pending records in the migration
result.

### Import and verification

This guidance produces a reviewed design for the existing task adapter without
relaxing its field rules. Use a separate candidate
and current exact-task template/baseline through the existing normalization,
build and independent validation workflow, then normal Task Hook and Data Loader
approval. Mapping decisions do not authorize import. Preserve original artifacts,
unrelated target rows and omitted values; disclose lookup/accounting effects.
Follow the task's existing initiation, conditional follow-up and recovery rules.
Never equate offline comparison with persistence or report pending source records
as migrated. No direct database, transactional invoiceHolds or standalone lookup
mutation route is introduced.

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `Payables`
- Setup task name: `Manage Invoice Holds and Releases`
- Setup task code: `AP_MANAGE_INVOICE_HOLDS_AND_RELEASES`
## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `configuration_blueprint`
- `offline_task_package`
- `comparison_only_report`
- `scoped_recovery_plan`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the parent functional-area skill `erp.financials.payables` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

Reuse the selected project's existing requirements, decisions and artifacts before
requesting the same information again. Keep exports under project/{project_id}/exports
and generated designs, candidates and reports under the declared task artifact path.
Register durable artifacts through core.project-mgmt.artifact-registry-manager
using the project artifact contract. Use core.project-mgmt.project-state-manager
to update only the declared affected state and record each run, including failed
or partial outcomes with diagnostics. Use core.project-mgmt.artifact-version-manager
for new major versions; obtain confirmation before a minor replacement. The local
CLI requires fresh output paths and does not register artifacts or overwrite an
existing version on the caller's behalf. The selected workflow owns those steps.
