---
skill_id: "erp.project-financial-management.burdening.manage-burden-cost-codes"
name: "Manage Burden Cost Codes Setup Task Guidance"
description: "Validate, compare, export, create and prepare unchanged-code updates using native six-column FSM packages and documented Codex/Data Loader workflows."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Burdening"
functional_area_code: "PJF_BURDENING"
task_code: "PJF_MANAGE_BURDEN_COST_CODES"
task_name: "Manage Burden Cost Codes"
parent_skill_id: "erp.project-financial-management.burdening"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP project financial management pillar team"
version: "0.4.4"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "target_environment_and_release"
  - "requested_operation_and_burden_cost_code_values"
  - "verified_current_state_and_reference_evidence"
  - "current_target_grants_rest_evidence_when_effective_reporting_yes"
  - "confirmed_workflow_business_iana_timezone_when_create_start_omitted"
  - "explicit_operation_and_original_field_presence"
  - "native_template_and_operation_contract"
  - "prepared_native_csv_package_for_import"
  - "immutable_preview_and_execution_approval"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "burden_cost_code_change_plan"
  - "burden_cost_code_validation_result"
  - "burden_cost_code_execution_diagnostics"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/burdening/manage-burden-cost-codes/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/burdening/manage-burden-cost-codes/current/"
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
oracle_supplied_guidance_files:
  - purpose: "Required inputs and field shape"
    location: "ora-resource/ora_input_validation.md"
  - purpose: "Reference lookup contracts and missing authority"
    location: "ora-resource/ora_reference_lookups.md"
  - purpose: "Conditional dependencies and readiness"
    location: "ora-resource/ora_dependency_readiness.md"
  - purpose: "Entity defaults and unverified import behavior"
    location: "ora-resource/ora_defaulting_rules.md"
  - purpose: "Business rules and operation blockers"
    location: "ora-resource/ora_design_enforcement.md"
  - purpose: "Execution gates, diagnostics and recovery"
    location: "ora-resource/ora_error_handling.md"
oracle_supplied_guidance_status: "Unchanged-code updates and optional clears require the design owner's date-transition capability gate; a valid final interval alone does not establish native transition support. Description, EndDateActive and ExpenditureTypeName clears use native empty cells and full baseline preservation. Runtime verification requires terminal status, row-error checks and independent populated export comparison. Current six-column transport has no DFF value columns. Rename and delete remain unsupported."
side_effects:
  - "Planning persists project artifacts and run diagnostics."
  - "A supported import may be delegated to core.data-loader only after all task readiness and execution approval gates pass."
required_privileges:
  - "Access to Manage Burden Cost Codes, task CSV export, selected reference reads, and Data Loader upload/initiation/status. Verify effective access through the owning services; a role name alone does not prove access."
---

# Manage Burden Cost Codes

## Purpose

Use this skill for burden cost code CSV export, comparison, creation and
unchanged-code maintenance under
Project Financial Management / Burdening. The catalog identity is
`PJF_MANAGE_BURDEN_COST_CODES` in `PJF_BURDENING`; all three availability and
export/import flags are `Y`. Preserve generated catalog metadata.

Only Oracle-seeded identifiers and verified product contract values may be fixed
in this skill: task/area codes, native member and field names, classifications,
enums and field limits. Recheck the current catalog/template before execution.
Resolve environment, release, project, Run Book, process IDs and reference
identities from the selected workflow. Take code, dates and optional business
values from the current request; never reuse a previous test's values or results.
Synthetic offline fixtures are test inputs only, never runtime defaults.

## Runtime boundary

Do not use Fusion task UI, screenshots, unsaved rows or reopened pages for
runtime input acquisition, reference checks, defaults, validation or readback.
Use only the selected framework's documented workflows and public CLI entry
points, or the Codex directives in this skill and its owning resources. Never
import or call internal framework Python functions, or invoke the optional
offline task helper as a runtime evaluator or source-preparation executor.
Codex applies the business rules and authors the original native source using
ordinary archive/CSV tools before Data Loader captures it.

Missing workflow evidence stops at its documented blocker; it never selects a
browser fallback.

## Supported scope

| Operation | Contract |
| --- | --- |
| Export template or current data | Use shared.setup-export.task-level-export; select populated data explicitly for state checks. |
| Compare | Match the exact code in a fresh, complete, target-bound populated export; compare all six fields. |
| Create | Only new codes with verified absence, valid fields and applicable reference checks; submit the native CSV package through core.data-loader. |
| Existing-row update / expiry | Prepare a complete six-field desired row for one exact existing code, retaining omitted baseline values and applying explicit valid replacements. Apply the design owner's date-transition capability gate before packaging; some valid final intervals remain held. Permitted updates use the same native Data Loader session and require fresh independent exported readback. |
| Explicit optional clearing | Clear Description, EndDateActive or ExpenditureTypeName in an unchanged-code update with a native empty cell, preserving omitted values; apply design gates and normal approval; verify saved blanks after terminal import. |
| Rename or delete | Unsupported. Never submit a new code as a rename substitute or invent a delete marker. |
| Additional setup | Cost bases, structures, multipliers and processing methods belong to other tasks. Burden-code descriptive flexfields are visible in this task's UI but unavailable in its native CSV transport. |

An end date supplied **when creating** a code is supported input; end-dating an
existing code is an explicit update requiring its saved baseline. Compare intent
returns `ALREADY_MATCHES` only after complete equality, otherwise exact differences.
Explicit create against any existing code returns `ALREADY_EXISTS`; update is never
inferred from create. Never rename a requested fixture to avoid a conflict.

## CSV contract

CSV is the only setup-data channel. Its transport is an FSM task package; `FSM`
in catalog metadata names that transport, not a second task execution channel.
Do not route this task's setup writes through another loader or direct object API.

The task-owned member is `PJF_IND_COST_CODE.csv`, in this exact order:

```csv
IndCostCode,Description,StartDateActive,EndDateActive,ReportDirectFlag,ExpenditureTypeName
```

Use a current task-owned template and its ASM metadata. Preserve package structure,
member names, encoding and metadata through the shared export/loader workflow.
A bare CSV is not a complete native import package. Do not invent action columns,
IDs, task metadata or operation markers. Import requires an original task-owned
native ZIP source, bound to the selected runbook task. For create or unchanged-code update use
the Codex native source preparation directive below with the current empty
native template, validated business inputs and bound environment.
The original source artifact must be prepared before starting Data Loader; source
authoring does not persist a loader snapshot or approval. Core captures that
source in memory and preserves its ZIP bytes for upload. Its own generated
payloads and approval state remain governed by the core memory policy.

| Business field | CSV field | Create behavior |
| --- | --- | --- |
| Burden Cost Code | IndCostCode | Required, nonblank, at most 30 characters. Preserve exact case and spacing. |
| Description | Description | Optional, at most 250 characters. Blank when omitted. |
| From Date / Start date | StartDateActive | Supplied valid date wins; omitted create start uses the confirmed-business-timezone policy, never task UI. |
| To Date / End date | EndDateActive | Optional; on or after the start date, including equality. |
| Report as Direct Cost | ReportDirectFlag | Optional Y/N. Omitted or empty becomes explicit N; preserve supplied Y. Explicit null is invalid. |
| Expenditure Type | ExpenditureTypeName | Optional exact name; blank when omitted. A supplied name must resolve uniquely and have BTC classification. |

Accept ISO `YYYY-MM-DD` or native `YYYY/MM/DD` at intake. Serialize dates as
`YYYY/MM/DD` only when the current native template/export confirms that encoding.
Ask about ambiguous dates instead of guessing. For create, omitted, empty or null
description/type/end date become empty cells; retain their original presence in
memory for validation. The default resource separately defines update clearing
and omission preservation; a blank cell alone does not express business intent.
The common native import preprocessing handles an empty expenditure name as a
null internal type; the default resource explains the remaining update verification limit.
Never add an ExpenditureTypeId column.

Code is mandatory create intake; a valid native start date must be resolved
before source capture. A supplied valid date wins. For an omitted create start,
use the confirmed-business-timezone Codex policy in the default resource.
Ask for missing code and unresolved timezone/date context together. Explicit
empty, null, clear or invalid dates are not omission and cannot be defaulted. Do not ask for an omitted optional field, processing method,
project unit or a waiver for optional-field absence. CSV quoting must preserve
commas, quotes, Unicode and embedded newlines; use a CSV parser/writer.

## Resource and execution order

Read these resources before evaluating a task:

1. [Input validation](ora-resource/ora_input_validation.md).
2. [Reference lookups](ora-resource/ora_reference_lookups.md).
3. [Dependencies](ora-resource/ora_dependency_readiness.md) and
   [defaults](ora-resource/ora_defaulting_rules.md).
4. [Design enforcement](ora-resource/ora_design_enforcement.md) and
   [error handling](ora-resource/ora_error_handling.md).
5. The [compiled registry](ora-resource/ora_rule_registry.json) and current task
   runtime plan for the exact task. Use the public task-hook data-load or
   task-validator resolve-task-rules workflow; require taskValidationStatus=ready,
   expected rule resources and no unresolved warnings. The development planner's
   planned status and project setup-task-plan status are not runtime prerequisites.

Before evaluation, check exact task code/name and supported scope, unique node
IDs, start node, supported actions, source headings, named resolver definitions,
all prerequisite and transition targets, and readiness of every reachable node.
Stop on stale sources, incomplete contracts or ambiguous identity; do not repair
or compile a graph at runtime or override readiness. Start at the declared
start node, satisfy all prerequisites, apply only the owning resource rule and
follow its observed declared outcome. An undeclared result stops the run. Keep
sanitized node/evidence references and finish only at a declared terminal.

Source validation must compare the compiled nodes and resolver bindings with
current source tables, not trust stored ready flags. Prerequisites are an AND
join. Apply only the reached action: validate_input checks supplied shape and
required values; resolve_dependency checks prerequisite evidence; reference_lookup
uses its one declared source/request/match/mapping contract; apply_default applies
only its documented condition and override policy; design_enforcement applies
the owning policy; evaluate_result classifies prior evidence; execution_gate
checks readiness and exact approval boundaries; error_handler classifies failures
and returns the safe next action; terminal returns only its declared result.
Lookups remain read-only unless a separately declared operation authorizes a
write through its owning executor. No graph action grants mutation permission.
Keep a sanitized task-local record of request fingerprint, current/completed
nodes and outcomes, evidence references, resolver/default findings, missing
facts, preview/approval fingerprints and safe resume stage. Uncertain prior
writes require reconciliation; never infer success, retry or start another task
from a readiness terminal.

The Markdown resources own the rules; regenerate the registry after changes.
Task Nodes return preflight readiness to the runbook. Their terminal signal does
not mean that Fusion setup was created.

## FSCR workflow

1. Enter through router.implementation-router. Reuse the selected project and
   bound target, or follow prevalidation and project initialization for a new
   project. An active Oracle Run Book and exact task-context sequence are
   prerequisites to a Data Loader mutation. Use the existing
   `core/auth/fusionEnv.properties` through core auth; do not copy credentials.
2. Check effective catalog identity, CSV support, target/release and actual
   access through the owning service. Obtain a fresh populated task export via
   shared.setup-export.task-level-export for exact-code absence/comparison.
   A template-only, filtered, stale, incomplete or failed export cannot prove
   absence or an update baseline. Keep exports under the selected project's `exports/`.
   Retain explicit create/compare/update intent. For update, resolve the complete
   exact saved row and intended changes; never convert missing targets into create.
   For omitted create starts, resolve the local business-date policy using a
   confirmed workflow timezone and one aware capture; request missing context
   or an explicit date. Never acquire the date from the task UI.
3. At BCC.REFERENCES, use the public core.fusion-api.rest-api-client workflow
   for the applicable live lookups. Effective reporting Yes, including a
   preserved update value, selects the
   [Grants REST verification](ora-resource/ora_reference_lookups.md#grants-rest-verification).
   A nonempty effective expenditure type selects its declared GET. Codex
   evaluates the client results against the owning reference rules; do not call
   framework functions directly. For effective N and a blank type, neither read
   runs. Omitted create starts select only their local date resolver; no clock API runs.
4. Codex validates every business row against the owning resource tables before
   creating a session, then follows the native source preparation directive
   below. Evaluation and comparison are Codex directives. The task's
   Python helper is an optional offline development aid only; its local success
   is not target authority or live acceptance.
5. Use the current [Data Loader session protocol](../../../../../core/data-loader/references/session-protocol.md)
   and [task-rule execution contract](../../../../../core/data-loader/references/task-rule-registry-execution.md).
   Start one `upload_and_initiate.py --interactive-session` process using the
   selected native source, task context, exact task name and sequence. Retain its
   live handle. At `awaiting_task_rules`, evaluate captured `records` and
   `nativeSources`; do not reread source files. Supply one ordered
   `ruleResults` item per returned resource, with `source`, `status`,
   `issues` and `changes`. Rules cannot modify captured data: cancel and
   revalidate if correction/default serialization is needed.
6. Send `preview` and display the executor's Markdown verbatim. Its approval
   question is `Do you want to proceed with the data load?` Wait for the later
   contextual approval, then send `approve` with the exact `previewId` to
   that same process. The executor owns approval. Never create saved approval
   envelopes, persist previews/hashes/captured payloads, reuse a lost process,
   or use legacy Task Hook approval commands as an alternate submission route.
   Follow the core memory policy even where older project examples differ.
7. Submit once. Return the executor's accepted-initiation output immediately;
   acceptance is not completion. Do not automatically poll or retry initiation.
   On a subsequent status/verification request, use the documented core.data-loader
   status workflow and its public CLI,
   retain row-level errors and partial successes, and obtain a new populated
   export after terminal completion. Compare all six fields for every code.
   Mark business verification passed only when terminal success, no applicable
   row errors and independent matching readback are all established.
8. Persist only sanitized run/validation summaries and allowed artifact
   references under the selected project. Register them and record token usage.
   Do not persist the loader's in-memory plan, source copies or approval material.

A historical developer waiver is not an environment-wide default. If the user
explicitly requests a scoped test exception, follow the current core session's
supported waiver contract, retain the original failure and reason, and never
call an overridden check passed. No waiver supplies an undefined lookup, a
missing Run Book, current-code absence or approval. Normal create does not
require blanket readiness overrides.

## Maintenance and flexfield boundary

Codex applies the operation/presence contract in input validation, obtains saved
state through the declared reference resolver, and materializes updates through
the owning default rules. For unchanged-code update/expiry, retain a complete
before/desired row and every explicit preservation/replace/clear decision. Form
the business desired row without erasing explicit clear intent, then apply the
design owner's capability gates before preparing any native source. Only permitted
changes may execute; require valid effective dates and current conditional
type/Grants evidence. Optional clears use the default resource's empty-cell mapping.
No-op returns NO_CHANGE without a package after capability gates pass, including
an explicit optional clear against an already blank value. Mandatory code/start/
reporting fields cannot be cleared.
The design owner alone defines the date-transition hold and its predicate. Return
its specific limitation before native preparation rather than rejecting valid
customer dates as malformed. Do not implement a two-import workaround, rewrite
CSV/ASM order, or claim that a preflight hold fixes native date-update parity.
Recheck target identity and relevant saved rows immediately before source capture;
if a baseline changed, stop for reconciliation instead of overwriting it. Compare
requests never enter Data Loader. All writes still use its normal preview/approval.

The task has a UI DFF accessor and additional-information expansion. The researched
native migration view and current template expose only the six base fields; they
do not expose context or Attribute columns. Consequently do not copy Expenditure
Categories' DFF mapping, append guessed Attribute columns, rewrite ASM, or bypass
FSM with a direct API. Retain a DFF business request and return a specific native
transport gap before creating a base-only package. An owning Foundation metadata
export may explain configuration only when its documented workflow is selected;
it cannot make this task's missing value-write transport executable. No DFF input
means no speculative metadata/value-set calls and no claim of DFF value parity.

Rename is not update of a non-key cell: the native importer resolves the existing
ID from IndCostCode. The package has no separate old-code/new-code mapping and
excludes the original ID. A renamed CSV row could be a new identity. Hold rename
and delete until a supported identity-aware transport is established. Source and
UI research are evidence, not permission to call native Java methods.
Current changes extend assisted preparation. Runtime verifies saved values
through the declared status and independent export workflows.

## Codex native source preparation

This is assisted authoring of the original task input, before Data Loader starts.
It is not an alternative loader, approval mechanism or Fusion write route.

1. Obtain a fresh empty native template through
   shared.setup-export.task-level-export's template workflow. Obtain current
   code state through that workflow's explicitly requested populated-data mode.
   Follow their documented entry points.
2. Codex inspects the original ZIP using ordinary archive/CSV tools. Require
   integrity, exactly PJF_IND_COST_CODE.csv and ASM_SETUP_CSV_METADATA.xml,
   an empty CSV with the exact ordered six-column header, and task-owned
   completed template metadata bound to the selected environment and release.
   Confirm the metadata's business object is PJF_IND_COST_CODE, its node path
   is /BurdenCostCodeVO/BurdenCostCodeVORow, and its attribute list/types match
   the six-column contract. Reject populated exports and wrong task/target or
   unexpected members. Do not repair or invent metadata.
3. Apply the resource-owned validations, references, defaults and design gates
   to every business row. Preserve the original optional-field presence for
   rule evaluation. Use a standard CSV reader/writer to serialize the approved
   six-field mapping and confirmed native date encoding. For update, use the full
   baseline-plus-changes row with unchanged code, not sparse blank cells; keep
   operation/presence outside the native CSV. Replace only the CSV
   member; preserve the original ASM bytes, ZIP member order and encoding/BOM.
   Include all and only the validated requested records. Stop on any row issue.
4. Reinspect the original source artifact for row count, exact field values,
   member order and unchanged ASM metadata. Retain business-input provenance
   and safe original-artifact references in the project. Supply that original
   native ZIP to core.data-loader's documented interactive-session workflow.
   Do not mutate a captured source or create copies of the loader's protected
   in-memory state, generated payload, preview or approval.

Framework operations remain owned by their declared skills and public workflow
entry points: core auth for authentication, shared task export for templates and
readback, core.data-loader for validation/preview/approval/upload/initiation and
status, and core.runbook for Run Book operations.

## Failure and recovery

Return the exact task, stage, node/outcome, failure class, sanitized finding,
known side effects and one safe next action. Use the classifications in
[error handling](ora-resource/ora_error_handling.md). Never interpret an auth,
transport, incomplete export or malformed reference result as absence.
Stop on uncertain submission; retain known outcomes and reconcile through the
owning service when requested before considering a newly approved retry.
Do not compensate by deleting setup or changing other tasks.

## Tests and happy path

The optional offline helper is under `noship/scripts/burden_cost_codes.py`.
Development-only tests, fixtures, the coverage matrix and live test procedure
are under [noship/tests](noship/tests/test-plan.md). They are excluded from a
deployable skill package. Run offline coverage from the FSCR root:

```bash
python3 -B -m unittest discover -s pillars/erp/project-financial-management/burdening/manage-burden-cost-codes/noship/tests -p 'test_*.py' -v
```

For explicitly selected development testing only, use the short happy-path
request and mandatory inputs in that plan. Normal runtime never launches those
tests or consumes their historical evidence. A local
helper test, registry readiness, imported historical fixture or accepted job
cannot pass the live test. Record `blocked`, `failed`, `not-run` or
`passed` with evidence. Current test results belong to the test run, not product
instructions.

The PFM Pillar Lead/SME reviews task behavior; an FSCR core reviewer reviews the
handoff boundary. Design review, local checks, execution approval and verified
business completion are separate results.
