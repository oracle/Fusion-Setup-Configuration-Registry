---
skill_id: "erp.financials.general-ledger.manage-suspense-accounts"
name: "Manage Suspense Accounts Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Suspense Accounts under the General Ledger functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "General Ledger"
functional_area_code: "ORA_FIN_GENERAL_LEDGER"
task_code: "GL_MANAGE_SUSPENSE_ACCOUNTS"
task_name: "Manage Suspense Accounts"
parent_skill_id: "erp.financials.general-ledger"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "suspense_account_eligibility_receipts"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/general-ledger/manage-suspense-accounts/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/general-ledger/manage-suspense-accounts/current/"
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
  - "Writes project planning, evidence and validation artifacts."
  - "Delegates read-only Fusion REST lookups and setup-data export jobs to declared framework services."
  - "Uses explicitly selected assisted native account searches in the internal browser; cancels inspection without saving setup."
  - "Delegates an approved immutable FSM import to core.data-loader using an already existing eligible account combination."
required_privileges:
  - "No Fusion privilege is required for offline artifact review."
  - "GL_GET_GENERAL_LEDGER_SETUPS_USING_REST_SERVICE_PRIV for the documented journal source/category LOV reads."
  - "Verify resource-specific ledger, chart, account and task export/import privileges and configured OAuth scope before their external operations."
---

# Manage Suspense Accounts Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Suspense Accounts` under `General Ledger`.

## Setup Task Skill Contract

- task_code: `GL_MANAGE_SUSPENSE_ACCOUNTS`
- task_name: `Manage Suspense Accounts`
- parent_skill_id: `erp.financials.general-ledger`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `General Ledger`
- functional_area_code: `ORA_FIN_GENERAL_LEDGER`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Suspense Accounts` under `General Ledger`.

## Setup Task Metadata

- Task name: `Manage Suspense Accounts`
- Task code: `GL_MANAGE_SUSPENSE_ACCOUNTS`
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
- Functional area / Setup Object: `General Ledger`
- Setup task name: `Manage Suspense Accounts`
- Setup task code: `GL_MANAGE_SUSPENSE_ACCOUNTS`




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

Use the parent functional-area skill `erp.financials.general-ledger` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Confirmed Task Contract

Applicability is **Current Oracle Fusion Cloud release**. Resolve the selected
environment's release, current task specification and advertised API metadata
for each run; do not use a fixed release as an eligibility gate. The inspected
27.01 code and 27.04 FSM/UI evidence remain dated authoring evidence, with
developer-confirmed compatibility between those inspected versions. The
attribute-mapping spreadsheet was confirmed on 2026-12-02.
This confirmation permits skill authoring; it does not authorize a Fusion import.

Support planning, review, create and account/DFF updates through the declared FSM
route. Ledger, Source, Category and Account are the required business concepts.
Create means a new suspense-account row referencing an already existing eligible
account combination. Creating account combinations or segment values is outside
this skill's scope. If the requested combination is absent, return UNSUPPORTED
with missing_existing_account_combination and stop before preview/import. Do not
select an unnamed preparation workflow or create the combination implicitly.
FSM manages audit fields. **Do not validate DFF**: retain its mappings, carry
explicitly requested values, preserve unrequested values, and skip skill-side
DFF requiredness, context, value-set, datatype/length and default validation.
Fusion/FSM may still enforce its own rules.

Read these task-local resources before preparing or validating a candidate:

1. [Input and export mappings](ora-resource/ora_input_validation.md).
2. [Reference resolution and source evidence](ora-resource/ora_reference_lookups.md).
3. [Dependency readiness](ora-resource/ora_dependency_readiness.md).
4. [Defaulting and managed fields](ora-resource/ora_defaulting_rules.md).
5. [Design enforcement](ora-resource/ora_design_enforcement.md).
6. [Failure handling and handoff gate](ora-resource/ora_error_handling.md).

The generated [rule registry](ora-resource/ora_rule_registry.json) owns task-local
rule ordering. Follow the shipped
[Task Rule Registry Execution guide](../../../../../core/data-loader/references/task-rule-registry-execution.md)
and the plan returned by core.data-loader's Task Hook before evaluating a run. A successful
rule terminal means ready for the invoking workflow, not imported or posted.

## Execution and Verification

Enter implementation execution through the
[implementation router](../../../../../router/implementation-router/SKILL.md).
Use the selected project, current task specification and catalog flags. Acquire
exports only through the declared shared export workflow. The reference resource
defines exact ledger/chart/source/category/account GET contracts and the native
FSM exports needed for business keys, physical segment mapping and affected-row
baselines. Use `core.fusion-api.rest-api-client` for live reads. Its standard
client handles ADF paths; its BOSS client handles a specifically documented
Spectra/BOSS path using `boss_scope`. No core changes are required. Do not
translate an ADF path into a guessed BOSS path. The research export and UI
observations establish shape and behavior;
they are not a current target baseline for another run. Missing or incomplete
runtime evidence blocks the affected operation; do not invent an API or run SQL.
Local package inspection uses `evaluate_result` nodes; the `reference_lookup`
node owns live GETs. Export-job creation stays with the shared exporter outside
this read-only rule graph. Ordinary source values do not establish local data
authority.

Resolve original ledger/source/category selectors separately from proposed
changes. Import reconciles the internal ledger/source/category alternate key;
changing a key can select another row or create a row rather than rename the
original. Reject create collisions and missing/ambiguous update targets. Existing
Other/Other source/category are protected; its Account can be updated. Omission
is not deletion. This task does not author deletion, ledger reassignment or key
renames without a separately supported operation contract.

The inspected importer can attempt combination creation if a combination is
missing. That is source behavior, not an authorized feature of this skill.
Require a current existing CCID and fresh native eligibility evidence before
handoff; recheck if the evidence changes or becomes stale. If the combination
disappears between preflight and import, retain the returned diagnostics and
reconcile any side effects before retry; do not promise importer atomicity.
Never create segment values, ledgers, sources or categories implicitly. Do not enable suspense or
change ledger defaults here; those belong to Specify Ledger Options. Journal
creation, posting and balancing tests require separate routed scope.

Hand the exact immutable, task-scoped FSM artifact to `core.data-loader`. Its
conversion, Task Hook, validation, internal preview and approval flow remain
authoritative; this task adds no second approval for the same load. Do not call
an FSM service, PL/SQL package or alternate loader directly. No live import or
boundary/failure test was performed during authoring.

After an authorized import, retain process status and business-object/row logs,
then reconcile every requested key and account against a fresh authorized
readback. Check explicitly supplied DFF values for transport/readback agreement
without adding DFF domain validation. Preserve unrelated rows and unrequested
values. Partial success is possible; reconcile before any corrected submission.
An identical update is `no_change`: return the comparison evidence without an
import through the dedicated `MSA.NO_CHANGE` terminal. The invoking workflow
must skip loader handoff for that terminal; it is not `MSA.READY`. Compare
requested business changes and preserved state, excluding FSM-managed audit
values; DFF equality checks are transport comparisons, not DFF validation.
A structural registry status of ready does not establish credentials,
current data visibility or full KFF capability in the selected environment;
the named runtime capability checks still stop an unsupported affected path.
Control eligibility requires `Reference3 = N`. Balancing eligibility follows
`gl_valid_flex_values` in Oracle's native task context. Select the lookup
resource's Assisted Account Eligibility preparation in the invoking workflow:
perform the exact existing-account search in Manage Suspense Accounts in the
internal browser, capture its completed matching result and cancel without
saving. The native result supplies eligibility without extracting hidden
session attributes or inferring that they are unset. This is an assisted route;
fully unattended balancing validation is not claimed.

`MSA.RESOLVE_REFERENCES` performs only declared GETs.
`MSA.CHECK_ACCOUNT_ELIGIBILITY` separately evaluates the fresh Oracle-native
receipt. Missing/stale evidence returns MISSING with
`missing_suspense_ui_eligibility`; acquire it through the declared assisted
phase and resume after freshness checks. Do not silently switch a failed API
call to UI, reuse this authoring sample as runtime proof, or create a missing
combination through picker OK. Missing combinations are unsupported here; a
separate explicitly scoped task must complete before a new request can resolve
the existing combination. This skill does not name or invoke that other task.
The receipt covers the task's validation date at
capture, not arbitrary historical/future dates or successful posting/import.

Persist plans, immutable artifact digests, evidence references and validation
results in this task's manifest project directory, exports under
`project/{project_id}/exports/financials/general-ledger/manage-suspense-accounts/`,
and runs under `project/{project_id}/state/runs/`. Register artifacts and append
token usage using the manifest policy. Keep tenant data and credentials out of
reusable skill files. Reviewers are the ERP Financials pillar lead/SME, FSCR core
reviewer for execution integration, and QA for functional readiness.

## Authoring Verification Scenarios

| Scenario | Expected behavior |
|---|---|
| New suspense tuple with current references and an existing eligible combination | Prepare only that intended suspense row |
| Requested account combination is missing | Return UNSUPPORTED missing_existing_account_combination; no preview/import or implicit dependency creation |
| Identical update | CHECK_BASELINE no_change transition reaches NO_CHANGE; return comparison evidence and skip loader handoff |
| Create matches an existing tuple | Conflict; do not let FSM alternate-key reconciliation silently update it |
| Update has zero or multiple exact matches | Stop with missing or ambiguous identity |
| Existing Other/Other with a requested account change | Permit eligible account change; preserve protected source/category |
| Same display label corresponds to different source/category keys | Resolve exact key; never pick the first LOV search result |
| Account vector has omitted blank positions, lost leading zeros or CRLF in place of the physical LF vector | Reject malformed account serialization; do not silently repair/truncate |
| Account vector exceeds 255 characters | Flag compatibility review; the 800-character staging declaration alone is insufficient approval to continue |
| DFF value supplied | Carry it through; do not run DFF validation or invent defaults |
| Reference3 is null or any value other than N | Reject control eligibility; no inference from other reference fields |
| Hidden balancing context is unavailable but a fresh matching native-task search result exists | Evaluate that authoritative result through verify_suspense_ui_eligibility; do not require session-attribute extraction |
| Native eligibility receipt missing, stale or mismatched | Return MISSING missing_suspense_ui_eligibility for declared assisted acquisition/resume; no inferred pass |
| Actual ledger/legal-entity contexts are positively established as unset | The balancing package returns Y; do not impose blanket ledger-assignment membership |
| Import reports errors, warnings or an uncertain result | Retain status/logs and reconcile original process and affected rows before any retry |
