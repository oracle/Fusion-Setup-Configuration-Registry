---
skill_id: "erp.financials.intercompany.manage-intercompany-transaction-types"
name: "Manage Intercompany Transaction Types Setup Task Guidance"
description: "Plans, reads, compares and validates Intercompany transaction types, routes exports through shared workflows, and hands native FSM creates and explicit updates to Core Data Loader with task-owned readiness and native-check disclosures."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Intercompany"
functional_area_code: "FIN_INTERCOMPANY_DEPLOYED"
task_code: "FUN_MANAGE_INTERCOMPANY_TRANSACTION_TYPES"
task_name: "Manage Intercompany Transaction Types"
parent_skill_id: "erp.financials.intercompany"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "0.4.5"
inputs:
  - "implementation_objective"
  - "project_context"
  - "fusion_environment_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "core.auth.fusion-oauth-authentication"
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
  - "core.data-loader.task-hook"
  - "core.fusion-api.rest-api-client"
uses_core:
  - "core.auth.fusion-oauth-authentication"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/intercompany/manage-intercompany-transaction-types/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/intercompany/manage-intercompany-transaction-types/current/"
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
  - "Delegates authorized reference reads and native FSM package operations to governed shared/Core workflows."
  - "Persists sanitized validation and Core-approved evidence under the selected project."
required_privileges:
  - "Export Import Functional Setups User and task-specific setup privileges for delegated live operations."
---

# Manage Intercompany Transaction Types Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Intercompany Transaction Types` under `Intercompany`.

## Setup Task Skill Contract

- task_code: `FUN_MANAGE_INTERCOMPANY_TRANSACTION_TYPES`
- task_name: `Manage Intercompany Transaction Types`
- parent_skill_id: `erp.financials.intercompany`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Intercompany`
- functional_area_code: `FIN_INTERCOMPANY_DEPLOYED`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Branch Execution Contract

Use [the Intercompany Data Loader handoff](../references/data-loader-handoff.md)
for preflight, rule evaluation, preview, approval-envelope persistence and
immutable-artifact submission on this branch. Task resources own domain rules;
Core owns execution and approval. These tasks use native FSM packages and GET
reference reads, with no ApplCore write operation.

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Intercompany Transaction Types` under `Intercompany`.

## Task Capabilities and Rule Ownership

This task follows Manage Intercompany Organizations' full-definition comparison,
explicit operation selection, validation ownership, pending-check disclosure and
Core handoff pattern. Transaction-type fields, keys, restrictions and import
evidence remain task-specific.

| Capability | Supported Route and Boundary |
| --- | --- |
| Read or compare | Declared exact-code/name/existing-ID GET through the shared REST client; use a populated current target export for fields the LOV omits. Reads submit no package |
| Create or identical-object skip | Confirm code absence, or prove the complete requested definition equivalent and skip. A differing existing object requires explicit update/new-code intent |
| Update, enable or disable | Resolve one existing code and current complete baseline; preserve omitted fields and preview only explicit changes. Native usage restrictions remain pending under the evidence/disclosure gate |
| Standard or multitier flow | Validate explicit flow choice and supported same-task master-flag encoding. A multitier-enabled type is not available to standard flow; no automatic agreement/organization setup |
| Conversion reference | Resolve exact name/code with the copied Organizations LOV contract; no invented default or maintenance of conversion rates |
| Optional DFF and translations | Validate supplied fields against deployed metadata, languages and original template relationships; missing evidence blocks affected fields, not omission of optional input |
| Bulk inputs | Prepare a same-task CSV ZIP through the assisted export-copy pattern below, then delegate source intake to Core; validate per-code operation, duplicates and parent/language keys before preview |
| Exports and import status | Use the declared CSV export route and normal Core status/ProcessLog handling. Native XML configuration-package export is blocked pending shared export and Core inspection support; no alternate endpoint or retry shortcut |
| Delete or code rename | No execution contract is declared. CSV row omission does not delete; do not silently substitute disable |

### Mandatory Rule Read Order

Follow the Core [Task Rule Registry Execution guide](../../../../../core/data-loader/references/task-rule-registry-execution.md)
after [Task Hook](../../../../../core/data-loader/task-hook/SKILL.md) selects this
task. Read the returned registry and plan, then load every reachable node's
owning resource. The following files own the detailed rules:

1. [Input and database-shape validation](ora-resource/ora_input_validation.md).
2. [Reference lookups and full-record comparison](ora-resource/ora_reference_lookups.md).
3. [Operation-specific dependency readiness](ora-resource/ora_dependency_readiness.md).
4. [Default and retained-value derivation](ora-resource/ora_defaulting_rules.md).
5. [Design enforcement and import readiness](ora-resource/ora_design_enforcement.md).
6. [Disclosure, recovery and Core handoff](ora-resource/ora_error_handling.md).

Use [the compiled registry](ora-resource/ora_rule_registry.json) through the
existing Core Task Hook protocol after Data Loader source validation. Require
the selected task's readiness and Task Node references to resolve into a rule
plan; follow its prerequisites, applicability and declared transitions. A ready
plan establishes structural completeness, not successful target lookups or
native validation. Return ordered results per resource to the same live Data
Loader workflow. As in Organizations, retain task-owned preflight and pending
native-check disclosures before Core's unchanged preview and approval; do not
create a task-local approval lifecycle, planner or uploader.

## Setup Task Metadata

- Task name: `Manage Intercompany Transaction Types`
- Task code: `FUN_MANAGE_INTERCOMPANY_TRANSACTION_TYPES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `Intercompany`
- Setup task name: `Manage Intercompany Transaction Types`
- Setup task code: `FUN_MANAGE_INTERCOMPANY_TRANSACTION_TYPES`

## Authentication and Environment Configuration

Use `core/auth/fusionEnv.properties` as the environment and OAuth configuration
file for this task. Delegate login, trusted-endpoint validation, private credential
storage, and token-cache handling to
[Fusion OAuth Authentication](../../../../../core/auth/fusion-oauth-authentication/SKILL.md).
Pass `--properties core/auth/fusionEnv.properties` explicitly to the declared
login and export scripts, running from the repository root. Never copy credential
values or token-cache contents into this skill or project artifacts.

As in Organizations and System Options, use only the authentication contract
implemented by the shared/Core skills selected by the active workflow. This
task does not implement authentication or provide a separate credential adapter.
The current task-level exporter uses Core OAuth; no Basic-auth enrollment or
Basic export execution route is available through its declared interface.

### Retain the selected export authentication mode

Before exporting, consume the selected project's authentication decisions under
project/{project_id}/decisions. If an existing decision selects Basic for exports,
retain that decision and stop before login, discovery or export submission with
an unsupported-authentication-route blocker. Record the missing shared/Core
capability and safe next action in the selected project's sanitized diagnostics.
Resume only when a reviewed supported route is available or the user explicitly
selects OAuth through the active workflow. Do not silently change modes, read
stored passwords, invent CLI options or substitute browser/direct REST access.

For a workflow that explicitly selects OAuth, use the OAuth login command:

```bash
python core/auth/fusion-oauth-authentication/scripts/fusion_login.py \
  --properties core/auth/fusionEnv.properties \
  --token-cache auto
```

## Current Transaction Types CSV Dump

A request for a CSV dump explicitly requests current setup data. After the
implementation router's project and Run Book gates, authentication, task CSV
support, privileges, and execution approval have passed, invoke the shared
task-level exporter with `--data`. The following command requires an explicitly
selected OAuth export workflow and the declared Core login when needed:

```bash
python shared/setup-export/task-level-export/scripts/export_setup_task_csv.py \
  --properties core/auth/fusionEnv.properties \
  --task-code FUN_MANAGE_INTERCOMPANY_TRANSACTION_TYPES \
  --offering-name "Financials" \
  --functional-area-name "Intercompany" \
  --project-id "{project_id}" \
  --token-cache auto \
  --data \
  --wait-seconds 300 \
  --poll-interval 15
```

Use Core's selected OAuth cache through `--token-cache auto`; never copy tokens
into commands or project artifacts. Export authentication selection does not
change the separately declared Data Loader import authentication route.

Follow the shared task-level export workflow's safe archive-inspection and
create-only publication rules before deriving any CSV files under
`project/{project_id}/exports/financials/intercompany/manage-intercompany-transaction-types`,
and return links to the populated CSV files and original ZIP. Reject unsafe,
linked or duplicate archive members and existing destinations; retain the
original ZIP unchanged. If authentication
fails, persist a sanitized diagnostic with the safe HTTP status or OAuth error
code and stop before Run Book or export submission. Retain existing approvals
for resumption; use the shared export workflow's polling and retry rules.

## Native XML Configuration-Package Export — Unsupported

FSCR currently has no executable native XML configuration-package export route
for this task. The required shared configuration-package exporter and Core
ZIP/XML inspection service are unavailable. Stop before authentication, browser
navigation, package submission or download for a native XML export request.
Do not substitute direct REST/SOAP calls, browser automation or the CSV exporter
to fulfill that request. CSV/export-import catalog flags do not establish a
native XML execution route.

Under the active implementation router's selected project, record this workflow
gap as a catalog mismatch diagnostic with status `blocked`, the requested task,
selected environment, missing capabilities and recommended action. Persist the
diagnostic under `project/{project_id}/artifacts/` and the run record under
`project/{project_id}/state/runs/`, following the project persistence and token
usage policies. Exclude credentials and sensitive payloads.

Resume native XML export only after the required shared export workflow and
Core inspection service have been implemented, reviewed and explicitly wired
into this skill with their prerequisites and approval gates. If the user instead
selects CSV output, use `shared.setup-export.task-level-export` through its
normal routed workflow. A native XML request or failure does not select or
approve CSV export. The native FSM CSV import workflow below remains separate
and accepts only its declared same-task CSV ZIP contract.

## Native FSM CSV Import Workflow

Use this route for a supplied same-task native FSM CSV ZIP or a separately
prepared copy of an authorized same-task export. Create, explicit
update and enable/disable use the same supported task template; determine each
record's intended operation before preparing the candidate. Standard/multitier,
optional DFF and translation cases require their applicable metadata checks.
Its rules must pass for the source and target. The transaction-type LOV remains
read-only; all writes belong to the approved Core import route.

1. Begin at the implementation router. Resolve the exact project, Financials /
   Intercompany task context, sequence and active Run Book. Require effective
   catalog CSV/export-import flags Y and FSM import mode. Use the selected
   environment in core/auth/fusionEnv.properties and the same Run Book host.
2. Select an authorized same-task exported ZIP as the source contract. Check
   its XML ObjectShortName, ObjectType, ProcessEnv and ProcessRelease. The
   source release is evidence about the export, not proof of the live target
   release. Resolve changed target/release applicability before live readiness.
3. Preserve ASM_SETUP_CSV_METADATA.xml and every CSV from the original export.
   For the observed contract these are FUN_INTERCO_TRANSACTION_TYPE.csv and
   FUN_INTERCO_TRANSACTION_TYPE_TRANSLATION.csv. Use the
   [verified CSV format reference](ora-resource/ora_reference_lookups.md#verified-csv-format-reference)
   for the supplied sample's exact headers and package boundaries; validate
   the selected source against its own original metadata. Keep original column order,
   UTF-8 encoding, date/number formats and parent-qualified translation key.
   Remove unrelated records; keep unused CSVs with their original header row.
   Never submit the complete baseline for a request affecting only selected
   types. For updates, retain authoritative unchanged values and stable keys
   in each selected row; do not use blank draft cells to represent omission.
4. Follow `shared.validation.setup-data-validator` for shared artifact checks
   and `shared.validation.reference-data-validator` for reference-data checks.
   The shared validator owns general ZIP/manifest/CSV inspection; Task Hook
   owns the transaction-type rules in this task's resources. Complete Core's
   normal source validation before evaluating the task rules. Structural
   validation does not establish live privileges, usage eligibility, required
   business fields, defaults or accepted values. Record evidence for each
   applicable check; missing or unreadable evidence blocks handoff. Do not copy
   audit/ID values into new rows or infer undocumented blank/flag semantics.
5. Follow the [Intercompany Data Loader handoff](../references/data-loader-handoff.md)
   with the complete same-task ZIP. Core persists the validated immutable
   artifact and preflight; Task Hook then selects this task's graph. Evaluate
   ordered rules against that artifact and authorized reference receipts,
   including the conversion-type resolver when applicable. Corrections require
   a new artifact, preflight and Task Hook evaluation.
6. Retain pending-native-check warnings in ruleResults and display their
   business notices before Core's unchanged approval report. Build the preview
   through Task Hook, obtain Core's one contextual approval, then call Task
   Hook's approval and archive-verification commands. Persist its actual
   returned envelope unchanged.
7. Submit through Core's approved-preflight route with that verified Task Hook
   envelope. Return accepted initiation immediately; status/log retrieval
   requires a later explicit request. Never retry an uncertain write.

Existing codes never silently turn a create into an update. Compare the complete
requested definition: skip proven identical records, or obtain explicit update
intent and show changed business fields. For updates, Oracle restricts eligibility
based on existing transaction status. As in Organizations, disclose applicable
native checks separately from passed FSCR preflight. The selected same-task
import contract must establish native enforcement; an unestablished contract or
known failed restriction blocks live handoff. The LOV does not expose usage
eligibility and no status endpoint is invented by this task.

Supplied conversion rate types retain the copied currencyConversionTypesLOV
contract. Optional DFFs and translations use their own metadata validators;
multitier definitions require supported physical flag evidence. These conditional
rules replace the former blanket create-only/advanced-input refusals. Unresolved
field metadata, unsupported flag encodings, deletion, code rename and conversion-
rate maintenance do not acquire an execution route merely from this extension.
Delegate authentication to the selected shared/Core workflow; the current
exporter, Data Loader and shared REST client use Core OAuth. An existing Basic
selection blocks that export until resolved under the authentication boundary
above; it does not authorize conversion of stored credentials or an alternate
execution route.

### Evidence and Failure Boundaries

The October 2026 same-task export established the member names, headers, XML
relationships and source release 11.13.27.01.0. Both Y and N were observed for
EnabledFlag, ManualApproveFlag, AllowInvoicingFlag, VatTaxableFlag and
AllowInterestAccrualFlag. DFFTransferFlag had only blank evidence and
MasterIntercoTrxFlag had blank/Y evidence: this does not establish that blank
means No or that N is accepted for those columns.

Classify malformed sources as input validation, catalog/task/schema mismatch as
catalog mismatch, and live auth, environment, API and job failures under the
repository error discipline. Stop before submission for unresolved values,
missing privileges, mismatched identity or pending approval. Follow the
Core persisted preflight and Task Hook approved-envelope policy. Keep credentials and
customer rows out of reusable resources and diagnostics. No automatic write
retry, alternate endpoint or browser fallback is declared by this workflow.

Sources: original export review 2026-10-22; capability/functional review
2026-10-28. A 27A functional topic was not accessible, so 26D is the latest
accessible functional/base-table documentation used. The unavailable 26D LOV
collection and TL-table topics retain explicitly identified older references.

- [Oracle 26D FSM CSV package editing/import](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/export-and-import-csv-file-packages.html)
- [Oracle 26D FSM automation](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/automate-export-and-import-of-csv-file-packages.html)
- [Oracle 26D transaction-type behavior](https://docs.oracle.com/en/cloud/saas/financials/26d/faigl/intercompany-transaction-types.html)
- [Accessible Oracle 26C read-only LOV contract](https://docs.oracle.com/en/cloud/saas/financials/26c/farfa/op-intercompanytransactiontypeslov-get.html)
- [Oracle 26D base-table reference](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/funtrxtypesb-9810.html)
- [Accessible Oracle 25D translation-table reference](https://docs.oracle.com/en/cloud/saas/financials/25d/oedmf/funtrxtypestl-8408.html)
- [Manage Intercompany Organizations](../manage-intercompany-organizations/SKILL.md): developer-selected workflow and disclosure parity reference; organization-specific table/code inspection is not evidence for transaction-type implementation.

## Inputs

- `implementation_objective`
- `project_context`
- `fusion_environment_context`
- `setup_task_scope`
- `setup_data_artifacts`

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the parent functional-area skill `erp.financials.intercompany` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
