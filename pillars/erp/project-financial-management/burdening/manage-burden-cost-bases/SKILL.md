---
skill_id: "erp.project-financial-management.burdening.manage-burden-cost-bases"
name: "Manage Burden Cost Bases Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Burden Cost Bases under the Burdening functional area."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Burdening"
functional_area_code: "PJF_BURDENING"
task_code: "PJF_MANAGE_BURDEN_COST_BASES"
task_name: "Manage Burden Cost Bases"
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
version: "0.2.2"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "operation_intent_context (create, update, or reconcile; retain explicit business intent)"
  - "confirmed_business_timezone_and_shared_capture_if_create_start_omitted"
  - "explicit_optional_clear_fields_context (Description and/or EndDateActive; never a native CSV column)"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "erp.project-financial-management.burdening.manage-burden-cost-base-types"
  - "core.fusion-api.apps-common.lookups"
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/burdening/manage-burden-cost-bases/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/burdening/manage-burden-cost-bases/current/"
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
    - "26.10 maintenance"
side_effects:
  - "Reads Cost Base Type lookup values through the selected Apps Common capability."
  - "Delegates FSM export processes and approved imports to their owning workflows."
required_privileges:
  - "Read access to standard lookup PJF_COST_BASE_TYPE and its lookup codes."
  - "Selected FSM export and Data Loader privileges must pass their owning workflow preflight."
---

# Manage Burden Cost Bases

## Purpose

Provide assisted create, reconcile and non-key update guidance for
PJF_MANAGE_BURDEN_COST_BASES under Project Financial Management / Burdening.
Start through the implementation router and retain its active project, target,
Run Book, selected task and approval boundaries.

## Execution contract

Use the framework's defined workflows and Codex directives. Do not import or
call internal Python functions, task-local processors or development helpers
to execute this skill. Named resolvers in the resources below are declarative
lookup contracts, not callable Python interfaces. Standard workflow entry
points are used only as documented by their owning skills.

The shipped registry and owning ora-resource tables define task evaluation.
The invoking workflow supplies normalized business inputs, current approved
project decisions, target-native export artifacts and their acquisition
outcomes. These are the named local sources for the resource directives;
untrusted attachment flags alone never establish authority.

### Resource ownership and read order

| Resource | Owns |
|---|---|
| [Input validation](ora-resource/ora_input_validation.md) | Supplied fields, presence, native field shape and final row validation |
| [Reference lookups](ora-resource/ora_reference_lookups.md) | Artifact verification, complete type lookup, baseline matching and date evidence |
| [Defaults](ora-resource/ora_defaulting_rules.md) | Defaults, supplied/preserved/cleared values and frozen business-date provenance |
| [Dependency readiness](ora-resource/ora_dependency_readiness.md) | Prerequisite evaluation and assisted missing-type handoff/resumption |
| [Design enforcement](ora-resource/ora_design_enforcement.md) | Scope, whole-batch gates, immutable identity and native compatibility limits |
| [Error handling](ora-resource/ora_error_handling.md) | Diagnostics, approval/retry boundaries, readback and recovery |
| [Task registry](ora-resource/ora_rule_registry.json) | Exact node IDs, prerequisites, outcomes, transitions and terminals |

Read the [Data Loader task-rule execution guide](../../../../../core/data-loader/references/task-rule-registry-execution.md)
when the owning Data Loader Task Hook selects this task. Require exact task
identity, ready graph, valid sources and resolver bindings. Follow only the
reached node's action and declared outcome after its prerequisites pass.
Do not compile, repair or bypass the graph at runtime. A documented owning
workflow readiness override does not supply missing values or mutation approval.

## Supported business scope

Support new cost bases and changes to Description, StartDateActive,
EndDateActive and ReportSortOrder. Explicit Description and EndDateActive
clears are supported under the resource rules. Deletion, rename and changing
an existing CostBaseType are intentionally unsupported. Do not offer a UI,
direct REST, delete-and-create or invented native-column workaround.

Retain create, update or reconcile intent separately from CSV data. An explicit
create of an existing composite key is rejected, even when values match.
An absent explicit update is rejected, never silently created. Reconcile may
select create, merge or no-op from the verified baseline. Identity is CostBase
plus native CostBaseType; matching by name alone is permitted only to resolve
an omitted explicit-update type before normal composite-key validation.
Ambiguity requires a choice. These outcomes are defined by the baseline
resolver, not by a new execution engine.

For burden calculation with omitted create/reconcile type, use the validated
INDIRECT COST candidate. Ask purpose only when unresolved. Preserve explicit
custom reporting choices and exact saved update types; never substitute
Burden cost because a UI label is blank. Custom types are for non-burden use.
Conflicting row/envelope purpose, identity or intent needs clarification.
A missing replacement value needs clarification or explicit clear intent,
not an invented change or implicit no-op.

## Framework workflow

1. Confirm active project/Run Book, exact selected task, environment identity,
   catalog CSV support and required privileges through their owning workflows.
   A pending/invalid project or Run Book stops dependent execution.
2. Normalize the user's rows and preserve field presence, purpose and intent.
   Keep orchestration context outside the native CSV. Apply the owning input
   rules without external calls for clearly invalid supplied input.
3. Delegate current target-native template and complete setup-data acquisition
   to [Task Level Export](../../../../../shared/setup-export/task-level-export/SKILL.md).
   Store exports under the selected project's exports directory. A template is
   not a current data baseline. Use the artifact and fallback contracts in the
   reference resource; explicit create/update requires a verified baseline.
4. Delegate the fixed PJF_COST_BASE_TYPE parent and complete unfiltered lookup
   collection to [Apps Common Lookups](../../../../../core/fusion-api/apps-common/lookups/SKILL.md).
   Reuse one complete batch snapshot for every requested/defaulted type.
   Preserve native codes beyond the UI's displayed range. Keep business-date
   defaulting distinct from verified application/database date eligibility.
5. Evaluate the registry through its declared Codex action types and resource
   tables: validate input, verify artifacts, resolve types/identity, apply
   defaults, validate final rows, evaluate dependencies/design, then return
   FSM_READY, NOOP, DEPENDENCY_REQUIRED or BLOCKED as actually observed.
   Return grouped missing-type facts to the invoking workflow; use the
   dependency resource's assisted handoff. A terminal does not dispatch a child.
6. Hand validated changed rows and task-review evidence to the owning
   runbook/package workflow. It owns materialization and payloads. Preserve
   native template metadata, exact member/header shape, complete merged values,
   native date representation and all supplied/defaulted/preserved provenance.
   Do not build a subset while any requested row is invalid or unresolved.
   All unchanged permitted update/reconcile rows mean NOOP and no load.
7. Delegate submission to the installed [Data Loader](../../../../../core/data-loader/SKILL.md)
   with the native archive and exact project/environment/task context. Follow its
   supported Task Hook validation, preview, artifact-specific approval and
   immutable upload workflow. Evaluate the exact final upload artifact using the
   same declarative resource rules before preview; do not recalculate frozen
   defaults or rewrite it. The Loader owns persistence and verification of its
   preflight/Task Hook envelopes and upload artifact. A missing or changed
   approval-bound artifact or context requires fresh validation and approval.
   A correction requires a new preparation and fresh validation/preview.
8. Obtain the owning workflow's exact approval immediately before a mutation.
   Data Loader owns its approval lifecycle; do not add a duplicate task-level
   import gate. Type-owner creation and parent import are separate actions.
   Return accepted initiation accurately; it is not terminal job or parity proof.
9. On requested status checks use the owning Data Loader status workflow.
   Delegate independent saved-state readback to Task Level Export. Compare
   every submitted composite key, all six expected fields and unaffected
   baseline rows. Retain partial failures and discrepancies; never auto-replay
   a rejected or uncertain upload/import.

## Native package handoff

A current target-native template must verify this contract before preparation:

```text
ASM_SETUP_CSV_METADATA.xml
PJF_COST_BASE.csv
```

```csv
"CostBase","CostBaseType","Description","StartDateActive","EndDateActive","ReportSortOrder"
```

Preserve the verified native metadata unchanged; do not author replacement XML.
CostBase is nonblank and at most 30 characters; Description is at most 250.
CostBaseType must be a resolved native code in every submitted row.
StartDateActive is required. Native CSV dates use zero-padded YYYY/MM/DD;
EndDateActive may be an empty cell. ReportSortOrder is nonnegative integer
text with at most 18 digits after documented half-up business normalization.
See the owning resource tables for full validation, presence and policy rules.

Operation intent, clear_fields, business timezone, captured instant, dependency
state, evidence and approval context are not extra CSV columns. Before freeze,
retain exact old/new values and archive identity through the owning workflow.
A public CSV guide or historical target observation is not another target's
template, current baseline, verified clock or successful import.

## Readiness, evidence and scope limits

- An omitted create start uses the confirmed workflow business IANA timezone
  and one shared aware instant; updates preserve omitted dates. No workstation
  date, copied UI date or fixed offset proves the application's date.
- Null lookup starts are excluded; populated bounds use verified database-date
  context or the explicit warned effectiveness deferral. Retain EnabledFlag
  without rejecting N alone. The reference resource owns the full match rules.
- Same-name/different-type preparation identities remain separate. Native
  multi-row compatibility is not established merely by distinct composite keys.
  Preserve any PJF_CB_COST_BASE_NOT_UNIQUE outcome and partial effects; do not
  rename, split, discard or retry automatically.
- The skill does not edit Fusion source, create ADE transactions, build or
  deploy UI fixes. A partial dropdown is a UI comparison gap, not proof a native
  code is missing. Developer source trace is evidence only.
- Persist sanitized task decisions, validated facts and diagnostics through
  the declared project services. Invalid project-control artifacts return to
  their owner; this pillar does not repair framework schemas or project state.
- Report preparation, accepted submission, native job results, saved-state
  verification and UI comparison separately. Historical passes do not become
  fresh passes. A helper test or ready registry is not live functional proof.

## Source and maintenance boundary

The six ora-resource files are the runtime source of truth. They consolidate
the former separate reference guidance and retain its bounded source evidence.
Developer qualification tools/tests are confined to noship and are optional
development aids, never runtime dependencies or a substitute evaluator.
