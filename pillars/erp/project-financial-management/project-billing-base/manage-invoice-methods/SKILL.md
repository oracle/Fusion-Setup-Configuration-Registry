---
skill_id: "erp.project-financial-management.project-billing-base.manage-invoice-methods"
name: "Manage Invoice Methods"
description: "Prepares, executes and verifies supported invoice-method FSM creates and bounded non-destructive maintenance through the governed Data Loader workflow."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Billing Base"
functional_area_code: "ORA_PJB_PROJ_BILLING_BASE_FA"
task_code: "PJB_MANAGE_INVOICE_METHODS"
task_name: "Manage Invoice Methods"
parent_skill_id: "erp.project-financial-management.project-billing-base"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "import"
execution_mode: "hybrid"
owner_team: "ERP project financial management pillar team"
version: "0.3.8"
inputs:
  - "invoice_method_request"
  - "target_reference_evidence"
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
outputs:
  - "invoice_method_preparation_result"
  - "invoice_method_execution_result"
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "core.fusion-api.apps-common.lookups"
  - "core.fusion-api.rest-api-client"
  - "shared.common.manual-tasks"
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
uses_core:
  - "core.runbook"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-billing-base/manage-invoice-methods/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-billing-base/manage-invoice-methods/current/"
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
  - "Delegates approved status updates for verified routed variation rows to the Run Book skill."
  - "Prepares local project guidance, validation evidence and token-usage records."
  - "Delegates approved supported invoice-method creates and bounded ordinary maintenance to core.data-loader in FSM mode, and before/after exports to shared.setup-export.task-level-export; these operations change target setup and create export processes."
required_privileges:
  - "Privilege for the implementer to access Manage Invoice Methods and applicable reference/usage views."
  - "The owning Data Loader and FSM workflows must establish current target import/export access and all required privileges before execution."
---

# Manage Invoice Methods

For native FSM execution follow this task's [public Core import handoff](references/core-import-handoff.md), including retained preflight, final-archive rule evaluation, preview, approval and archive verification. This handoff uses the current installed public Core contracts; local validation does not authorize submission.

## Purpose

Prepare, execute and independently verify supported custom invoice-method setup through the governed FSM workflow. Resolve current target references and preserve exact requested-change and saved-state evidence.

## Run Book completion for routed variations

Check the current request and task handoff for the originating variation before preparing the execution preview. A direct parent request follows the regular parent workflow and preview. A variation row already in a Run Book is eligible only if the current request and handoff include its catalog task code.

- `PJB_MANAGE_INTERCOMPANY_BILLING_INDICATOR_ON_INVOICE_METHODS`
- `PJB_MANAGE_INVOICE_METHOD_BILLING_EXTENSION_ASSIGNMENTS`

1. Keep the parent and each requested variation in the plan. Before presenting the parent execution for approval, use the selected Fusion profile and Run Book to resolve their assigned rows by catalog task code. Record the Run Book ID, the parent and variation `ParentWorkerJourneyId` and `WorkerJourneyTaskId` values, and the exact requested change for each variation in the project execution context. If a row is missing or ambiguous, report its unresolved tracking and leave it pending.
2. Add the exact variation row and proposed **Completed at 100% after successful readback** update to the same preview as the parent execution. Present the setup and Run Book updates for approval together. An explicit end-to-end auto-approval for the current request covers the exact conditional Run Book updates disclosed in this preview. An approval scoped to import covers that import alone.
3. After the approved parent execution reaches terminal success, independently verify the saved setup for each requested variation through this skill's supported readback. Resume this step from the saved execution context when verification happens in a later turn. Reread the recorded parent and variation rows in the same Run Book.
4. When the parent is Completed and the exact approved variation is verified and still Not Started, call the [existing Run Book task update](../../../../../core/runbook/SKILL.md#update-the-current-task) with that variation's allocation and task IDs and the payload `{"status":"completed","taskPercentage":100}`. Skip a row already Completed. Leave rows with missing evidence, unexpected status, or a missing approval pending and explain the reason. For an uncertain write, read the row and follow the Run Book recovery procedure before any further action.
5. Refresh the live Run Book after reconciliation and show its actual statuses. Keep the preview, readback, update result and final Run Book read with the execution evidence.

## Scope and execution boundary

Use this skill for Manage Invoice Methods under Project Billing Base, task PJB_MANAGE_INVOICE_METHODS. Invoice identity is I plus the exact method name; a revenue method with that name is a separate identity.

Normal supported native execution selects core.data-loader in FSM mode through its documented public workflow or execution instructions. The operation matrix below defines the supported scope. The compiled task graph validates preparation and returns the handoff to that owner; it never submits an import or proves saved state. Complete the owner's active Run Book, catalog, task rules, identity, immutable-artifact and approval gates before submission. Do not use direct framework functions, a direct CRUD endpoint, readiness overrides or an alternate executor.

The mode is hybrid because the executing agent resolves business intent, evaluates the authored rules and prepares the native artifact using the supported REST/export owners; core.data-loader executes it. Customers provide business names and choices; the executing agent derives the native fields and per-parent operation/profile bindings through the documented preparation workflow. For new ordinary fee assignments, reference identity/kind checks finish before packaging, while Fusion's mandatory assignment validator owns execution-time date eligibility under the reference resource's explicit native_validation_pending contract. Preparation must expose that pending check; only native completion plus independent exact readback can verify it. Separately requested manual implementation belongs to shared.common.manual-tasks.

Deletion of any kind and mutation of seeded records are permanent scope exclusions, not pending qualification. This includes deleting a parent, assignment or translation, child replacement implemented by remove/recreate, delete-by-omission, and implicit deletion from entity setters or classification replay. Reject any operation with those effects, including cleanup; do not offer a test or override to enable it. Known seeded origin remains protected even after rename or export.

Plain Amount Based and plain Rate Based methods are first-class supported flows:
choose Extension Based and supply zero assignments. Extension Based is the native
mode name; it does not require an extension assignment. Neither flow needs a
process configurator or event type. Rate Based requires independently resolved
labor and nonlabor schedule types; Transfer Price in either field requires
intercompany Yes. The method chooses schedule types, not named bill-plan rate
schedules. Financial plan types, budgets/forecasts, period profiles and spread
curves are not prerequisites for this definition task.

## Read order

1. [Inputs](ora-resource/ora_input_validation.md)
2. [Reference resolution](ora-resource/ora_reference_lookups.md)
3. [Dependencies](ora-resource/ora_dependency_readiness.md)
4. [Defaults](ora-resource/ora_defaulting_rules.md)
5. [Design gates](ora-resource/ora_design_enforcement.md)
6. [Errors and recovery](ora-resource/ora_error_handling.md)

These resources define preparation gates and the supported operation boundaries. A compiled registry is preparation metadata, not evidence that target references resolved or configuration was saved.

## Workflow

1. Confirm project, exact environment, task access, requested operation, classification, assignment mode, intercompany purpose and language scope. Review prior project evidence. Keep customer values and execution evidence in the project workspace.
2. Acquire fresh bound native baseline/template exports through shared.setup-export.task-level-export, then resolve invoice identity and every applicable reference using the reference resource. Apply the maintained seven-name seed catalogue plus fresh unfiltered parent/translation collision inventory. Use current target choices and installed languages; candidate names and samples do not establish eligibility. A partial read blocks the affected check.
3. Apply input checks, applicable defaults and design gates to every proposed parent. Compare complete parent, assignment and affected translation state before maintenance. Evaluate usage applicability for the exact delta. A fully compared unchanged request is a local no-op with no import; never replay an existing percentage parent as a no-op.
4. Derive and retain an explicit operation and supported profile binding for each parent from the business request and matrix below; ask for clarification only when business intent is ambiguous. Materialize the exact target template with all deliberate parent/child/language fields and original metadata. Present target, operation, requested delta, preserved state and immutable artifact to core.data-loader's authoritative approval workflow. Submit once through that owner; use its finite status polling and row diagnostics. Do not create dependent setup, bill plans, billing events, invoices or business jobs here.
5. After terminal completion, obtain a separate fresh populated export through the owning export workflow. Compare every requested persistent field, complete target assignments and affected language rows, plus all non-target exported groups against the baseline. Return verified only after exact reconciliation; native success or a Run Book status alone is insufficient. On partial/unknown outcomes retain diagnostics and successful state; do not automatically replay.

## Native package and supported execution

`CSVExportImportSupportedFlag=Y`. Export a template/spec through `shared.setup-export.task-level-export`; populated baseline exports require their explicit requested scope. Save all exports under the selected project's exports directory. Route setup-data validation to `shared.validation.setup-data-validator` and reference validation to `shared.validation.reference-data-validator`. Those generic skills do not supply a missing task reader automatically.

The native representation contains `ORA_PJB_BILLING_METHOD.csv`, `ORA_PJB_BILLING_ASSIGNMENTS.csv`, `ORA_PJB_BILLING_METHOD_TRANSLATION.csv` and original `ASM_SETUP_CSV_METADATA.xml`. Preserve exact headers, invoice scope, parent/child joins and metadata. A header-only template proves schema, not reference records, import acceptance or readback completeness.

Every supported import runs through `core.data-loader` using its current supported workflow/directives and its own task validation, source review, immutable artifact, approval, submission, status and recovery contract. This skill supplies domain facts; it never imports or calls framework Python functions, wraps private helpers, or implements transport/authentication. Do not recursively call a loader or start an export process from a lookup node. Outer-workflow acquisition and lookup consumption are separate stages.

The supported operation matrix below is enabled for normal governed execution; it does not require a new qualification run or synthetic fixture. Resolve compatibility and current references on each target. Qualification evidence does not grant broader field/null/default, maintenance or batch behavior. Native rename, seed mutation, class/mode transitions, deletion, child replacement/removal and percentage update/replay remain unsupported. Description maintenance, its explicit blank and independent-language handling, and assignment scalar updates are enabled only within the exact matrix below; this does not enable general clearing or propagation. No delete action is established by native row omission.

FSM and CSV describe the same native package/format pair. REST transport for FSM does not establish direct method CRUD. No standalone ESS, FBDI or HDL execution route is selected. Record capability gaps with their owner; do not switch channels to bypass them.

## Result and durable evidence

Return a structured record with task code/name, environment/project, operation, requested delta, current rule/stage, per-record outcome, observed reference evidence, defaults/provenance, preserved state, errors, artifact references, external process identifiers when actually returned, verification status and one next action. Use `prepared`, `blocked`, `unsupported`, `no_change`, `manual_verification_pending`, `failed`, `partial` or `verified` according to actual evidence. `prepared` never means saved or verified.

Register durable artifacts under the manifest's project locations and append the configured token-usage estimate. Use the project artifact/version/state services through their documented workflows or execution instructions. Redact credentials, authorization codes, tokens, private keys and sensitive payloads; authentication caches remain solely in the core authentication service's approved external storage.

## Assisted artifact and authentication safeguards

Before a delegated export, response download or evidence write, apply the artifact safety contract in ora_error_handling.md. Bind the selected project and canonical destination, reject traversal, escaping symlinks and overwrites, use a fresh controlled directory, and retain preflight and resulting artifact evidence. These are assisted-workflow duties; they do not assert that the generic REST or FSM writer enforces project containment or provides race-proof persistence. If the checks or safe destination cannot be established, block that affected handoff through the owning workflow. Do not add a task-local writer or call private framework functions.

This task owns no authentication or token cache. Use only the selected owning client's core authentication workflow and its approved private external cache, preserving the selected environment, issuer, client, service and scope, with expiry validation. Preserve its permissions, symlink and atomic-write safeguards; never inspect cache contents for diagnostics. The current provider isolates OS users and OAuth/client/service profiles; it does not establish distinct Fusion-user cache binding for multiple Fusion accounts sharing that context. Do not claim that guarantee or use a conflicting or uncertain account context. Stop that affected handoff and resolve the selected identity through the owning authentication workflow. Provider-level hardening stays with the core/shared owners and is not implemented in this skill.

## Supported operation matrix

The matrix below defines the supported native setup operations and their limits. It does not establish downstream invoice calculation or support every possible field combination. Preserve current template compatibility; applicability starts at 11.13.26.10.0 under the reference catalogue policy, without a newer-release upper bound. Newer releases are not rejected solely for their version.

| Operation | Supported profile and limits |
|---|---|
| Ordinary create | New custom Amount Based / Extension Based, Active Y, intercompany N, no assignments, explicit PROJECT_CONTRACT_LINKAGE calculation level |
| Rate create | New custom Rate Based / Extension Based, PROJECT_CONTRACT_LINKAGE, no assignments. Labor and nonlabor choices are independently resolved and explicit; TRANSFER_PRICE requires intercompany Y. Directly verified pairs are BILL_RATE/COST, BURDEN/BURDEN and COST/BILL_RATE with intercompany N, and TRANSFER_PRICE/TRANSFER_PRICE with intercompany Y, all Active Y; BURDEN/TRANSFER_PRICE with intercompany Y is also verified Active N. Other currently eligible rate pairs follow the reviewed independent-field contract, not a claim that each cross-product was tested. Inactive create support is limited to that evidenced intercompany BURDEN/TRANSFER_PRICE empty-assignment profile |
| Percentage create | New custom Percent Complete or Percent Spent / Extension Based, Active Y, intercompany N, PROJECT_CONTRACT_LINKAGE, exactly its corresponding eligible active invoice percentage assignment with deliberately blank TransactionCode. Any additional ordinary fee retains explicit BILLING_EVENT. Percent Complete may additionally carry one distinct eligible active non-predefined custom Current fee invoice extension; this two-child shape has native evidence. Required-only percentage creates are supported without requiring a nonblank sibling assignment. No existing percentage parent may be replayed |
| Ordinary fee create | New custom Amount Based / Extension Based, Active Y, intercompany N, PROJECT_CONTRACT_LINKAGE with one eligible active Current fee invoice extension; or new Rate Based / Extension Based with COST/BILL_RATE, Active Y, intercompany N, same level, with two distinct eligible active non-predefined custom Current fee invoice extensions. Explicit BILLING_EVENT throughout. Require the ordinary extension native date-validation handoff for each new child; no sample reference or invented date |
| Configurator create | New custom Amount Based or Rate Based / Process Configurator Based, Active Y, intercompany N, with either PROJECT_CONTRACT_LINKAGE or LINE and one through ten distinct assignments. Rate profiles retain BILL_RATE/COST. Every assignment must resolve its own currently eligible active PJB_BILLING configurator, exact fixed invoice extension role and eligible invoice event; Active Y, explicit BILLING_EVENT, positive whole unique processing order and derived adjustment N. One/two-child shapes and the three-child Amount/project plus Rate/line composition have direct native evidence; the wider cardinality contract follows the same generic per-assignment importer and EO ceiling of ten, rather than a claim that every count/level cross-product was executed. Preserve exact full keys and every translation; eleven or more is invalid, and zero is outside this supported create profile |
| Ordinary status-only update | Exact existing custom Amount or Rate parent in Extension or Process Configurator mode, ActiveFlag Y to N or N to Y as the sole delta. Preserve non-null class/mode, all seven protected parent fields, descriptions, every complete assignment and language row. Direct native evidence covers intercompany N project-level empty Rate/Amount, project-level Amount with one ordinary fee, project-level Amount with one configurator, and line-level Rate with two configurators. Other unchanged eligible ordinary designs follow the reviewed unprotected ActiveFlag setter and existing-key matching contract as source-backed generalization; they are not individually tested cross-products. No percentage parent replay; no inference of unused state |
| Explicit descriptions and languages | Existing custom Amount/Extension empty-assignment parent with unchanged class/mode/status/protected fields. Support explicit nonblank or blank parent/source-following descriptions with all language values supplied deliberately. Support a resolved non-source installed-language description with SourceLang set to that language, and later parent/source-language description change preserving that independent row exactly. Preserve every name, language key and unrequested field. This proves exported blank and explicit language preservation, not database null/empty distinction, omitted-header preservation, translated names or automatic propagation |
| Ordinary assignment maintenance | With ordinary parent fields and all translations unchanged, support: one eligible non-predefined active custom fee added to an empty Rate/Extension method; one existing custom fee ActiveFlag Y to N on a two-fee Rate/Extension method; one Amount/Configurator LINE processing order changed to an unused positive whole value with its other child/order preserved; one Rate/Configurator project child's event changed to another currently eligible invoice event. Existing child full keys and every unrelated field must survive. Source matching resolves existing keys before setters; persistent full-key/value preservation is verified, not a runtime numeric-ID measurement. No configurator deactivation, identity replacement, percentage replay or child removal |
| Bounded bulk | Retain the previously verified homogeneous two-parent ordinary create/status, three-parent Rate create, two-parent percentage create with one Percent Complete and one Percent Spent parent, either both required-only or with the supported custom Current fee on Percent Complete, and two-parent configurator create shapes. Also support up to five evidenced ordinary status-only profiles in one archive, the six-parent mixed create composition described below, the four-parent assignment-maintenance composition above, and a two-parent mixed operation: one ordinary Amount/Extension empty create plus one existing same-profile ActiveFlag Y to N preserving its complete independent-language group. Every parent must independently match its profile; no atomicity or throughput promise |

The six-parent mixed create composition is two empty Rate/Extension parents (intercompany N COST/BILL_RATE Active Y and intercompany Y BURDEN/TRANSFER_PRICE Active N), one Amount/Configurator LINE two-child parent, one Rate/Configurator project one-child parent, one Rate/Extension two-custom-fee parent and one Percent Complete parent with its required percentage extension plus one custom fee. These batch sizes describe observed shapes, not Fusion product limits. The retained two-parent configurator-create composition may use the widened one-through-ten assignment cardinality independently on each existing Amount/project and Rate/line profile. This does not enable other parent-batch compositions or larger parent counts; those remain unqualified.

Resolve actual extension/configurator/event names and installed languages from the target. No tenant fixture name, language code or numeric identifier is packaged. Complete baseline, source-backed restriction applicability, current reference eligibility and independent exact readback remain mandatory for each actual record. Verification covers native setup persistence within the selected profile. Downstream billing calculation requires its own validation.

### Native preparation and reconciliation

Bind a current native template and original metadata. Set every parent header deliberately; blank inapplicable rates in supported creates are deliberate values, never general preserve instructions. Supply AsmFlag Y as the transient migration control; exported blank is not a persistent-value mismatch. Resolve complete current installed languages and explicit source language, with all joins. Reject seed/export/translation/batch collisions before create because alternate-key matching can update an existing identity.

Serialize all nine child columns deliberately. Resolve each child's role before assigning TransactionCode: the required Percent Complete/Percent Spent child is deliberately blank, while ordinary fee children (including an optional fee under a percentage parent) and configurator children use explicit BILLING_EVENT. BillingAssignmentEO permits blank for EXTENSION_BASED; its non-null requirement applies to PROCESS_CONFIG_BASED. Do not infer a native-import default or copy one child's value onto another. Required-only single-parent and supported two-parent percentage packages may proceed even when every assignment TransactionCode is blank; no nonblank sibling is required. For the corresponding required percentage child under EXTENSION_BASED only, the entity contract accepts saved TransactionCode blank or BILLING_EVENT. Retain prepared and readback values separately: a blank-to-code difference is not exact native equality and does not alone invalidate this supported assignment. Verify the exact resolved required extension, active state, blank configurator/event references and order, plus all other parent/child/language values and unrelated-state preservation. Keep export observations distinct from separately supplied database evidence; an exported blank alone does not prove a database null. Do not generalize this accepted-value rule to ordinary fee or configurator children, conceal another mismatch, add unrequested assignments or replay existing percentage parents. Configurator EventAdjustFlag N is a transient eligibility input; verify persistent event linkage and current event eligibility rather than requiring stored N. Never rely on implicit setters, omitted headers, prior-row inheritance or numeric IDs.

Every proposal must pass normal input, reference, dependency, design and artifact gates without override. Whole-archive approval covers the exact immutable archive and per-parent expected groups. A preparation result is only prepared, retaining any declared native_validation_pending extension-date check; verified requires finite owner completion, available row diagnostics and separate fresh native export reconciliation of every persistent target field, child group, translation/source-language relationship and non-target group. A correct parent with incorrect children is failed reconciliation.

## Error Handling

Apply ora_error_handling.md to preparation, submission, polling, reconciliation and persistence failures. Classify input validation, catalog mismatch, auth/authz, transport/environment, Fusion API, process timeout, process failed, artifact persistence or approval blocker. Retain redacted stage/message, environment, TaskCode, actual process identifiers, artifact references and recommended next action. On timeout stop at the owner deadline and report last status and elapsed wait; use the existing process for a later check. Retry only known recoverable read/auth failures through the owning bounded policy, never an import automatically.

Validate every proposed row and join against one fresh baseline. Any invalid row, duplicate identity, unresolved applicable reference or incomplete preservation evidence rejects the whole proposal before upload; never silently skip, repair or submit a valid subset. Each parent supplies its own nonblank assignment mode and explicit fields.

Native imports can persist successful rows alongside rejected rows; negative-test evidence confirms this behavior. Do not promise atomicity. Preserve original artifact, process/logs, all available row diagnostics and complete before/after state. Independently classify every proposed identity as confirmed success, failed or unknown, including rows reported successful by the process. Never automatically replay the archive. A requested corrected failed subset requires a new immutable preview and the owning approval workflow after reconciliation. The prior narrow invalid-row test exception does not authorize routine invalid injection or validation overrides.

### Permanent exclusions and remaining qualification

Deletion of any parent/child/translation and all seeded-record mutation remain permanently excluded. Any transition or percentage replay that removes/recreates assignments is also excluded. Rename remains blocked because the native name is the matching key and there is no qualified old-name selector. Other protected parent changes remain blocked because a complete restriction-specific usage reader or imported enforcement is unavailable. Keep general scalar clears, translated-name changes, automatic language propagation, omitted-header preservation, unlisted assignment operations, unlisted create combinations and unlisted batch shapes unsupported. The explicit description blank in the matrix is the sole qualified clear; no absence/delete semantics follow from it.

Normal supported operations use the matrix without another synthetic qualification prerequisite. Future evidence collection requires a separate exact non-destructive contract before execution; the completed test-only qualification extension is retired. Do not infer permission to test deletion, seeded mutation or percentage replay. Existing ordinary status/text and insert-only/same-key assignment applicability can return not_applicable only under the reference resource's precise preserved-state policy; it never means unused.

The evidence establishes setup persistence within the bounded profiles. It does not establish downstream invoice calculation, arbitrary throughput, provider hardening or merge readiness. Git push and publication retain their separate authorization requirements.

## Review responsibilities

The Project Billing SME or pillar lead, FSCR A-Team/core reviewer and applicable QA reviewer assess this package. Technical audit, business qualification, test authorization, Git push and publication are separate decisions. No source research receipt or approval is customer configuration evidence.

Public functional context: [Oracle 26D Create Invoice Methods](https://docs.oracle.com/en/cloud/saas/project-management/26d/fapfm/create-invoice-methods.html). Oracle's current Project Management documentation landing page resolves to 26D; the 27A topic was unavailable when checked. Native package release and source-series version must be assessed separately from the public guide.
