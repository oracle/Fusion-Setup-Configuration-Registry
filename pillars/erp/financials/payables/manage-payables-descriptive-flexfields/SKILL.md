---
skill_id: "erp.financials.payables.manage-payables-descriptive-flexfields"
name: "Manage Payables Descriptive Flexfields Setup Task Guidance"
description: "Plans Payables DFF context and segment changes across transaction, setup, and interface tables and delegates baseline export, design validation, approved FSM CSV import, and deployment to the shared core DFF workflow."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Payables"
functional_area_code: "FIN_PAYABLES_DEPLOYED"
task_code: "AP_MANAGE_PAYABLES_DESCRIPTIVE_FLEXFIELDS"
task_name: "Manage Payables Descriptive Flexfields"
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
version: "0.1.5"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "fusion_environment_context"
  - "dff_task_context"
  - "dff_segment_or_context_specification"
  - "execution_options"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
  - "resolved_dff_blueprint"
  - "validation_result"
  - "execution_result"
  - "diagnostics"
  - "audit_summary"
depends_on:
  - "core.fusion-api.apps-common.descriptive-flexfields"
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
uses_core:
  - "core.fusion-api.apps-common.descriptive-flexfields"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/payables/manage-payables-descriptive-flexfields/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/payables/manage-payables-descriptive-flexfields/current/"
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
  - "Persists project blueprints, validation results, and execution evidence."
  - "Delegates read-only baseline export and value-set checks, approved FSM CSV import, and separately approved DFF deployment to the declared core workflows."
required_privileges:
  - "Fusion privileges required by the selected task export, value-set lookup, Data Loader import, and DFF deployment workflows"
---

# Manage Payables Descriptive Flexfields Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Payables Descriptive Flexfields` under `Payables`.

## Setup Task Skill Contract

- task_code: `AP_MANAGE_PAYABLES_DESCRIPTIVE_FLEXFIELDS`
- task_name: `Manage Payables Descriptive Flexfields`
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

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Payables Descriptive Flexfields` under `Payables`.

## Setup Task Metadata

- Task name: `Manage Payables Descriptive Flexfields`
- Task code: `AP_MANAGE_PAYABLES_DESCRIPTIVE_FLEXFIELDS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## Payables DFF Scope and Selection

Route Payables transaction, setup-object and interface DFF setup requests
through [Apps Common Descriptive Flexfields](../../../../../core/fusion-api/apps-common/descriptive-flexfields/SKILL.md).
Identify the intended business object and table using the inventory below.
The FSM task code, DFF code and storage table name are different identities;
default an omitted ApplicationId to `200` for Payables-owned DFFs. Derive an
unambiguous DFF code from the table mapping below without asking the user to
repeat it. Preserve explicit identities and resolve conflicts with Payables
scope; never relabel unrelated export rows as application 200. Record this as
`Defaulted — Payables application identity`, not independently read metadata.

### Documented Payables DFF tables

The following base and interface tables document user DFF storage in their
column metadata. Each table link supplies its column definitions.
Use these documented codes to resolve an unambiguous requested business object.
Confirm target task membership and current assignments through the current-data
export or supplied current setup-page evidence before preparing a change. Evaluate column availability and any
exported usage metadata under the Payables Column Selection Override below.

| Business object / documented DFF name | Storage table | Documented DFF code |
| --- | --- | --- |
| Invoices — invoice headers | [AP_INVOICES_ALL](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/apinvoicesall-11088.html) | `AP_INVOICES` |
| Invoice Lines | [AP_INVOICE_LINES_ALL](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/apinvoicelinesall-11082.html) | `AP_INVOICE_LINES` |
| Invoice Distributions | [AP_INVOICE_DISTRIBUTIONS_ALL](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/apinvoicedistributionsall-11074.html) | `AP_INVOICE_DISTRIBUTIONS` |
| Invoice Holds | [AP_HOLDS_ALL](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/apholdsall-11070.html) | `AP_HOLDS` |
| Invoice Payments — scheduled payments / invoice installments | [AP_PAYMENT_SCHEDULES_ALL](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/appaymentschedulesall-11099.html) | `AP_PAYMENT_SCHEDULES` |
| Payment Information — payment headers | [AP_CHECKS_ALL](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/apchecksall-11177.html) | `AP_CHECKS` |
| Distribution Sets | [AP_DISTRIBUTION_SETS_ALL](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/apdistributionsetsall-11117.html) | `AP_DISTRIBUTION_SETS` |
| Distribution Lines — distribution-set lines | [AP_DISTRIBUTION_SET_LINES_ALL](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/apdistributionsetlinesall-11114.html) | `AP_DISTRIBUTION_SET_LINES` |
| Discount Offers Assignment — supplier assignments to discount offers | [AP_DISCOUNT_OFFERS_ASSIGN](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/apdiscountoffersassign-11196.html) | `AP_DISCOUNT_OFFERS_ASSIGN` |
| Payment Terms | [AP_TERMS_B](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/aptermsb-11135.html) | `AP_TERMS_B` |
| Payment Terms Details | [AP_TERMS_LINES](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/aptermslines-11143.html) | `AP_TERMS_LINES` |
| Aging Periods | [AP_AGING_PERIODS](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/apagingperiods-11111.html) | `AP_AGING_PERIODS` |
| Aging Period Lines | [AP_AGING_PERIOD_LINES](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/apagingperiodlines-11108.html) | `AP_AGING_PERIOD_LINES` |
| Periods for Payables modules | [AP_OTHER_PERIODS](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/apotherperiods-11256.html) | `AP_OTHER_PERIODS` |
| Period Type for Payables modules | [AP_OTHER_PERIOD_TYPES](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/apotherperiodtypes-11253.html) | `AP_OTHER_PERIOD_TYPES` |
| Withholding Tax Rates | [AP_AWT_TAX_RATES_ALL](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/apawttaxratesall-11264.html) | `AP_AWT_TAX_RATES` |
| Tax Codes | [AP_TAX_CODES_ALL](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/aptaxcodesall-11265.html) | `AP_TAX_CODES` |
| Invoice Gateway Header | [AP_INVOICES_INTERFACE](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/apinvoicesinterface-11053.html) | `AP_INVOICES_INTERFACE` |
| Invoice Gateway Lines | [AP_INVOICE_LINES_INTERFACE](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/apinvoicelinesinterface-11044.html) | `AP_INVOICE_LINES_INTERFACE` |

### Table-specific ordinary DFF storage ranges

Apply these
table-specific bounds rather than treating core's generic family ranges as
available on every Payables table. Each row's source is its table link above.
`Not Available` means no columns in that family are available under the documented
bounds for that table; require verified target metadata before selecting one.

| Storage table | Character | Number | Date | Date Time |
| --- | --- | --- | --- | --- |
| `AP_INVOICES_ALL` | `ATTRIBUTE1`–`ATTRIBUTE15` | `ATTRIBUTE_NUMBER1`–`ATTRIBUTE_NUMBER5` | `ATTRIBUTE_DATE1`–`ATTRIBUTE_DATE5` | Not Available |
| `AP_INVOICE_LINES_ALL` | `ATTRIBUTE1`–`ATTRIBUTE15` | `ATTRIBUTE_NUMBER1`–`ATTRIBUTE_NUMBER5` | `ATTRIBUTE_DATE1`–`ATTRIBUTE_DATE5` | Not Available |
| `AP_INVOICE_DISTRIBUTIONS_ALL` | `ATTRIBUTE1`–`ATTRIBUTE15` | `ATTRIBUTE_NUMBER1`–`ATTRIBUTE_NUMBER5` | `ATTRIBUTE_DATE1`–`ATTRIBUTE_DATE5` | Not Available |
| `AP_HOLDS_ALL` | `ATTRIBUTE1`–`ATTRIBUTE15` | Not Available | Not Available | Not Available |
| `AP_PAYMENT_SCHEDULES_ALL` | `ATTRIBUTE1`–`ATTRIBUTE15` | `ATTRIBUTE_NUMBER1`–`ATTRIBUTE_NUMBER5` | `ATTRIBUTE_DATE1`–`ATTRIBUTE_DATE5` | Not Available |
| `AP_CHECKS_ALL` | `ATTRIBUTE1`–`ATTRIBUTE15` | `ATTRIBUTE_NUMBER1`–`ATTRIBUTE_NUMBER5` | `ATTRIBUTE_DATE1`–`ATTRIBUTE_DATE5` | Not Available |
| `AP_DISTRIBUTION_SETS_ALL` | `ATTRIBUTE1`–`ATTRIBUTE15` | Not Available | Not Available | Not Available |
| `AP_DISTRIBUTION_SET_LINES_ALL` | `ATTRIBUTE1`–`ATTRIBUTE15` | Not Available | Not Available | Not Available |
| `AP_DISCOUNT_OFFERS_ASSIGN` | `ATTRIBUTE1`–`ATTRIBUTE20` | `ATTRIBUTE_NUMBER1`–`ATTRIBUTE_NUMBER5` | `ATTRIBUTE_DATE1`–`ATTRIBUTE_DATE5` | Not Available |
| `AP_TERMS_B` | `ATTRIBUTE1`–`ATTRIBUTE15` | Not Available | Not Available | Not Available |
| `AP_TERMS_LINES` | `ATTRIBUTE1`–`ATTRIBUTE15` | Not Available | Not Available | Not Available |
| `AP_AGING_PERIODS` | `ATTRIBUTE1`–`ATTRIBUTE15` | Not Available | Not Available | Not Available |
| `AP_AGING_PERIOD_LINES` | `ATTRIBUTE1`–`ATTRIBUTE15` | Not Available | Not Available | Not Available |
| `AP_OTHER_PERIODS` | `ATTRIBUTE1`–`ATTRIBUTE15` | Not Available | Not Available | Not Available |
| `AP_OTHER_PERIOD_TYPES` | `ATTRIBUTE1`–`ATTRIBUTE15` | Not Available | Not Available | Not Available |
| `AP_AWT_TAX_RATES_ALL` | `ATTRIBUTE1`–`ATTRIBUTE15` | Not Available | Not Available | Not Available |
| `AP_TAX_CODES_ALL` | `ATTRIBUTE1`–`ATTRIBUTE15` | Not Available | Not Available | Not Available |
| `AP_INVOICES_INTERFACE` | `ATTRIBUTE1`–`ATTRIBUTE15` | `ATTRIBUTE_NUMBER1`–`ATTRIBUTE_NUMBER5` | `ATTRIBUTE_DATE1`–`ATTRIBUTE_DATE5` | Not Available |
| `AP_INVOICE_LINES_INTERFACE` | `ATTRIBUTE1`–`ATTRIBUTE15` | `ATTRIBUTE_NUMBER1`–`ATTRIBUTE_NUMBER5` | `ATTRIBUTE_DATE1`–`ATTRIBUTE_DATE5` | Not Available |

Character columns are documented as `VARCHAR2(150)`, except `ATTRIBUTE15` on
`AP_INVOICES_ALL` and `AP_INVOICES_INTERFACE`, which is `VARCHAR2(1000)`.
The Number family uses `NUMBER`; the Date family uses `DATE`. Do not interpret
a Date column as Date Time storage or use `GLOBAL_ATTRIBUTE*` as an extension
of the ordinary Character range.

Use these documented storage bounds and type/length definitions with the
current task's segment assignments to evaluate column availability under the
override below. Separate column-registration or usage metadata is not a
prerequisite when the task does not supply it. If available target metadata
contradicts this inventory or identifies another usage with incompatible
storage, resolve and record the target-specific bounds before defaulting;
do not ignore an evidenced incompatibility or assume the inventory covers
additional tables.

For [flexfield usages](https://docs.oracle.com/en/cloud/saas/financials/26d/fafcf/flexfield-usages.html),
Oracle identifies the first registered table as the primary usage; other usages
can share the segment setup. Capture every evidenced usage table for each selected
DFF, including additional usages absent from this documentation inventory.
Audit tables ending in `_`, views and temporary tables are not separate setup
targets. Interface storage does not by itself establish a separate setup target
or permission to load transaction values.

Keep ordinary DFFs (`ATTRIBUTE*`) distinct from localization/global DFFs
(`GLOBAL_ATTRIBUTE*`) and project flexfields. Supplier and supplier-site DFFs
belong to their owning setup tasks even when exposed in Payables analytics.
In particular, `AP_PAYMENT_SCHEDULES` describes installments despite its
documented name "Invoice Payments".

Use the active project's confirmed environment, positive task sequence, exact
task code/name, Financials (XLE_FINANCIALS_JUR) and Payables
(FIN_PAYABLES_DEPLOYED). Recheck eligibility and both export/import support
flags through core's declared export workflow.

When the user does not know the DFF code:

1. Obtain a current-data export for this exact FSM task through core's shared
   task-level export route and its normal prerequisites. Do not require a guessed
   DFF code merely to request a task baseline.
2. Inspect actual exported metadata/records for distinct application/DFF pairs.
   Retain source-member/row evidence; do not assume fixed member names or infer
   business-object levels from similar codes or labels.
3. Present evidenced candidates and documented business-object labels for an
   unambiguous selection at each requested level.
4. When selected-DFF rows are omitted, use the documented mapping and Payables
   application default to resolve identity, and derive parent fields under
   Native parent metadata defaults below. Use supplied current setup-page
   evidence for task membership and assignment coverage. Do not navigate a
   browser or invent a metadata API; missing assignment evidence remains a gap.
   Ask only for unresolved business scope or assignment evidence, not technical
   identifiers or parent Name, Description and Delimiter.

Reconcile supplied identities with current task-scoped evidence too. The Payables
ApplicationId default and documented DFF-code mapping resolve technical inputs;
they do not prove empty assignments or override conflicting metadata. Resolve global/context-
sensitive scope and exact parent contexts within each selected DFF. Keep separate
identities, blueprints and results for multi-DFF requests while following the
authoritative task-package format. Export inspection is a workflow handoff,
not a newly implemented metadata service.

## Native parent metadata defaults

For a selected DFF whose parent row is absent from the current export, derive
Name from the exact matching row in Documented Payables DFF tables above: take
the business-object label before ` — `, retaining its case and meaningful words.
Derive Description from that Name and use the declared Delimiter below.
The following machine-readable rules are the authority for the package helper:

```json
{
  "application_id": "200",
  "name_source": "inventory_label_before_em_dash",
  "description_template": "Fields for {Name} details.",
  "delimiter": "."
}
```

For `AP_DISCOUNT_OFFERS_ASSIGN`, this yields Name `Discount Offers Assignment`,
Description `Fields for Discount Offers Assignment details.`, Delimiter `.`.
Label these values `Derived — Payables SKILL.md parent metadata defaults`,
not observed target metadata. Include them in the normal reviewed blueprint
and import preview. Derived parent fields may update the existing DFF's header.
When a current exported parent exists, preserve its actual values instead,
including explicitly blank Description or Delimiter; do not replace them with
these defaults. Missing or ambiguous inventory mappings block derivation.

## Parent metadata and native parent rows

Before package preparation, run the declared
[parent metadata and package workflow](references/parent-metadata-and-package.md).
Preserve existing parent metadata from the current export; when omitted, derive
Name, Description and Delimiter from Native parent metadata defaults above.
Do not ask the user for these fields, use a browser fallback, improvise values
outside these rules or invent a metadata API.
Include the required native parent row even for an export-omitted DFF, and run
`scripts/prepare_native_parents.py` to check every child foreign-key group before
Data Loader handoff. A parent-key or skipped-target warning prevents deployment,
even when the data-set badge says Succeeded.

## Payables Column Selection Override

For this task, retain core's highest-assigned-column-plus-one default and its
prohibition on filling earlier gaps. Constrain the result to the table-specific
storage ranges above.
This Payables guidance overrides core's requirement for separate registered-
column and usage-metadata evidence for this task; it changes no Oracle
registration metadata. All other core defaults and mandatory validations
still apply.

### Column availability without separate registration metadata

Apply this availability policy to defaulted and explicitly supplied columns,
for both segment creation and updates. When the current task export does not
supply separate DFF column-registration or usage metadata, treat a column
within the documented table-specific range as available if it is compatible
with the resolved data type/length and has no conflicting assignment in the
applicable scope. Do not ask the user to confirm registration, usage metadata
or column availability, and do not block blueprint completion, package
preparation or the core handoff solely because that metadata is absent.

Record the basis as
`Available — Payables task-export assignment check and documented storage bounds`.
A successfully retrieved current-data export with no conflicting assignment
is sufficient for this policy; a failed export, template-only export or missing
segment-assignment members is not evidence of an unused column. Check all
relevant assignments, including disabled and proposed segments, and honor
explicit restrictions in any metadata the task does provide. An update that
retains its existing column does not conflict with its own matched row.
Context-only creation requires no storage-column availability check.

### Default column selection

Apply the following selection algorithm only to a new segment whose
`ColumnName` was omitted:

1. Resolve the exact application/DFF pair, data type and global or named-context
   scope from the current task-scoped baseline.
2. Build the occupied-column set for the same application/DFF. For a new global
   segment, include all global and all context-sensitive segment assignments
   across every context. For a new context-sensitive segment, include global
   assignments and assignments in its exact parent context. Apply any exported
   restrictions on reuse across other contexts; absent separate registration
   or usage metadata, apply the availability policy above without requesting
   user confirmation. Include disabled
   segments, disabled contexts and earlier proposed segments. Reserve proposed
   assignments across scopes so a proposed global column cannot collide with a
   proposed context-sensitive column.
3. Within the resolved data-type family and relevant occupied-column set,
   calculate the highest assigned suffix numerically and propose that suffix
   plus one. Start at `1` when there are no assignments in that family. Check
   the result against the documented table-specific bounds. Do not wrap around, fill an earlier
   gap, invent a higher column, switch data types or free a column by disabling,
   deleting or changing an existing segment.
4. If the next column exceeds a supported range or is otherwise unavailable,
   show `ColumnName: Pending resolution`, state the highest assignment, computed
   next column and supported limit, and request an explicit column decision.
   Stop package preparation until the decision passes the support, compatibility
   and scope-conflict checks. Do not silently select an earlier gap. Missing
   segment-assignment coverage still requires a complete current-data export;
   distinguish that failure from absent column-registration or usage metadata,
   which does not block under the availability policy above.
5. Show an in-range selected column as
   `Defaulted — core next-column rule with Payables table-specific bounds`
   in the blueprint, with baseline member/row references for occupied columns,
   relevant scopes and the selection rationale. Pass the
   resolved `ColumnName` and provenance explicitly to core so it validates this
   selection without applying its omitted-column default again.

Preserve an existing segment's column on update unless a supported column change
is explicitly requested. Validate an explicitly supplied column against the same
support, compatibility and scope-conflict checks; do not replace it silently.
This override does not change `SequenceNumber` defaulting, value-set checks,
candidate validation or import/deployment approval requirements.

For a synthetic example, with documented Character columns `ATTRIBUTE1` through
`ATTRIBUTE15` and highest assignment `ATTRIBUTE6`, propose `ATTRIBUTE7` if
available. With highest assignment `ATTRIBUTE15`, the calculation yields
`ATTRIBUTE16`; report that it exceeds the limit and request a column decision,
even if `ATTRIBUTE7` through `ATTRIBUTE9` are unassigned. Do not automatically
fill those gaps or assign `ATTRIBUTE16`.

## Core Workflow Handoff

Delegate common behavior to core's
[defaulting rules](../../../../../core/fusion-api/apps-common/descriptive-flexfields/references/defaulting-rules.md)
and [mandatory validations](../../../../../core/fusion-api/apps-common/descriptive-flexfields/references/validations.md),
except for the explicit Payables `ColumnName` override above.

The task's [ora-resource registry](ora-resource/ora_rule_registry.json) and
source rule files define task-specific validation and handoff checks. Apply
these checks with the Payables override, then delegate common DFF processing,
approved import and deployment to the core workflow.

- Pass exact task context, selected application/DFF, operation, design, baseline
  evidence and candidate reference as applicable. Match update targets exactly
  and preserve omitted values and unrelated configuration through core checks.
- Core owns blueprint preparation, remaining defaults, value-set checks, column
  checks and candidate validation; pass this task's resolved column and override
  provenance as explicit inputs, including the Payables availability policy.
  Do not reintroduce a registration/usage-metadata blocker or request user
  confirmation for metadata absent from the task export. Other missing required
  evidence, such as unresolved DFF selection, parent metadata or segment-assignment coverage,
  still blocks preparation.
- Core delegates export to shared.setup-export.task-level-export and approved
  FSM CSV import to core.data-loader. Retain Data Loader validation, Task Hook,
  preview and exact-artifact approval. Apply shared setup/reference validation
  when selected by the project workflow.
- Only after verified import success, follow core deployment for the same DFF
  with separate operation approval and status handling. Report import,
  deployment and verification independently. Do not deploy after a failed or
  uncertain import or automatically replay an uncertain write.

Changing DFF values on Payables transactions or setup-object records is outside
this flexfield-definition setup task.
BI, sandbox, SQL-default and additional product-specific requests require a
supported workflow and evidence; do not invent executors or claim that ordinary
import completes those operations.

## Persistence and Diagnostics

Return core's blueprint, validation, execution results and sanitized findings
to the active project workflow. Register artifacts and record runs and token
usage through the declared project services. Keep exports under
project/{project_id}/exports/ and credentials, tokens and sensitive setup rows
out of repository guidance.

Preserve core failure classifications and safe next steps. Distinguish missing
input/metadata, denied access, process failure and pending verification. If a
required core capability or evidence source is unavailable, report the gap and
stop, except for absent column-registration or usage metadata handled by the
Payables availability policy above. Do not fall back to browser navigation.
Parent metadata derivation does not establish task membership, empty scopes,
assignment coverage, registration or usage metadata.

## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`
- `fusion_environment_context`
- `dff_task_context`
- `dff_segment_or_context_specification`
- `execution_options`

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`
- `resolved_dff_blueprint`
- `validation_result`
- `execution_result`
- `diagnostics`
- `audit_summary`

## Implementation Notes

Use the parent functional-area skill `erp.financials.payables` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
