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
  - "core.fusion-api.rest-api-client"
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
Resolve target task membership and assignments through the baseline rules in
[reference lookups](ora-resource/ora_reference_lookups.md) before preparing a change. Evaluate column availability and any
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
   application default to resolve identity. Apply the reference lookup rules for
   supplied setup-page evidence or an eligible first-time empty-export baseline.
   Resolve the native parent separately using the header fallback below.

Reconcile supplied identities with current task-scoped evidence too. The Payables
ApplicationId default and documented DFF-code mapping resolve technical inputs;
they do not prove empty assignments or override conflicting metadata. Resolve global/context-
sensitive scope and exact parent contexts within each selected DFF. Keep separate
identities, blueprints and results for multi-DFF requests while following the
authoritative task-package format. Export inspection is a workflow handoff,
not a newly implemented metadata service.

### Create request with no assignments in the export

Run the [first-time empty-export rule](ora-resource/ora_reference_lookups.md)
automatically for an unambiguous request to add a new global segment or context
when the export has zero assignments for the selected DFF. This also applies
when the DFF code was supplied, and when context-sensitive segments reference
a context being created in the same design. The user can ask to add a segment
without specifying that this is a first-time setup. An omitted parent row on
its own does not establish an empty assignment baseline.

When the rule resolves the baseline, show a draft blueprint with the assumption
and the values that can be resolved. Use the established target environment,
the documented Payables mapping and the seed header references if needed.
Show any unresolved design fields, including the value set and display control,
in the draft and ask for the remaining inputs together. If the segment data type
is still needed, show the column as pending and explain which column the
documented default would propose for a supported type.

If the export also omits the parent, show the selected DFF's seed header
references. Return the draft
from available evidence while the Oracle Run Book is pending. Follow the project
prevalidation and Run Book gates before any import handoff.

## Native parent metadata defaults

Use the exact exported Name and Segment Separator when the selected parent
is present. If the export omits the parent, use the seeded Name listed here
for the exact DFF code and resolve its saved Segment Separator using the
[reference lookup rules](ora-resource/ora_reference_lookups.md).
The catalog lists seeded names and descriptions for all 19 documented Payables
DFFs. An empty description string represents an explicitly blank seeded value.

```json
{
  "application_id": "200",
  "names": {
    "AP_INVOICES": "Invoices",
    "AP_INVOICE_LINES": "Invoice Lines",
    "AP_INVOICE_DISTRIBUTIONS": "Invoice Distributions",
    "AP_HOLDS": "Invoice Holds",
    "AP_PAYMENT_SCHEDULES": "Invoice Payments",
    "AP_CHECKS": "Payment Information",
    "AP_DISTRIBUTION_SETS": "Distribution Sets",
    "AP_DISTRIBUTION_SET_LINES": "Distribution Lines",
    "AP_DISCOUNT_OFFERS_ASSIGN": "Discount Offers Assignment",
    "AP_TERMS_B": "Payment Terms",
    "AP_TERMS_LINES": "Payment Terms Details",
    "AP_AGING_PERIODS": "Aging Periods",
    "AP_AGING_PERIOD_LINES": "Aging Period Lines",
    "AP_OTHER_PERIODS": "Periods for Payables modules",
    "AP_OTHER_PERIOD_TYPES": "Period Type for Payables modules",
    "AP_AWT_TAX_RATES": "Withholding Tax Rates",
    "AP_TAX_CODES": "Tax Codes",
    "AP_INVOICES_INTERFACE": "Invoice Gateway Header",
    "AP_INVOICE_LINES_INTERFACE": "Invoice Gateway Lines"
  },
  "descriptions": {
    "AP_INVOICES": "Fields for invoice details on the invoice page.",
    "AP_INVOICE_LINES": "Fields for invoice lines details on the invoice lines region.",
    "AP_INVOICE_DISTRIBUTIONS": "Fields for invoice distributions on the invoice distributions region.",
    "AP_HOLDS": "Fields for hold details on invoices.",
    "AP_PAYMENT_SCHEDULES": "Fields for Payment details on invoices, payments, and payment schedules pages.",
    "AP_CHECKS": "",
    "AP_DISTRIBUTION_SETS": "Fields for distribution sets details on the distribution set page.",
    "AP_DISTRIBUTION_SET_LINES": "Fields for distribution details on the distribution set lines region.",
    "AP_DISCOUNT_OFFERS_ASSIGN": "Fields for discount offers assignment on discount offers",
    "AP_TERMS_B": "",
    "AP_TERMS_LINES": "Fields for payment term line details on the payment terms lines region.",
    "AP_AGING_PERIODS": "Fields for aging period details on the aging period page.",
    "AP_AGING_PERIOD_LINES": "Fields for aging period details on the aging period lines region.",
    "AP_OTHER_PERIODS": "",
    "AP_OTHER_PERIOD_TYPES": "",
    "AP_AWT_TAX_RATES": "Fields for withholding tax rates details on the withholding tax rates region.",
    "AP_TAX_CODES": "Fields for tax details on the tax code region.",
    "AP_INVOICES_INTERFACE": "Fields for invoice details on the invoice interface header page.",
    "AP_INVOICE_LINES_INTERFACE": "Fields for invoice lines in the invoice interface lines region."
  }
}
```

Label these names and descriptions as seed defaults in the blueprint. The registered DFF
header Name is read-only, including during first-time segment or context
setup. Label the Name as exported or seeded in the blueprint.
Preserve unrequested fields in the exported parent row, including explicit blanks.
When the export omits the parent, read Segment Separator in the authorized
Fusion setup UI or obtain its exact saved value from the user for the selected
DFF and environment. When reading Segment Separator in the UI, also capture
the full saved Description, including an observed blank. Show the source of
each value and keep the ZIP pending until the saved Segment Separator is available.
Reject header rename requests and candidate rows that differ
from the resolved parent. The DFF header Description is optional and editable.
Show the seeded Description as a reference when requested or when the current
value is unavailable. Use it in the package only when the user explicitly
requests the seeded value for that DFF. An explicit request to restore a blank
seeded value is a clear. Include the header Description column and its matching metadata when at least
one selected DFF has a requested Description update. The shared column must
contain a resolved value for every included parent row. Use each DFF's exact
explicitly requested value when supplied, including an explicit clear or seed
restore. For other included DFFs, and for an update requested without an
explicit value, read the full saved Description in the authorized setup UI.
Preserve an observed blank and stop before packaging if a required Description
could not be verified. If no selected DFF requests a Description update, omit
the column and its matching metadata. Description is then optional read-back
evidence.

## Update only the DFF header

Accept explicit requests to update Description, Delimiter (Segment Separator),
or both on one or more existing Payables DFFs. A Delimiter replacement must be a
single nonblank character. Resolve the exact task, environment and
registered parent using the [reference lookup rules](ora-resource/ora_reference_lookups.md).
Show the current saved values, their sources, and the requested values in
the blueprint. Compare a requested Delimiter with the saved value.
Preserve Name and all unrequested header values. If the entire request only
changes Delimiter, omit the Description column and its metadata entries. A requested Delimiter
change can also accompany a context or segment operation. For header-only
requests, skip context, segment, storage and value-set checks.

Use the [header-only package workflow](references/parent-metadata-and-package.md)
to prepare one native parent row per selected DFF in a shared CSV and
headers-only files for all other CSV
members. Use the shared FSM import workflow through Data Loader and wait for
the approved import result. When Data Loader returns, continue with this
Payables post-import workflow.

After a successful import, check the FSM ProcessLog for each selected parent
and verify the exact saved headers using a fresh export or the same saved
header evidence route. Compare each included Description with its reviewed
package value, including an explicitly requested blank or the UI value used
for preservation. Verify each Name against the package when returned by the
fresh export. Compare each preserved or requested Segment Separator with the
saved result. Report any unavailable or differing read-back per DFF
alongside the import result.

Once the saved header is verified, complete a header-only request whose
scope ends at import. Enter the core deployment workflow only if the user
also requests deployment, with separate deployment approval.

## Parent metadata and native parent rows

Before package preparation, run the declared
[parent metadata and package workflow](references/parent-metadata-and-package.md).
Preserve existing parent metadata from the current export or the authoritative
current-header evidence described in the package workflow. Keep the seed values
distinct from current target metadata in the blueprint and preview.
Include the required native parent row even for an export-omitted DFF, and run
`scripts/prepare_native_parents.py` to check every child foreign-key group before
Data Loader handoff. A parent-key or skipped-target warning prevents deployment,
even when the data-set badge says Succeeded.

Include the resolved `BIEnabledFlag` in the blueprint, package preview, and
native segment CSV. Apply the [Payables defaulting rules](ora-resource/ora_defaulting_rules.md)
for new rows and preserve the verified flag on updates without a requested BI change.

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
  confirmation for metadata absent from the task export. Unresolved DFF
  selection blocks the blueprint. Resolve assignment coverage when required
  by the requested context or segment operation.
- Core delegates export to shared.setup-export.task-level-export and approved
  FSM CSV import to core.data-loader. Retain Data Loader validation, Task Hook,
  preview and exact-artifact approval. Apply shared setup/reference validation
  when selected by the project workflow.
- When deployment is in scope, follow core deployment for the same DFF after
  verified import success, with separate operation approval and status handling.
  For header-only requests, follow the post-import workflow in
  [Update only the DFF header](#update-only-the-dff-header). Report import,
  deployment and verification independently. Do not deploy after a failed or
  uncertain import or automatically replay an uncertain write.

Changing DFF values on Payables transactions or setup-object records is outside
this flexfield-definition setup task.
BI reporting configuration beyond the segment flag, sandbox, SQL-default and
additional product-specific requests require a supported workflow and evidence.
Do not invent executors or claim that ordinary import completes those operations.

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
Payables availability policy above. The read-only setup UI lookup is limited
to saved header evidence for the selected DFF.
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
