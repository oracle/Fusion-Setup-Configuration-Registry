---
skill_id: "erp.project-financial-management.project-control.manage-financial-plan-types"
name: "Manage Financial Plan Types"
description: "Create and maintain supported nonsponsored Budget/Forecast and sponsored Budget financial plan types with explicit amount, calendar and conversion choices; prepare native FSM packages, enforce reference readiness and route imports through core Data Loader."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Control"
functional_area_code: "PJF_PJO_DEPLOYED"
task_code: "PJO_MANAGE_FINANCIAL_PLAN_TYPES"
task_name: "Manage Financial Plan Types"
parent_skill_id: "erp.project-financial-management.project-control"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "hybrid"
owner_team: "ERP project financial management pillar team"
version: "0.8.21"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "requested_operation_and_change_mask"
  - "retained_original_selections_and_setting_dispositions"
  - "qualified_reference_evidence_bundle"
  - "complete_fresh_target_task_export"
  - "captured_source_records_and_native_sources"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
  - "native_fsm_package_and_preservation_preview"
  - "task_rule_readiness_and_diagnostics"
  - "independent_readback_comparison"
  - "qualified_lookup_capture_bundle"
depends_on:
  - "shared.common.manual-tasks"
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
  - "core.data-loader.task-hook"
  - "core.fusion-api.rest-api-client"
uses_core:
  - "core.runbook"
  - "core.project-mgmt.artifact-version-manager"
  - "core.project-mgmt.artifact-registry-manager"
  - "core.project-mgmt.project-state-manager"
  - "core.data-loader"
  - "core.fusion-api.rest-api-client"
  - "core.project-mgmt.project-workspace-initializer"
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
  -
    artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-control/manage-financial-plan-types/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  -
    artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-control/manage-financial-plan-types/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  -
    artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  -
    artifact_type: "token_usage_record"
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
  - "Captures declared read-only lookup collections through the existing core REST client at the routed acquisition step and writes timestamped evidence under project artifacts."
  - "Persists task plans, validation evidence, redacted diagnostics and token usage in the selected project workspace."
  - "Creates exact-task native export processes only through the approved shared export workflow."
  - "Submits configuration imports only through core.data-loader after its immutable preview and current approval; may produce partial persistence."
required_privileges:
  - "Fusion privileges for the declared set, display-factor, conversion-type, currency and installed-language reference readers."
  - "Fusion privileges to export and import setup task PJO_MANAGE_FINANCIAL_PLAN_TYPES."
  - "Access to the selected target and the Data Loader metadata, upload, initiation and status capabilities required by the owning workflow."
---

# Manage Financial Plan Types

Version 0.8.15 keeps source initializer retention Y when the business request
omits that choice, including the previously affected multicurrency Budget/None
cost, combined and separate branches. A prior customer-selected N recipe is not
a global default. Explicit retained-setting N and the existing exact typed
customer-selected profile remain supported with their own provenance and guards.
Historical unchanged N/Y is preserved. No source/reference, metadata, child,
qualification or submission guard is relaxed.

Version 0.8.14 distinguishes configured-flexfield value-loading and Duplicate
qualification gaps with precise blocked diagnostics in preparation and captured
validation. A declared read-only configured-metadata route does not establish
native value-loading or deployment-scope support. Duplicate has its own reset
and child-copy lifecycle, not an exact native create equivalent. Both operations
remain held; supported fields, default mappings, serializers and the inherited
Award resolver are unchanged. See references/native-capability-contracts.md.

Version 0.8.12 resolves the inherited Award profile alias for the bounded
multicurrency Budget Cost-only and combined create branches. The target alias
comes from qualified Period Profiles metadata through
resolve_inherited_award_profile, never a fixed name or a comparison record.
An explicitly selected Award profile remains invalid; existing aliases and
other branches retain their previous contracts. Missing or ambiguous authority
returns not_ready. Preparation records the derivation and runtime validation
independently recomputes it. The source trace also distinguishes stored revenue
date types from the combined-plan cost-side display projection; the v0.8.11
stored date defaults are unchanged. See references/award-alias-and-date-display.md.

Version 0.8.11 materializes source-qualified revenue conversion date-type
defaults for the bounded combined multicurrency Budget create profiles in
Standard Defaults. Preparation and archive validation share the original-choice
guard, preventing those defaults from completing a partial requested conversion.
Explicit supported choices, copy actions and historical update preservation
remain governed by their existing contracts. Award profile-alias policy is
unchanged. Saved-state qualification remains a separate execution outcome.

Version 0.8.10 extends the bounded periodic multicurrency Budget layout default
to cost and revenue in the same plan version. Preparation and create validation
share the same applicability predicate; the selected calendar, resolved profile,
historical update behavior and bulk mixed-mask guard are preserved. The Standard
Defaults table owns this rule. Local package regression verifies the four-record
mixture; fresh target import/export qualification remains outstanding.

Version 0.8.9 removes the direct shared Python recovery-module dependency.
Skill changes remain within this task folder. Use only the framework's defined
workflows or Codex directives at their declared workflow steps; do not import
framework internals or modify core/shared to add a missing contract. Ordinary
exporter-log qualification remains supported. Historical recovery-receipt
arguments fail closed as `OWNING_EXPORT_WORKFLOW_REQUIRED` until an established
owning-workflow contract is available. Native mapping and import guards are
unchanged. Earlier acceptance results retain their executed source versions.

Version 0.8.2 records explicit customer-directed N values for the nine identified
multicurrency/None-calendar positions. See the customer decision section in
`references/native-ui-create-defaults.md`. These are customer-approved mapping
values, not universal source-qualified native defaults. Existing Forecast and
separate-REVENUE lifecycle holds, identity checks and import guards remain enabled.

## Purpose

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Financial Plan Types` under `Project Control`. For an implementation request, enter through the implementation router and use the active project, target and task context. Sponsored Budget preparation and runtime handoff use the same qualified-evidence, captured-input validation and core preview/approval workflow as nonsponsored plans. There is no blanket sponsored execution hold; supported settings must still pass every applicable task rule. This task is FINANCIAL_PLAN; the Project Plan Types workflow is a different task.

## Supported choices

For a new nonsponsored Cost Only Budget, a request to enable budgetary controls
sets the native header `BudgetaryControlsFlag` to `Y`. Retain the explicit
user request or confirmation as a header entry in `intent.settings`, with
`member: PJO_FINANCIAL_PLAN_TYPE.csv`, `field: BudgetaryControlsFlag`, an empty
`option`, and `value: Y`. Omission continues to use the disabled default.
The standard workflow prepares the header flag for FSM validation, preview
and approval. Confirm persistence through a fresh target export after import.
For control budget segments, levels, rate types or tolerances on creation, use
the manual guidance route below. The supported Absolute pair is a separate
update on an already-enabled plan.

Version 0.8.17 qualifies blank project-currency cost Fixed date only for the
documented Budget/COST_ONLY multicurrency/P create branch with no planning-currency
children. The validator derives child presence from the actual native rows;
adding a currency retains required-date enforcement. See the native contracts.

Version 0.8.16 adds the separately qualified blank-to-nonblank Description plus
open-ended-to-finite EndDate readback profile documented below. Expected inherited
translation text comes from approved input; unrelated values remain exact.
Missing create StartDate returns a specific question without selecting a date.

Version 0.8.8 qualifies the [inherited Description readback branch](references/inherited-description-readback.md)
for the observed target/release: a blank-to-nonblank Description-only update can
derive existing source-language/inherited translation Description values from
the approved header input. Exact native field/key comparison remains mandatory;
the report exposes every derived expectation. Preparation, import, native guards,
other update branches and independent translations are unchanged.

Version 0.8.7 checks requested create identity and period-profile selections
through the same qualified reference predicates before native-default
eligibility. Missing, expired, mismatched or incomplete reference authority is
not ready, never proof of an invalid business selection. Qualified identity or
profile rejection returns no loadable bytes. Final native/full reference
validation, explicit assignment validation, the single-currency mapping hold,
and whole-batch/update guards remain mandatory and unchanged. This phase does
not alter profile coverage policy, translation behavior or native defaults.

Version 0.8.6 checks explicitly all-off or inapplicable amount selections,
nonblank Budget summary association, a selected Award profile, and Budget open
commitments before materializing option defaults. It shares these predicates
with final native validation. Omitted or partial choices retain documented
defaults; reference/date/copy checks remain in their existing qualified stages.
Explicit assignment requests retain full validation; single-currency default
qualification, native assignment guards, whole-batch rejection and historical
update preservation remain unchanged. This diagnostic staging change does not
qualify a single-currency mapping or add supported fields.

Version 0.8.5 materializes the source-qualified hidden Excel layout default
NON_PERIODIC for new nonsponsored multicurrency COST_ONLY Budget/COST with
Project Accounting. The calendar remains Project Accounting. This is an exact
native create default, not a selectable layout/measure customization. Validation
requires the generated default in this scope; other periodic-layout customization
holds and update preservation remain unchanged. See
[the native R23 contracts](references/failed-case-native-contracts.md).

Version 0.8.4 corrects the fixed-date requirement only for new nonsponsored
multicurrency cost-only Budgets using Project Accounting: planning-currency
cost conversion may select Fixed date with a blank date, as the native setup
field permits. Rate type and date type must still resolve; malformed supplied
dates, User conversion, inactive dates and all other conversion guards remain.
This does not change project/ledger or rate-derivation date requirements.
Forecast summary association Y at top-task level remains rejected because the
native FSM service explicitly rejects that combination. See
[the two failed-case contracts](references/failed-case-native-contracts.md).

### Fixed customer-selected export profile

The exact fixed choices below are supported by the bounded customer-choice
execution contract; they are exceptions to the general arbitrary-Excel-customization
hold. Interpret their business wording as this fixed profile, not as caller-supplied
Excel rows, individual child-field settings or a request for arbitrary measures:

- Nonsponsored multicurrency/None cost-only Forecast: retain override rates,
  include Resource Class, and exclude Raw Cost Total, Burdened Cost Total and
  Quantity Total from the displayed Excel export selection. An eligible named
  financial-plan source and Current approved version remain independently resolved.
- Nonsponsored multicurrency/None Budget with separate cost/revenue: do not retain
  override rates on either option, include Resource Class on both, and exclude
  Revenue Total and Revenue Effective Rate from the revenue export selection.

For these exact business choices, retain the typed
`applyCustomerSelectedNValues` action and matching standard-export action described
below. The generated exact 202-field child profile is validated internally;
do not provide individual Excel flag settings. Every other scope or custom measure
request retains its existing hold. A request that also includes unrelated custom
settings does not enter this narrow exception. See
[the execution predicate](references/native-ui-create-defaults.md#explicit-customer-choice-execution-083).

Single-currency creates requesting the standard UI resource-assignment default
are held as `not_ready` pending a qualified native mapping. The native create
service rejects assignment Y with multicurrency N (PJO-2205503), despite some
UI-created stored records containing Y; a revenue option was also observed with
a blank stored flag. Do not substitute N, null or omission, copy the manual
export, reorder setters or temporarily enable multicurrency. Explicit supported
business choices remain subject to the create dependency guard. This hold is
record-scoped during preparation and holds the whole bulk package. It does not
apply create defaults or this create-only guard to unchanged historical updates.

Create one custom nonsponsored Budget or Forecast, or a sponsored Budget, or prepare several supported creates together in one native FSM package, with cost only, revenue only, cost/revenue in one version, or separate cost/revenue options. Nonsponsored uses an explicitly selected Accounting, Project Accounting or None calendar. Sponsored forces Award calendar on every option, has no selectable period profile and does not support Forecast. The same native import route and PLAN_TYPE / PROJECT / FINANCIAL_PLAN option context apply to both; do not submit an invented SponsoredFlag or change ObjectTypeCode to AWARD. For bulk creation, all existing supported-field rules apply independently to each record. Configure eligible measures, planning level, new-record designations/workflow, reporting, conversion types/date types/fixed dates, transaction currencies, set assignments, a self-source translation and supported financial-source generation/Forecast options. New options default Display currency conversion attributes and amounts in multiple transaction currencies to selected; an explicit unselected choice is supported and retained. This option controls available Excel measures. Preparation also creates one exact source-derived standard Excel-options child per new option; customization remains held. Existing display values and children are preserved on update. Read [native create defaults](references/native-ui-create-defaults.md), [input validation](ora-resource/ora_input_validation.md) and [defaults](ora-resource/ora_defaulting_rules.md); native field presence alone is not an editable-field contract.

The standard create profile explicitly materializes reporting, spread, generation and conditional conversion-date defaults that the FSM service skips during UI initialization. The exact source-qualified deferred FINANCIAL_PLAN tuple may have blank Name4; this is not an unresolved selected source. Named sources still require the existing independent resolution and dependency checks. A date-type-only native default is permitted only in its qualified create branch, or when an update retains the exact baseline triplet; explicit partial conversion requests still reject. Native schema drift, missing/extra/changed standard Excel children and caller-supplied Excel customizations fail closed. No create defaults or children are added to existing records.

For an existing exact-name FINANCIAL_PLAN, support Description/EndDate and sparse existing option changes within unchanged class, amount mode, calendar and multicurrency context, plus additive set/currency rows. Retain native preprocessing aliases and amount tuples; do not apply create defaults to edits. A periodic EndDate change uses the same disclosed profile-date coverage policy as creation.

For an already-enabled nonsponsored Cost Only Budget with no saved control settings, support a sparse update adding Absolute controls for Project and Project–Top Task together. Require an explicit default conversion rate type for each control and qualified target conversion-type evidence. See [input validation](ora-resource/ora_input_validation.md) for the native mask. Other budgetary control settings and transitions, default-award designation/replacement, default replacement, protected existing designations, class/mode/calendar/multicurrency transitions, RBS, BU/rate schedules, arbitrary Excel-child customization, DFF, duplicate/rename, unlink/clear, deletion and added-language relationships remain held. The exact fixed customer-selected export profile above is internally generated and separately qualified; it does not accept caller-defined children. The two enhanced actuals flags and Project Resources Status have no writable field in the selected native schema. Nondefault NTP derivation settings have a precise target-qualification hold because calendar setters can reset them. Currency conversion Fixed Date is a separate supported field family. Do not claim full UI parity or substitute a browser/API write.

## Coverage and unsupported requests

Version 0.8.13 supports an explicit unselected-source retain-override N choice
through the existing matching intent.settings contract; omission keeps the
documented default. The bounded raw-cost-total export exclusion uses exactly
actions.initializeStandardExportOptions=[COST] and
actions.excludeRawCostTotal=[COST] on a new nonsponsored multicurrency cost-only
Budget with Project accounting calendar, a resolved profile and standard
header/option defaults. Other customizations remain held. See
[native capability contracts](references/native-capability-contracts.md).

Read [coverage and manual options](references/coverage-and-manual-options.md) when the request includes advanced fields or an unsupported transition. Capture every explicit choice. For a combination outside the automated contract, route the complete intended setup to shared.common.manual-tasks for implementer guidance; do not silently omit fields, import a partial substitute or automate browser changes. This is a declared manual guidance route, not a second importer.

Supported optional settings include Forecast cost/revenue/combined summary association at all-task planning, Open Commitments for cost-capable Forecasts, retain-manually-added lines with a resolved financial source, and revenue generation method for revenue-capable options. A selected revenue-only financial source has a [specific native/UI support boundary](references/coverage-and-manual-options.md#revenue-only-generation-source-support-boundary); native persistence does not establish downstream generation qualification. Set assignments are optional. Multicurrency permits independent project, ledger and planning-currency conversion attributes. Resource-assignment Y requires multicurrency Y on the native create route. The single-currency standard-default mapping is unqualified and held; existing stored values are not an import recipe. Explicit supported choices win and updates preserve existing values.

## Collect, acquire, prepare, then start the session

1. Retain the original request and account for every requested setting as applied, defaulted, retained, derived, unsupported or unresolved. Read [input origins](references/input-origins.md). Obtain From Date from the user or a confirmed active-project decision; otherwise ask. Workflow does not imply approved cost/revenue designations, which stay N unless requested or confirmed. Record original project type, class, planning-amount and per-option calendar selections in intent. For a sponsored create, set intent.projectType=sponsored; the helper derives and records Award calendar when calendars are omitted. Explicit incompatible calendars block. Existing requests without projectType keep the nonsponsored create default, which must be disclosed in the preview; clarify sponsorship when the user’s objective is ambiguous. On update derive sponsorship from all baseline option calendars and preserve it. Ask for missing Name/From Date or applicable profile choices; set assignment is optional and must not prompt unless requested. Show candidates through the declared readers. “Financial Project Plan” is not a FINANCIAL_PLAN class; an invented calendar is not Accounting calendar. There is no assumed COMMON set or historical profile ID.
2. Use shared.setup-export.task-level-export for a current header-only task template, complete populated task baseline and applicable Period Profiles evidence. Follow its exact export-request approvals, terminal/status/download contracts and store exports under project/{project_id}/exports/. Missing files are an acquisition next action, not proof the workflow is unavailable. After download, use scripts/qualify_export_evidence.py and [export evidence](references/export-evidence.md) to adapt the existing exporter log and ZIP metadata into this task’s receipts. Reuse qualified existing jobs/artifacts when sufficient; missing receipt wrappers do not justify restarting exports. No active Data Loader session is required yet.
3. Resolve selections through [reference lookups](ora-resource/ora_reference_lookups.md). For GET acquisition pass the same selected import connection profile with required --properties to scripts/capture_lookup_evidence.py and [lookup capture](references/lookup-capture.md) to record actual response bounds and receipts through the existing core client; plan first, then execute only at the declared acquisition step. Raw response JSON without retained timestamps is not qualified evidence, and a missing receipt is an acquisition handoff action rather than another business question. Show actual target meanings with codes and filter for the selected branch. Use scripts/financial_lovs.py for lookup-backed fields; never use a Chrome snapshot or a test fixture as the candidate list. A failed, inaccessible or unqualified lookup is unresolved, not proof of an invalid value. Qualify target, complete pagination/schema, identity, eligibility and freshness. Convert a uniquely resolved display choice to its canonical code before preparation, retaining the user's original text. Failed lookup is unresolved, not invalid-value evidence. The financial task export is scoped; disclose the selected server-uniqueness policy rather than claiming global absence across Project Plan Types.
4. Prepare and validate locally using current native exports and the qualified evidence bundle. A not_ready result names missing dependencies and writes no loadable ZIP through the CLI. Correct invalid inputs; do not fill missing fields after capture.
5. When ready, follow [load handoff](references/load-session.md). Dry-run scripts/run_load_session.py with the prepared ZIP, selected project task context/sequence, retained intent, independent qualified evidence and a new preflight-envelope output. At the declared core preflight step use --prepare-load for read-only core preflight. Then validate core's final immutable archive through the installed Task Hook workflow. The launcher does not start an interactive session, evaluate task rules, approve or submit.
6. Present the inputOrigins summary before load preflight, then display core's prescribed preview feedback unchanged. Before the existing import approval, apply the [targeted separate cost/revenue UI-save caution](references/coverage-and-manual-options.md#separate-costrevenue-ui-save-caution) and [revenue-only generation-source caution](references/coverage-and-manual-options.md#revenue-only-generation-source-support-boundary) only when their respective conditions are met, identifying affected records separately from core's preview. Follow core's exact-preview approval (including its explicit same-prompt auto-approval rule), Task Hook archive verification and approved-preflight submission contract. Core owns approval and submission.
7. Return accepted initiation immediately and preserve receipts/partial outcomes; do not automatically poll. Later status requests use owning status/log services. Later explicit verification requires terminal status, row-log review and a fresh approved complete exact-task export, then compare all requested and preserved state. Never replay an uncertain import automatically.

Run approved export commands with unbuffered output (`python3 -u`) and retain their process handles through completion. Missing terminal output is not proof of a failed export. Before reporting an indeterminate outcome, inspect the selected project's exports and exporter token-usage records; validate any matching ZIP's integrity, task, target, template/data mode and schema, and reconcile it with the approved request. Reuse the verified artifact, or use the owning status/result helper for a known process ID. Do not infer freshness from a filename or file modification time, treat an empty process listing as proof no POST occurred, create another export for a missing receipt, or retry an uncertain POST automatically. If evidence is still absent, retain the command, exit status, redacted stdout/stderr and known IDs before asking for an exact retry approval.

## Local helper contracts

Use [lookup capture](references/lookup-capture.md) for scripts/capture_lookup_evidence.py reader selection, observed timestamps, pagination, hashes, plan/execute commands and recovery. Use [export evidence](references/export-evidence.md) for scripts/qualify_export_evidence.py inputs, freshness/provenance checks and dry-run/output commands. Both can merge existing qualified context without renewing its evidence age.

scripts/financial_lovs.py --field FIELD [--value DISPLAY_OR_CODE] accepts a stdin envelope with context, parent and optional option. Include canonical parent.projectType=sponsored for sponsored candidate lists; this is resolver context, never a CSV header column. Without it the reader keeps nonsponsored candidate filtering. It returns qualified target candidates or resolves one exact code/meaning. Use it before retaining canonical codes in intent; no ZIP or Fusion action is performed. Preparation and captured-input validation also resolve retained planClass, planningAmounts and each calendar through the qualified live meanings/codes, preserving the original text. Fixed English lookup-label aliases are not used. Missing primary lookup authority returns not_ready without a prepared ZIP. Sponsorship remains a task selector, not an invented Fusion LOV. It requires the same qualified lookup receipts used by package validation. Missing evidence has no candidate fallback. Keep the original user text alongside the canonical intent selection.

All helpers use the Python standard library. The session launcher invokes only the documented public Data Loader CLI by process replacement; it does not evaluate rules or approve automatically. Preparation, validation, readback comparison and export qualification perform no Fusion calls. capture_lookup_evidence.py delegates only the declared GETs to the existing core REST client, which owns authentication and transport; it records evidence and performs no upload or import. Commands below are relative to this skill; actual durable paths belong to the selected project.

```sh
python3 scripts/prepare_import.py --project-root project/PROJECT --template template.zip --baseline baseline.zip --request request.json --context evidence.json --environment https://example.fa.oraclecloud.com --output proposed.zip --dry-run
python3 scripts/prepare_import.py --project-root project/PROJECT --template template.zip --baseline baseline.zip --request request.json --context evidence.json --environment https://example.fa.oraclecloud.com --output proposed.zip
python3 scripts/validate_import.py --archive proposed.zip --operation create --environment https://example.fa.oraclecloud.com --baseline baseline.zip --context evidence.json --intent retained-intent.json
python3 scripts/verify_readback.py --before baseline.zip --submitted proposed.zip --after independent-readback.zip --environment https://example.fa.oraclecloud.com --operation create
```

A single-record request contains operation (create/update), rows keyed by native member, and intent. A bulk-create request contains only `requests`, a nonempty list of those existing create requests. Each item has its own intent and actions; mixed operations and bulk updates remain held. See [bulk creation](references/bulk-create.md) for record-scoped intent, supported shared-column masks and whole-batch validation. One native ZIP is submitted once; do not run a loop of individual imports to represent a bulk import. Optional actions support the one-time conversions described in the defaulting resource. A basic create request is:

```json
{
  "operation": "create",
  "rows": {
    "PJO_FINANCIAL_PLAN_TYPE.csv": [{"Name": "Example Cost Budget", "StartDate": "2030-01-01"}],
    "PJO_PLAN_OPTION_GEN_OPT.csv": [{"Name": "Selected Profile"}],
    "ORA_PJO_FIN_PLAN_TYPE_SET_ASMT.csv": [{"SetCode": "SELECTED_CODE"}]
  },
  "intent": {
    "planClass": "Budget",
    "planningAmounts": "Cost only",
    "calendars": {"COST": "Project accounting calendar"},
    "settings": [{"member":"PJO_FINANCIAL_PLAN_TYPE.csv","field":"StartDate","option":"","value":"2030-01-01","requested":"Start on January 1, 2030."}],
    "unresolved": []
  }
}
```

This is a shape example, not a target fixture. Separate mode supplies COST and REVENUE rows with explicit PlannedForCode and a calendar selection for each. None and Award require no profile selection. For a sponsored create use intent.projectType=sponsored, planClass=Budget and option rows without profile Name; calendars may be omitted because Award is forced. All four amount modes are supported; separate mode still requires both option rows. On existing Award options preserve any retained legacy profile alias exactly; it is not an editable profile choice. Mixed Award/non-Award options and sponsorship transitions are rejected. All values are strings. ISO request dates normalize to YYYY/MM/DD with the same calendar date before capture. Keep the returned intent (including actions) for runtime evaluation.

For an explicit request to initialize and save the standard displayed Export
Options during creation, retain `actions.initializeStandardExportOptions` as a
nonempty, unique list of existing option sides, for example `["COST"]` or
`["COST", "REVENUE"]`. This is a create lifecycle choice, separate from the
initial entity defaults. It does not accept Excel rows, flags or custom measures.
Budget COST/combined preparation materializes the source-qualified view/save profile;
an omitted action retains the initial native profile. The standard nonsponsored
Budget REVENUE_ONLY create also supports this action for its sole REVENUE side
when multicurrency is Y, calendar is None, all source-default header/option and
measure values are retained, Name4 is blank and no other copy/lifecycle action
is present. The predicate is derived from actual native values, never a caller
qualification assertion. Forecast and other REVENUE-side panel-save paths are
`not_ready` pending qualification of hidden selected-value preservation; ordinary
Forecast and base REVENUE creation remain supported. See [native create and UI lifecycle
defaults](references/native-ui-create-defaults.md). Preserve the returned action
and profile provenance through archive validation and core preview.

An explicit request for the bounded customer-selected N profile can additionally
retain `actions.applyCustomerSelectedNValues` with exactly the same option-side
scope as `initializeStandardExportOptions`. This typed business choice supports
only new nonsponsored multicurrency/None Forecast COST_ONLY (`["COST"]`) or
Budget COST_AND_REV_SEP (`["COST", "REVENUE"]`) with the documented exact header,
option and child profiles and no other actions/custom settings. It does not
waive the old implicit lifecycle holds. P1/P2-style Budget cost/combined requests
use their existing route without this additional action. See the
[customer-choice execution contract](references/native-ui-create-defaults.md#explicit-customer-choice-execution-083).
No arbitrary Excel flags, caller approval assertion or exported answer is accepted.

Create dates and header default overrides require matching origin records as described in [input origins](references/input-origins.md); these are checked again against captured values. Both preparation and validation return inputOrigins for the pre-preview summary.

Each explicitly requested optional setting is recorded in intent.settings with member, field, option (empty for header), canonical value and original requested text. Child settings use native row identity: parent and option are inferred, a key field value identifies that key, and optional identity supplies remaining keys such as TxnCurrencyCode. Ambiguous multi-row selections block; see [retained setting identities](references/input-origins.md#child-setting-identities). The helper blocks a recorded setting omitted/changed by row construction; the caller remains responsible for representing every request from the original prompt. Unknown native columns and unsupported settings are refused. Create self-source Name/Description derive from the header only when omitted; conflicting explicit text blocks.

A conversion type alone does not select its conversion roles or date types. Obtain
the applicable business choices before constructing paired conversion values;
record each requested role/type/date choice in intent.settings. No conversion-date
default is implied by NtpRateDateType, the reporting date, a neighboring record,
or a prior manual export. An unresolved choice holds business preparation even
when a proposed native combination would pass local schema validation.

prepare_import.py preserves template metadata bytes, applies only new-row defaults, performs sparse retained-state merges and refuses output overwrite. create_option_contract.py owns class/mode/calendar/measure/conversion conditions. financial_references.py validates supplied receipts and response data; its fingerprint helper binds native source text. validate_import.py returns blocked, not_ready or ready_for_preview, with serverValidation=not_run. Evidence format, route/field contracts, receipt timestamps/hashes and failure rules are in the lookup resource. Helpers check consistency; the owning workflow proves authorized acquisition, privileges and actual freshness.

## Runtime rules and persistence

Use the [load-handoff contract](references/load-session.md) and [maintenance handoff](references/maintenance-handoff.md) for the installed public preflight and Task Hook provider. Validate every record in the final immutable archive against qualified independent evidence before preview; recheck evidence age immediately before approval. Source-resource capture/event labels map to these archive checks, not an interactive core session. Offline captured-input evaluators do not establish live execution evidence. No task/core function imports or alternate uploader are supported.

Read [dependencies](ora-resource/ora_dependency_readiness.md), [design enforcement](ora-resource/ora_design_enforcement.md) and [errors](ora-resource/ora_error_handling.md) at their graph steps. Registry files are compiled from the resources, never patched manually. Persist runtime plans, evidence, redacted diagnostics, durable run records and token usage through the declared project services. Local offline readiness is separate from execution approval, terminal result and independently verified business acceptance. Do not report live success from local readiness.

## Artifact path preflight

Pass the selected existing workspace as --project-root. The task-local preparation helper checks its state/project-state.json identity and confines each new ZIP to that workspace artifacts directory before input processing, including dry-run. Create the intended artifact directory first. Reusable skill folders, _template, other projects, existing outputs and symlink paths are refused.
