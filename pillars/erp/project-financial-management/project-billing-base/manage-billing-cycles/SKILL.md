---
skill_id: "erp.project-financial-management.project-billing-base.manage-billing-cycles"
name: "Manage Billing Cycles Setup Task Guidance"
description: "Provides English-only create and non-seeded update task-specific setup guidance for Manage Billing Cycles under the Project Billing Base functional area."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Billing Base"
functional_area_code: "ORA_PJB_PROJ_BILLING_BASE_FA"
task_code: "PJB_MANAGE_BILLING_CYCLES"
task_name: "Manage Billing Cycles"
parent_skill_id: "erp.project-financial-management.project-billing-base"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP project financial management pillar team"
version: "0.4.10"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "billing_cycle_preparation_result"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
  - "core.fusion-api.apps-common.lookups"
  - "core.fusion-api.rest-api-client"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-billing-base/manage-billing-cycles/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-billing-base/manage-billing-cycles/current/"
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
  - "Writes selected-project preparation, validation, diagnostic and token-usage artifacts."
  - "Delegates declared reads/exports and separately approved native imports to their owning workflows."
required_privileges:
  - "Access to read applicable billing-cycle lookup definitions and the selected task's approved export scope."
  - "Task/import privileges verified by the owning core workflow before any approved execution."
---

# Manage Billing Cycles Setup Task Guidance

For native FSM execution follow this task's [public Core import handoff](references/core-import-handoff.md), including retained preflight, final-archive rule evaluation, preview, approval and archive verification. This handoff uses the current installed public Core contracts; local validation does not authorize submission.

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Billing Cycles` under `Project Billing Base`.

## Setup Task Skill Contract

- task_code: `PJB_MANAGE_BILLING_CYCLES`
- task_name: `Manage Billing Cycles`
- parent_skill_id: `erp.project-financial-management.project-billing-base`
- pillar: `ERP`
- offering: `Project Financial Management`
- functional_area: `Project Billing Base`
- functional_area_code: `ORA_PJB_PROJ_BILLING_BASE_FA`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Billing Cycles` under `Project Billing Base`.

## Setup Task Metadata

- Task name: `Manage Billing Cycles`
- Task code: `PJB_MANAGE_BILLING_CYCLES`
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

- Offering: `Project Financial Management`
- Functional area / Setup Object: `Project Billing Base`
- Setup task name: `Manage Billing Cycles`
- Setup task code: `PJB_MANAGE_BILLING_CYCLES`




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

Use the parent functional-area skill `erp.project-financial-management.project-billing-base` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Scope and Qualification

Supported mutations are English (US) creation and explicit updates to existing
non-seeded cycles under the maintained seed-name policy below. Updates may
change Description, Type, applicable BillingValue1–5 and nonblank From/To dates.
Description and To Date clearing require explicit user intent under the input
contract; omission preserves the existing text or date. Name remains the unchanged natural identity.
Rename, deletion, From Date clearing, extra-attribute writes and independent
translation maintenance remain unsupported. A create collision must never be
silently converted to an update. Mixed-operation requests need explicit per-row
intent, complete validation and separate create/update artifacts and previews.

Collect Name (at most 30 characters), explicit current Type, optional From Date,
Description and To Date, and applicable type-specific slots for creates. An
omitted create From Date defaults through the documented system-date snapshot;
an explicit blank/null remains invalid. USER_DEFINED accepts its five documented
slots without inventing an invoice-scheduling extension. The task configures
billing cycles only; it does not implement or qualify downstream custom billing
eligibility logic.
For an update resolve the exact exported Name and compare only requested fields
against its full baseline. Resolve changed Type, interval and weekday choices
from the current target; never hardcode their availability. Confirm selected
choices through the declared server-filtered enabled-lookup resolver, which
uses Fusion's own current-date default. No separate application-date reader
or client-date substitution is required for that check. Keep the native
translation member header-only. A Type transition must include a reviewed final
five-slot state, including explicit obsolete-slot clears; omission preserves a
field and is not a clear request. Use the independent Description and To Date
intent and native-column partition rules in ora_input_validation.md for update
batches; a shared CSV header must never turn another row's omitted Description
or To Date into a clear. Keep captured business intent through Task Hook review
and verify requested changes and preserved fields after import. Blank input without explicit clearing intent needs clarification.

## Seed Protection and Collision Policy

Use the eight-name Oracle seed catalogue and a fresh unfiltered same-task FSM
data export together, as selected by the user. The canonical matching and
coverage contracts are read_billing_cycle_seed_catalog,
read_billing_cycle_collision_inventory and read_billing_cycle_baseline in
[reference lookups](ora-resource/ora_reference_lookups.md). The maintained
catalogue covers the reviewed English names in BillingCycleSD.xml; it is a
source-backed name policy, not a live database seeded-status flag.

For create, apply the resolver's separate seed and custom-name comparison
policies to the catalogue, exported parents/translations and proposed batch.
Custom names differing only by letter case are distinct; exact or case-preserving
normalized duplicates still block. Seed protection remains case-insensitive.
For update, reject seed-name matches even if exported, require exactly one exact
case-sensitive exported parent and prevent alternate-name or near-match
substitution. A case-only variant on another custom parent does not block an
otherwise unambiguous exact update. Known renamed
seeded records or other evidence of seeded origin also block updates; never
ignore contrary evidence merely because a name is absent from the catalogue.
A target missing from the export is not eligible for update and must not become
a create automatically. No FSCR creation receipt is required for eligible
non-seeded updates.

The accepted policy combines the reviewed seed snapshot with complete exported
scope. Absence is qualified under that policy, not an independent guarantee of
all releases, translations or renamed seeds. The maintained English seed list
has an established minimum validity baseline of Oracle Fusion 26D
(11.13.26.10.0). Apply the seed catalogue's forward-compatibility policy to
26D and later releases: a newer release or a different environment alone does
not invalidate the list, require end-user source verification or create a
seed-release blocker. Concrete evidence of changed/additional seeds, a corrupt
catalogue, incomplete export coverage or uncertain identity still requires
source/baseline review; do not invent an endpoint or browser fallback. This
seed-list policy does not waive actual lookup, schema or native-route checks.
Check freshness before the final immutable-artifact Task Hook and approval;
stop on known competing changes. Approved-artifact submission follows the
owner's local integrity/context checks without repeating business lookups.
FSM has no verified atomic create-only/compare-and-create guarantee.

Supported updates must satisfy the applicable field, transition, omission and
affected-language contracts. Unsupported transitions or language effects require
qualification through the owning workflow before handoff. Seeded-cycle mutation
and deletion remain prohibited regardless of what Fusion permits.

## Read Order

1. The core [task-rule execution contract](../../../../../core/data-loader/references/task-rule-registry-execution.md).
2. [Input validation](ora-resource/ora_input_validation.md).
3. [Reference lookups](ora-resource/ora_reference_lookups.md).
4. [Dependencies](ora-resource/ora_dependency_readiness.md).
5. [Defaults and preservation](ora-resource/ora_defaulting_rules.md).
6. [Design gates](ora-resource/ora_design_enforcement.md).
7. [Errors and handoff](ora-resource/ora_error_handling.md).
8. The compiled [task registry](ora-resource/ora_rule_registry.json) and its current readiness result.

## Governed Workflow

1. Resolve the selected project, exact task/environment and explicit English
   (US) scope and explicit create/update intent for every row. Reject seeded
   updates, rename, deletion and unsupported field/clear requests before handoff.
   Use the parent for cross-task sequencing.
2. For every create/update execution run, the outer workflow must acquire a
   new unfiltered populated FSM export through
   `shared.setup-export.task-level-export` after binding the target and proposed
   operation, and before collision checks, update eligibility and preview.
   The request to execute the task includes the required baseline read scope.
   A saved/cached export from a previous run is not acceptable, even if recent.
   One new export may serve all rows in the same unchanged batch; reacquire on
   resumed preparation, a newly prepared execution run, target change or
   intervening/uncertain writes. Continuing submission of an intact approved
   artifact is not a new preparation run and must not repeat these checks;
   known competing writes invalidate the reviewed proposal and require fresh
   preparation and approval, rather than a silent submission-time lookup.
   Store exports under the selected project's `exports/` directory. Template
   exports are for schema review only and cannot establish current state.
3. Resolve current choices through core.fusion-api.apps-common.lookups and the
   current returned task baseline through the declared export/result workflow.
   Verify each selected choice through verify_billing_cycle_active_choice using
   core.fusion-api.rest-api-client and its BOSS GET workflow on the same target.
   Do not supply activeDate or currentValue: Fusion must apply its own current
   date and must not force an otherwise inactive current value into the result.
   Missing BOSS scope/access, endpoint support or a unique matching returned
   choice blocks the proposal; no standard-client, clock or browser fallback.
   Apply the seed catalogue plus unfiltered export collision resolver to each
   create; for each update reject seeds and require one exact exported baseline.
   The combined source policy is mandatory; export absence alone is insufficient.
   No invented CRUD reader, browser fallback or guessed classification is permitted.
4. Run the task graph. It validates and returns findings/handoff facts; it
   performs no Fusion mutations and evaluates only pre-import obligations. A
   structurally ready graph is not a passed current-target qualification gate.
   Apply the Evidence Stage Contract below; return blocked findings honestly.
5. For a supplied native artifact, preserve its task metadata and captured
   intent. For new preparation retain the original native metadata, exact
   parent/translation links, applicable fields and target-qualified dates. The
   native translation member must be header-only; reject supplied translation
   data rows instead of silently dropping or rewriting them.
   Never retain an existing baseline row in a create package or copy IDs
   from another environment. Update packages retain the exact Name and only
   reviewed changed fields, explicitly requested Description or To Date clears and
   necessary explicit slot clears under the input contract. The parent member is
   `PJF_PROJECT_BILLING_CYCLE.csv`; its translation member is
   `PJF_PROJECT_BILLING_CYCLE_TRANSLATION.csv`.
6. Only after the applicable design gate is satisfied, delegate the native load
   to `core.data-loader` in FSM mode through its current public workflow. Let
   that owner complete source review, normal validation and preparation of the
   final immutable upload artifact and retained preflight envelope. Then invoke
   its Task Hook data-load route for that exact artifact before any approval
   feedback or upload. Keep the selected task, environment and project Run Book
   context bound to the artifact. Use documented workflows, Codex directives
   and public CLIs only; no internal Python calls, copied approval logic or
   task-local importer.
7. Evaluate the Task Hook's returned rule plan against the final immutable
   artifact and retained task facts. Return ordered ruleResults through the
   owning Task Hook workflow and build its data-load preview only after all
   applicable pre-import rules pass with evidence references. A passed resource
   result records only those checks; future import/readback outcomes remain
   not_executed in the separate verification record. Never supply an unsupported
   passed result merely to obtain a preview. Do not change the artifact, recursively launch a loader
   or invoke Task Validator directly. Let core.data-loader retain its preflight
   envelope and Task Hook preview, obtain its required approval, then approve
   and verify that preview through Task Hook. Pass the verified Task Hook
   envelope unchanged to the owner's submission workflow; never construct or
   edit approval envelopes. Its public CLI contract uses
   --preflight-envelope-output for retained validation, then
   --approved-preflight-envelope and --task-validation-envelope for submission,
   with the owner's --confirm-upload or approved same-request execution mode.
   At submission, the owner checks current local processing limits, artifact
   integrity, target and Run Book context and the approved Task Hook envelope.
   Do not reopen original sources, rebuild the artifact, refresh live metadata,
   repeat collision/reference checks or rerun Task Hook rules. Original source
   edits do not alter an intact approved artifact; a changed/missing artifact
   or mismatched context/envelope requires fresh validation and approval.
   Follow the owner's current user-facing reports verbatim; no second task
   approval protocol or persistent-process requirement is added.
8. The owning workflow retains submission identity and handles its requested
   later status/log check. Do not automatically poll or replay an uncertain
   submission. Independent before/after reads must verify exact identity,
   fields, hidden slots, all affected languages and preserved state. A terminal
   job alone is insufficient. Readback requires a separate new unfiltered
   populated FSM export acquired after terminal completion; never reuse the
   pre-import ZIP. A correction needs reconciled state and the owning workflow's
   fresh approval.

FSM and CSV are the selected package/format pair. REST transports the declared
FSM/reference reads; no direct billing-cycle business CRUD route is selected.
ESS may support the FSM process but is not a separate invoice/setup execution
route. No task-specific FBDI or HDL route is established. Missing contracts must
remain blocked rather than being replaced with another integration.

## Evidence Stage Contract

The task-rule graph and Data Loader Task Hook run before import. They validate
preconditions and a verification plan; they cannot establish saved state.
The owning workflow performs post-import verification separately, after a
terminal import result. Do not run post-import checks as pre-import blockers
or mark them passed in anticipation of later success.

| Stage | Required evidence | Allowed conclusion | Pending work |
|---|---|---|---|
| Before import | Current task/target binding, seed and collision checks, live active-choice evidence, actual inspected immutable ZIP, input/default checks, applicable update/language baseline, and a verification plan | prepared or blocked; passed Task Hook results mean applicable pre-import checks only | Import result, saved-state readback and post-import preservation are not_executed |
| Accepted submission | Actual owner-returned submission identifiers bound to the approved artifact | accepted; no saved-state claim | Terminal processing and independent readback remain not_executed |
| After terminal import | Actual terminal status, row diagnostics and a separate new post-terminal export through the declared owner | verified only after exact requested values, all affected language rows and preserved pre-existing state agree; otherwise failed, partial or blocked | Any unavailable comparison remains explicitly incomplete |

Before a preview, retain per-check evidence references, observed values and the
actual check outcome. A plan or expected result is not observed evidence.
Keep the original scope and every required safeguard. Missing pre-import
checks block; do not replace them with a future plan. Conversely, lack of the
current request's post-import export is expected before its first submission
and does not itself block an otherwise eligible controlled test.

The verification plan must identify the exact target and proposed identities,
requested fields and defaults, immutable artifact binding, baseline/hash,
expected US/US parent text and all affected-language comparisons, omitted-field
and unrelated-record preservation, terminal status/log retrieval, and the
separate fresh post-terminal export workflow. It contains expected comparisons,
not claims that they passed. Required prior operation-specific qualification
remains separate from results of this run; where it is missing, only the
existing explicitly approved controlled-test route may establish it. Do not
claim prior qualification was established by a plan.

Initialize post_import_verification.status to not_executed and retain it until
actual post-import evidence is available. Keep this separate from the core
Task Hook ruleResults statuses; do not invent a new core status or mark an
entire resource not_applicable to avoid a required pre-import rule. After an
accepted import, verification remains mandatory before reporting verified.
If automatic review rejects a result assertion, retain the reason, perform
missing supported checks or correct unsupported claims, and report an unresolved
blocker honestly; do not manufacture evidence, override a guard or replay an
uncertain submission.

## Result and Persistence Contract

Return a JSON preparation result alongside a concise explanation. Include
`task_code`, `task_name`, selected environment/project, `operation`, `status`,
`current_rule`, `completed_path`, supported/held/blocked per-record outcomes,
validated facts, requested delta, preserved fields, default provenance (including
system-clock capture instant, IANA timezone, batch date and whether each create
From Date was explicit or omitted), qualification checks,
artifact references/hash if present, `errors`, `verified_side_effects`, and one
`next_action`, per-check evidence references, `verification_plan` and
`post_import_verification` with its stage and actual evidence references. Use distinct `prepared`, `blocked`, `unsupported`, `no_change`,
`accepted`, `failed`, `partial` and `verified` statuses. Preparation must never
return verified saved state. Store durable results under this skill's declared
project artifact location and runs under `state/runs`; register artifacts and
append the prescribed token-usage estimate. Never persist credentials or private
source-research material with reusable skill content.

## Input and Artifact Safety

Before any delegated call, bind the explicit selected environment/profile and
canonical project root. Resolve every input/output path and reject traversal,
symlinks escaping approved roots, overwrite conflicts and untrusted helper paths.
Inspect archive member names and types without executing embedded content; reject
absolute/traversing/link members and unexpected executable or macro content.
Use only the owning workflow's trusted public entry points. Keep auth caches in
the authentication service's private external storage and never inspect or copy
cache contents into evidence. Each paged request must preserve the selected
origin/profile through the owning client; do not follow an unvalidated link.
These are preflight duties of the assisted workflow, not a claim that a generic
client enforces every project-path restriction automatically. Missing provider
controls or incomplete safety evidence blocks the affected handoff.

## Verification and Evidence

Keep qualification records, test inputs, run history, observed outcomes and
review decisions in the selected project workspace, outside this reusable
skill. Bind applicable operation-specific evidence to the selected environment,
native format and requested fields; do not treat a template, preparation pass
or terminal job status as verified saved state.

After an explicit To Date clear, verify a blank EndDateActive in the fresh
post-terminal export and preserve From Date, omitted fields and every unaffected
language row. Combined Description/To Date clears also require the existing
Description source-language checks and requested-text verification. A clear
against an already blank To Date is no_change only after normal eligibility and
validation, provided no other requested field changes.

After execution, compare the exact requested fields, hidden value slots,
omitted-field preservation and every affected Language/SourceLang row through
the declared independent readback workflow. Confirm the parent agrees with its
US/US text. Do not assume universal installed-language defaults or propagation;
independent translation maintenance remains unsupported. Empty exported cells
do not independently establish database NULLs. Unexpected persistence or
language effects require reconciliation without automatic replay.

## Controlled Testing

Testing requires approval bound to the target, fixtures, operations or immutable
artifacts, expected readback and retention boundary. Reuse an applicable approved
suite or blanket testing authorization without a duplicate task approval, while
preserving the core workflow's own approval and Run Book requirements. Authoring
alone authorizes no configuration test or cleanup. Apply normal seed, collision
and exact-identity checks; update tests target only records created by the testing
workflow. Do not create bill plans or execute invoices to demonstrate setup
creation. Deletion remains unsupported.

## Merge Review Responsibilities

The responsible Project Billing SME or pillar lead, FSCR A-Team/core reviewer
and applicable QA reviewer assess the contribution under repository governance.
These are merge-review responsibilities, not additional per-execution approvals
or a statement that an SME question is pending. Keep actual reviewer decisions
and current audit results outside the reusable skill. Technical readiness and
human merge authorization are separate; neither authorizes Git push or
publication. Runtime execution follows the governed workflow above.

Public functional context: [Oracle 26D Billing Cycles](https://docs.oracle.com/en/cloud/saas/project-management/26d/oapjb/billing-cycles.html).
It explains bill-plan eligibility: single-contract invoice runs skip the cycle
eligibility check; range runs compare the calculated next billing date with the
bill-through date. This skill does not submit the invoice process.
