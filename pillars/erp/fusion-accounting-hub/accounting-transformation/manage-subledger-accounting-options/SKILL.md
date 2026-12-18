---
skill_id: "erp.fusion-accounting-hub.accounting-transformation.manage-subledger-accounting-options"
name: "Manage Subledger Accounting Options Setup Task Guidance"
description: "Validates ledger, system, and event-class subledger accounting options and routes approved FSM packages through core Data Loader, with Accounting Hub and seeded-application checks."
layer: "pillar"
pillar: "ERP"
offering: "Fusion Accounting Hub"
functional_area: "Accounting Transformation"
functional_area_code: "ORA_FIN_ACCOUNT_TRANSFORM"
task_code: "XLA_MANAGE_SUBLEDGER_ACCOUNTING_OPTIONS"
task_name: "Manage Subledger Accounting Options"
parent_skill_id: "erp.fusion-accounting-hub.accounting-transformation"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP fusion accounting hub pillar team"
version: "0.2.1"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "target_fsm_specification"
  - "target_baseline_and_reference_evidence"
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
  - "core.runbook"
  # Conditional evidence providers; select only under Conditional Dependencies.
  - "erp.financials.general-ledger.specify-ledger-options"
  - "erp.fusion-accounting-hub.accounting-transformation.manage-subledger-application"
uses_core:
  - "core.auth.fusion-oauth-authentication"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/fusion-accounting-hub/accounting-transformation/manage-subledger-accounting-options/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/fusion-accounting-hub/accounting-transformation/manage-subledger-accounting-options/current/"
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
  - "Performs selected read-only reference checks through the shared Fusion REST client."
  - "Delegates authorized application-scoped FSM setup-data exports and reuses compatible target specifications."
  - "Delegates approved FSM imports to core.data-loader under the active runbook."
  - "Records sanitized validation and verification results in the current project."
required_privileges:
  - "Target FSM export/import privileges and ledger data access, enforced by the selected core operations"
  - "Privileges required by the selected FSM export and Data Loader runbook"
---

# Manage Subledger Accounting Options Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Subledger Accounting Options` under `Accounting Transformation`.

## Setup Task Skill Contract

- task_code: `XLA_MANAGE_SUBLEDGER_ACCOUNTING_OPTIONS`
- task_name: `Manage Subledger Accounting Options`
- parent_skill_id: `erp.fusion-accounting-hub.accounting-transformation`
- pillar: `ERP`
- offering: `Fusion Accounting Hub`
- functional_area: `Accounting Transformation`
- functional_area_code: `ORA_FIN_ACCOUNT_TRANSFORM`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Subledger Accounting Options` under `Accounting Transformation`.

## Setup Task Metadata

- Task name: `Manage Subledger Accounting Options`
- Task code: `XLA_MANAGE_SUBLEDGER_ACCOUNTING_OPTIONS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Resolve one canonical application, reuse a compatible target specification, and obtain an authorized application-scoped baseline through `shared.setup-export.task-level-export`. Follow the application scope and specification policy in `ora-resource/ora_reference_lookups.md`; do not start an unfiltered export.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Fusion Accounting Hub`
- Functional area / Setup Object: `Accounting Transformation`
- Setup task name: `Manage Subledger Accounting Options`
- Setup task code: `XLA_MANAGE_SUBLEDGER_ACCOUNTING_OPTIONS`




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

Use the parent functional-area skill `erp.fusion-accounting-hub.accounting-transformation` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Conditional Dependencies

The conditional providers listed in `depends_on` declare available handoffs;
they are not prerequisites to execute for every request. Select them through
the router only for the missing evidence below. Reuse current, correctly scoped
target receipts when available. Rounding, reversal, posting and numeric changes
do not trigger unrelated ledger or application workflows. All selected exports
follow their owning workflow's catalog, scope and authorization requirements.
Reuse existing approval for the same export operation and scope; this skill
does not add a separate export approval prompt.

| Provider | Select Only When | Required Evidence and Boundary |
|---|---|---|
| erp.financials.general-ledger.specify-ledger-options | A newly selected P transfer mode requires daily-balancing evidence for a primary or secondary ledger | Ledger-scoped native EnableAverageBalancesFlag with target-confirmed semantics; reference export only |
| erp.fusion-accounting-hub.accounting-transformation.manage-subledger-application | A secondary capture change needs valuation or application-default facts absent from accountingHubApplications | Reuse an existing environment/application-bound registration receipt; this dependency does not authorize registration, an undeclared read, or fabrication of missing evidence |
| shared.setup-export.task-level-export with GL_MANAGE_JOURNAL_CATEGORIES | A requested journal-category assignment lacks a current same-target portable category tuple | Catalog-supported native reference export under the owning export workflow's authorization requirements; no additional pillar approval, category creation or import |

Use the full acquisition contracts and unsupported-capability handling in
`ora-resource/ora_reference_lookups.md`, under Conditional Evidence Producers.

## Ownership and Execution Boundary

Target-generated FSM exports/specifications and target setup evidence supplied
by the active runbook are the authorized local inputs for these checks. The
graph validates those artifacts, supplements required reference facts through
the declared read-only REST node when selected, and returns readiness to core; it never
substitutes a source-code fact for missing target evidence or authorizes a load.

Owner: ERP Fusion Accounting Hub pillar team. Reviewers: Subledger Accounting
functional owners, FSM integration owners, and FSCR QA.

This skill governs one ledger/subledger combination or an explicitly enumerated
batch. It covers ledger accounting options, launch/system options, journal
category assignments, and event-class processing overrides. It does not register
subledger applications, create ledgers or event classes, alter accounting
methods, run Create Accounting, post journals, or execute direct database DML.

The import mode is FSM. An empty `businessObject` is intentional: the FSM task
package owns its constituent objects, not a REST business-object upload. The
presence of accounting-options REST code in Fusion does not select that route.
Core may use its declared HTTP transport for FSM operations; this skill supplies
no direct accounting-options REST write, SOAP client, or browser-save fallback.

For implementation execution, enter through `router.implementation-router` and
the active project/runbook. Repository authoring is not authorization for a
Fusion login, export, import, or ESS submission. Missing setup prerequisites must
be handled by their owning routed tasks; never insert them as an incidental fix.

## Read Order and Workflow

1. Read `ora-resource/ora_input_validation.md` for scope, keys, and field checks.
2. Read `ora-resource/ora_reference_lookups.md` for evidence requirements, then
   `ora-resource/ora_dependency_readiness.md` for prerequisite decisions.
3. Read `ora-resource/ora_defaulting_rules.md` and
   `ora-resource/ora_design_enforcement.md` before constructing a change set.
4. Read `ora-resource/ora_error_handling.md` before preview or execution.
5. Follow core's [Task Rule Registry Execution](../../../../../core/data-loader/references/task-rule-registry-execution.md)
   guide and the compiled `ora-resource/ora_rule_registry.json`. For a load,
   use the plan supplied by Data Loader's Task Hook. An incomplete plan cannot
   authorize execution. Maintainers recompile the registry after changing any
   source rule table.
6. Resolve the target environment, exact task catalog entry and canonical
   application before any export. Recheck availability and CSV support. Every
   new export must use the application criterion declared in
   `ora-resource/ora_reference_lookups.md`; never broaden to the whole task.
   Reuse matching target specifications or the native contract in the authorized
   scoped baseline. Preserve native metadata/files under the project's `exports/`.
7. Validate every proposed row and dependent value against target evidence.
   Apply the common blank-cell policy to every attribute: omitted means preserve;
   an explicitly supplied blank requests clear, subject to final-state validation.
   Distinguish stored values and inherited displays. Do not ask the operator to
   confirm UI visibility, editability or behavior. Use the FSM/core and reference
   evidence rules; return a precise technical gap if essential evidence is absent.
8. Pass the scoped native FSM ZIP to core.data-loader with the active Run Book
   binding. Core validates and retains the exact immutable upload artifact and
   preflight envelope before Task Hook. Evaluate this graph against the retained
   archive using the native specification, then call build-data-load-preview
   with its archiveSha256 and ordered ruleResults. After contextual approval,
   obtain Task Hook approval and verified archive envelope, persist that returned
   envelope unchanged, and submit through core's approved-preflight interface.
   Disclose disabling/accounting/posting/balance effects through that same
   preview; add no separate approval for the same loader action. Revalidate any
   changed source, mapping, target, task context or archive before new approval.
9. When core accepts initiation, return its complete `Data Load In Progress`
   Markdown immediately and retain the accepted Request ID or UCM Content ID
   and target context. Stop the load request. Do not poll status, retrieve
   ProcessLog, start a verification export, or claim the configuration changed.
10. Only on a later explicit status, progress, results, errors, or verification
    request, delegate the accepted Request ID or UCM Content ID to
    `core.data-loader` in the same target context. Return a pending or unknown
    result and stop. For failed or partial imports, return core's diagnostics
    and stop without reimporting or starting semantic verification.
11. A later verification request may continue only after core proves terminal
    success for that exact import. Use a separately routed target setup-data
    export to reconcile the requested keys and changed values. A status-only
    request does not start that export. Import acceptance or a success message
    without terminal-status evidence is not semantic verification.

## Field and Object Model

The technical identifiers below are source contracts, not fixed tenant values
or literal CSV headings. Resolve actual package members, field labels, ordering,
allowed values, lengths, and null syntax from the target FSM specification.

| Scope | FSM business object | Source identity and fields |
|---|---|---|
| Ledger accounting options | XLA_LEDGER_OPTION | LedgerName and ApplicationShortNameXLA; TransferToGlModeCode, AcctReversalOptionCode, RoundingRuleCode, EnabledFlag, CaptureEventFlag, EnableSubmitPostingFlag, CalcSrBalanceFlag; conditional transaction-account-definition fields |
| Create Accounting and GL transfer system options | XLA_LAUNCH_OPTION | Same ledger/application key; Processes, ProcessingUnitSize, ErrorLimit, GlTransProcesses, GlTransProcUnitSize; StopOnErrorFlag is a transient UI property |
| Journal category and event-class system options | XLA_EVENT_CLASS_OPTION | LedgerName, ApplicationShortNameXLA, EntityCode, EventClassCode; JeCategoryKey and ProcessingUnitSize |

The FSM migrator translates the application short name and ledger name into
target IDs, and the journal category key into its target category identity.
Source IDs and translated category labels are not portable keys. The legacy
`ApplicationShortName` seed attribute is marked obsolete; do not substitute it
for `ApplicationShortNameXLA`. FSM internal XML names and UI labels do not define
the current CSV package layout.

## Accounting Hub, Seeded Applications, and Ledger Differences

| Context | Source-backed distinction | Validation consequence |
|---|---|---|
| Accounting Hub application | AccountingOptionBean derives isFahApp from ImplementationModeCode, using the simplified implementation mode; it does not infer it from the application name or numeric ID range | Require target application classification. Do not classify every non-FAH application as seeded without evidence of origin |
| Transfer mode | The UI transfer lookup excludes its legacy detail mode generally and excludes group-by modes for the FAH branch | Resolve the target's permitted values for that application. A generic lookup membership check alone is insufficient |
| Primary ledger | Accounting-enabled editing is restricted to secondary ledgers; the reviewed EO validates CaptureEventFlag on insertion or change | Preserve primary-ledger accounting/capture invariants and reject attempts to evade them through FSM |
| Secondary ledger | EnabledFlag is editable; valuation support governs the primary-ledger-amount control, which becomes read-only after relevant journal headers exist | Verify ledger category, application valuation capability, and journal-history evidence for a requested change |
| Reporting currency | Published behavior inherits the primary ledger's supporting-reference setting | Do not treat a reporting currency as an independently configurable primary/secondary ledger |
| Supporting-reference balances | Ledger-level maintenance is distinct from the application-level default. Seeded applications retain application-level enablement; Accounting Hub can disable that application default | Do not reject a permitted ledger-level change merely because the application is seeded; do not alter application defaults through this task |
| Cost Management | The lookup and EO prevent disabling ledger-level supporting-reference maintenance | Resolve application identity from target metadata and preserve its restricted domain; never encode a tenant application ID in a helper |
| Launch options missing | UI GL-transfer fields depend on a launch row and can display inherited values rather than stored overrides | Do not synthesize launch rows, worker counts, or batch sizes from another application's values |
| Transaction account definition | The UI conditionally renders its selector; FSM exposes a separate native assignment contract | For this user-directed FSCR TAD policy, canonical ApplicationId > 30000 identifies FAH and blocks new or replacement nonblank assignments. ApplicationId <= 30000 continues through normal identity/status/COA checks; no separate FAH-mode lookup is required. Missing/invalid application identity blocks assignment. Paired clears remain subject to native validation; omitted assignments remain unchanged. This threshold is the TAD policy, separate from the source UI's implementation-mode test |

## Source Evidence and Release Boundaries

When reporting a blocker, never expose application IDs or the internal
classification threshold. For a TAD application-policy rejection, say:
"TAD assignment is supported only for seeded applications." Follow the
Disclosure Rules in `ora-resource/ora_error_handling.md` for unresolved identity
and sanitized diagnostics.

For REST reference checks, distinguish service metadata from observed query
behavior. The reviewed application LOV exposes identity fields and a type
finder, but hides ApplicationTypeCode from its payload. The finder filters
application origin, not the ImplementationModeCode used by Accounting Options.
EventClassName is not queryable in the reviewed target metadata; use the
application finder and exact local comparison. The journal category LOV returns
JeCategoryName, which must not be relabeled as the portable FSM JeCategoryKey.
Re-describe on the selected target rather than fixing these capabilities for
every release. Apply the bounded read-only HTTP 500 retry policy in
`ora-resource/ora_error_handling.md` before treating a transient failure as an
evidence gap. Recovered requests continue normally; only unresolved required
evidence after permitted retries prevents the affected validation from passing.

The finder implementation is in
`fin/components/ledger/xla/accountingMethodSetup/eventModels/restModel/src/`
under `oracle/apps/financials/subledgerAccounting/accountingMethodSetup/eventModels/restModel/`:
`view/SubledgerApplicationRestVO.xml`, `view/SubledgerApplicationListVO.xml`,
and `applicationModule/EventModelsRestAMImpl.java`. The corresponding model
`entity/SubledgerApplicationEO.xml` validates the application-type value through
its lookup accessor; do not invent the code-to-label mapping.

Source paths below are relative to `fusionapps/`. They record the reviewed
implementation without embedding a developer host, view label, sample ledger,
sample application, effective date, or UI session URL into runtime behavior.

The accounting-options root is
`fin/components/ledger/xla/sharedSetup/accountingOptions/`.
Within it, the package prefix is
`oracle/apps/financials/subledgerAccounting/sharedSetup/`.

| Evidence | Relative source and relevant member | Establishes |
|---|---|---|
| Task registration | fin/fun/db/data/FinFunShared/SetupTaskBusinessObjectSD.xml, task row XLA_MANAGE_SUBLEDGER_ACCOUNTING_OPTIONS | Three enabled FSM objects; do not infer cross-object order from display order |
| Portable keys | fin/fun/db/data/FinFunShared/SetupBusinessObjectSD.xml, the three object rows | Ledger/application alternate keys, obsolete application-name attribute, event-class keys |
| Search and edit selection | AccountingOptionSearch.jsff, its PageDef, AccountingOptionBean.onEdit and searchRowSelectionList | Current ledger/application selection and implementation-mode classification |
| Accounting UI | AccountingOption.jsff and AccountingOptionPageDef.xml | Conditional fields, bound validation, manage permission, warning interactions |
| System UI | SystemOption.jsff and SystemOptionPageDef.xml | Required launch fields, conditional error limit, editable event-class overrides |
| Ledger entity | model/src/{package-prefix}accountingOptions/model/entity/LedgerOptionEO.xml and LedgerOptionEOImpl.java | Key uniqueness, lookup domains, capture-event validation, updateability, supporting-reference transition checks |
| Launch entity | model/src/{package-prefix}accountingOptions/model/entity/LaunchOptionEO.xml and LaunchOptionEOImpl.java | Required launch fields, error-limit range and coupling, positive GL overrides |
| Event-class entity | model/src/{package-prefix}accountingOptions/model/entity/EventClassOptionEO.xml and EventClassOptionEOImpl.validateInsertionError | Composite key, valid journal category, unique application/entity resolution |
| Filtered values | uiModel/view/LedgerOptionVO.xml and model/view/SrLookupValuesVVO.xml under model/src/{package-prefix}accountingOptions/ | FAH transfer-mode filtering and Cost Management balance-mode filtering |
| Derived display defaults | LedgerOptionVORowImpl.getCalcSrBalanceFlag; AccountingOptionBean.getGlProcessUS and getGlProcessesValue | Null-to-application SR fallback; GL fallback must not be materialized as a user override |
| FSM implementation | model/src/{package-prefix}accountingOptionsService/model/applicationModule/AccountingOptionsServiceAMImpl.exportData and importData, and service view XML files | Native migration, target key remapping, missing-reference row errors, per-object commit behavior |

UI Java files reside in `ui/src/{package-prefix}accountingOptions/ui/bean/`;
page fragments in `ui/public_html/{package-prefix}accountingOptions/ui/page/`;
PageDefs in `ui/adfmsrc/{package-prefix}accountingOptions/ui/page/`.

Oracle Financials 26D was the newest publicly accessible documentation found
during this review; the 27A documentation endpoint was unavailable. Recheck the
latest release and target capability before executing release-sensitive changes.
Relevant official references:

- [Subledger Accounting Options](https://docs.oracle.com/en/cloud/saas/financials/26d/faisl/subledger-accounting-options.html)
- [Supporting-reference balance maintenance](https://docs.oracle.com/en/cloud/saas/financials/26d/faiac/opt-out-of-supporting-reference-balance-maintenance.html)

The published balance-maintenance guidance prohibits re-enabling a disabled
ledger setting. The reviewed EO contains an exception guarded by
`ConfigurationUtil.isFAHSupRefTurnOffOverrideEnable()`. Treat that as a
view-specific conditional capability, not universal release support. Block the
reverse transition unless supported target evidence establishes that exception;
never enable an internal feature switch as part of this skill.

The EO's capture-event check and UI handling for a missing launch row must also
be verified against the target release before claiming equivalent server
enforcement. FSCR preflight retains these checks even when import validation is
less restrictive. UI controls and rendering conditions describe presentation;
they are not permission probes for this FSM-only route. Do not request manual
UI checks or claim that a successful read establishes write permission. Core
owns actual FSM authorization and reports any denial without bypass or replay.

## Failure and Persistence Contract

Classify failures using the repository error taxonomy. Record stage, task,
environment, rule outcomes, missing evidence, safe artifact references, and next
action under the current project. Preserve partial object successes and a
non-success result when any row fails. Status and diagnostics are performed only
for a later explicit request, through core's declared status workflow. Report
the last status and safe next-check path on timeout; do not start a polling loop
after initiation or keep checking a nonterminal result automatically.
Never replay an import after an uncertain result without reconciliation and
renewed core approval. Core retains protected preflight/preview/approval artifacts in the selected
project under its existing file-based retention and cleanup policy. Durable
status reports contain only permitted sanitized summaries. Credentials and
token caches remain outside the repository.

## Validation Graph and Core Handoff

The graph first performs only the selected reference GETs, or records that
existing evidence makes them unnecessary. It then evaluates supplied target evidence, validates inputs, checks
dependencies, applies omission/default policy, enforces design rules, and
returns `VALIDATED_FOR_CORE` or `BLOCKED`. The reference file uses
`evaluate_result` for local artifact evaluation and `reference_lookup` for the
separately declared core REST reads. The REST checks can establish application,
ledger, event-class and category identities; they cannot replace the FSM option
baseline, portable category mapping or missing capability evidence. Native
exports and all setup writes remain in the selected shared/core FSM workflow.

`MSAO.READY_FOR_CORE` means the pillar checks passed for the supplied facts. It
does not mean a package was imported or that live validation, core Task Hooks,
approval, or post-import verification passed. At runtime, missing conditional
evidence blocks only requests that need that evidence; unrelated changes must
not require a transaction account definition or journal-history lookup.
