---
skill_id: "erp.project-financial-management.project-foundation.manage-revenue-categories"
name: "Manage Revenue Categories Setup Task Guidance"
description: "Create customer revenue categories and explicitly update their non-key fields through native FSM with complete-state reconciliation and governed Data Loader approval."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Foundation"
functional_area_code: "ORA_PJF_PROJECT_FOUNDATION_FA"
task_code: "PJF_MANAGE_REVENUE_CATEGORIES"
task_name: "Manage Revenue Categories"
parent_skill_id: "erp.project-financial-management.project-foundation"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "hybrid"
owner_team: "ERP project financial management pillar team"
version: "0.2.8"
inputs:
  - "project_context"
  - "target_environment"
  - "operation"
  - "records"
  - "approved_spaced_codes_when_user_keeps_exact_codes_with_spaces"
  - "native_schema_source_and_populated_baseline"
  - "complete_business_snapshot"
  - "active_task_context_for_live_import"
outputs:
  - "setup_task_plan"
  - "validation_result"
  - "original_fsm_input_zip"
  - "execution_result"
  - "diagnostics"
  - "task_evaluation_report"
  - "task_hook_caller_input"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.fusion-api.apps-common.lookups"
  - "core.fusion-api.rest-api-client"
  - "core.data-loader"
  - "core.data-loader.task-hook"
uses_core:
  - "core.project-mgmt.artifact-version-manager"
  - "core.project-mgmt.artifact-registry-manager"
  - "core.project-mgmt.project-state-manager"
persists_project_state: true
state_updates:
  - "configuration_blueprints"
  - "validation_results"
  - "token_usage_records"
side_effects:
  - "Prepares a task-specific original native FSM ZIP in the project workspace."
  - "Delegates approved upload/import to the owning Data Loader workflow; creates customer codes or updates explicitly selected non-key fields."
required_privileges:
  - "Authorized standard lookup read access and task-specific maintenance access to PJF_REVENUE_CATEGORY."
  - "Export Import Functional Setups User and the privileges required by the selected export and Data Loader workflows."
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
workspace_outputs:
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/manage-revenue-categories/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/manage-revenue-categories/current/"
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
    - "Target release must be compatible with its selected native schema source and populated baseline; public guidance checked against latest available 26D documentation."
---

# Manage Revenue Categories

For native FSM execution follow this task's [public Core import handoff](references/core-import-handoff.md), including retained preflight, final-archive rule evaluation, preview, approval and archive verification. This handoff uses the current installed public Core contracts; local validation does not authorize submission.

## Purpose and scope

Create one or many customer revenue-category codes, explicitly update customer
rows, validate a proposed batch, or return exact no-ops under the existing
standard lookup PJF_REVENUE_CATEGORY. Identity is LookupType + LookupCode +
ViewApplicationId 0 + SetId 0. There is no business-unit or project scope.
This setup groups sources of revenue; it does not configure accounting maps,
create planning resources or run revenue transactions.

Supported non-key fields are Meaning, Description, EnabledFlag,
StartDateActive, EndDateActive, DisplaySequence and Tag. LookupCode is immutable.
Exclude deletion, recoding, predefined-row changes, lookup-type metadata,
security/module changes, translations, DFF and other extensions.
Reject the whole batch if any operation exceeds this boundary.

## Setup Task Skill Contract

- task_code: PJF_MANAGE_REVENUE_CATEGORIES
- task_name: Manage Revenue Categories
- parent_skill_id: erp.project-financial-management.project-foundation
- offering: Project Financial Management
- functional_area: Project Foundation
- functional_area_code: ORA_PJF_PROJECT_FOUNDATION_FA
- available_flag / export_import_supported_flag / csv_export_import_supported_flag: Y
- dataloader_import_mode: FSM
- businessObject: empty catalog value; FSM business object is Application Standard Lookup (FND_APP_STANDARD_LOOKUP).
- source_catalog: knowledge/setup-task-catalog/effective/setupTasksAll.json

## Execution discipline and read order

Begin actual implementation through router.implementation-router. The parent
functional-area workflow owns cross-task sequencing. This skill owns only this
task's domain rules. Use the framework's defined workflows and Codex directives;
never import or call framework Python functions, private adapters or internal
HTTP helpers. No direct REST mutation or browser fallback is selected.

Read this manifest, then the task registry and every reachable rule source in
ora-resource: ora_input_validation.md, ora_defaulting_rules.md,
ora_reference_lookups.md, ora_dependency_readiness.md,
ora_design_enforcement.md and ora_error_handling.md. Read
[the native contract](references/native-fsm-contract.md) before preparation.
Use the planner's execution guide and source anchors; do not equate a compiled
registry with business or deployment readiness.

The supported native profile permits one create or update operation per batch
for customer codes and the declared non-key fields, including Tag. These
operations require no separate qualification-evidence input,
per-request SME acceptance or qualification-rule waiver. Design enforcement
still requires genuine sources compatible with the verified native contract;
unresolved acquisition evidence or contract drift blocks the affected request.
Apply the async evidence disposition in ora_reference_lookups.md before declaring
a source unresolved; an unknown outer status alone is not an export failure.
UI rendering, downstream consumers and partial-transaction behavior are separate
evidence boundaries, not prerequisites for a supported category save.
Field/scope/provenance checks,
current Loader preview and approval, and independent readback remain mandatory.
User approval to author this skill is not permission for new happy-path testing.
The agent prepares and evaluates internal evidence autonomously. Never ask an
end user to choose how to run checks or approve an evidence script; request
only a business decision, a required owning approval or genuinely missing input.

## Inputs and collection

Collect project and environment identity, operation (create, update or validate),
intended use date, and records with exact LookupCode. For validate also collect
intended_operation (create or update). Each record has explicit field presence:
omitted, supplied value, and requested clear are distinct. Meaning is required
on new rows. Updates require at least one supported non-key field. Accept a
business table, JSON or business CSV, preserving field presence through intake;
reject ambiguous blanks rather than guessing intent. For an explicit update,
translate a customer's deliberate request to remove an optional value into that
record's clear_fields list (Description, Tag, StartDateActive, EndDateActive or
DisplaySequence). Never infer this list from an omitted column, an empty CSV
cell, null, whitespace, or a form's unchecked/unused input. If intent is unclear,
ask which values should be removed. A listed field must be omitted or null in
the record; supplying a replacement value at the same time is a conflict.
Meaning, EnabledFlag, keys and protected fields cannot be cleared. No clear
request is accepted on create. Show each intended removal in the normal change
preview; ordinary Data Loader approval still applies. Native CSV is the output
channel, not permission to reinterpret missing business fields as clears.

Follow ora_design_enforcement.md for the spaced-code decision and supplied
negative DisplaySequence policy. For a code containing spaces, strongly recommend
an underscore-separated replacement and ask the user to confirm the revised
code; do not offer keeping spaces in the initial nudge. Explain possible API
access/update problems, without testing or environment details. If the user
explicitly insists on retaining the exact spaced code, record that decision in
project evidence and include that exact code in approved_spaced_codes. This is
an input decision, not approval to load. Never silently normalize or rename an
existing code; an update must keep its existing identity.

For supplied negative or fractional DisplaySequence, ask for a positive whole
number such as 10 or 20 and wait before preview. Never round, take an absolute
value or invent a replacement. Match Source Applications' actual integer envelope:
zero remains accepted, through 999999999999999999. This is the skill's input
policy, not an Oracle-wide prohibition on negative integers. An omitted existing
sequence, including a negative saved value, remains unchanged.

Return machine-readable validation_result aligned with schemas/validation-result.schema.json and
a skill run aligned with schemas/skill-run.schema.json. The execution_result
is a task summary referenced by that run, not a separate repository schema. Include task identity, status, node/outcomes, per-code proposed
changes, disclosed defaults, omissions/no-ops, blockers, evidence references,
verified side effects and one safe resume action. Keep runtime identities and
links in memory where required by the owning clients; store only policy-allowed
sanitized evidence. Never persist credentials, tokens or full raw responses.
Retain only owner-required immutable artifacts and protected transient preflight,
preview and approval envelopes; do not copy their internal contents into business
reports. Persist redacted project results under the owning evidence contracts.

## Workflow

1. Confirm active project, selected target/profile, catalog flags, exact task and
   selected operation. Load the task graph; stop on incomplete readiness. For
   validate, evaluate intent without generating a submission ZIP or importing.
2. Select core.fusion-api.apps-common.lookups, Standard lookup read guidance,
   with core.fusion-api.rest-api-client; run only the read-only resolvers in
   ora_reference_lookups.md when the active workflow reaches that step. Resolve
   the existing parent and every page of current codes. Never infer absence
   from a failed read or an export omission. Require authorized identity and
   privileges; retain a complete protected business baseline.
3. Apply task validation, defaults, dependency and design gates to the whole
   batch. Explicit create is never implicit upsert. An exact existing match is
   a no-op; conflicting create holds. Update requires exactly one existing
   customer row with confirmed creator and updater provenance. Preserve every
   omitted field, including an omitted Tag, from the exact native baseline. All-no-op
   returns ALREADY_CONFIGURED with no ZIP, upload or import.
4. If changes remain, select the native schema source explicitly before
   acquisition. Normal preparation uses a fresh successful exact-task populated
   export as both schema and baseline; no separate template is required. Inspect
   existing async downloads in the active project first and reuse an eligible
   source under ora_reference_lookups.md; do not create another export merely
   because its outer status is unknown. A bound terminal-success process log may
   establish task-level acquisition success while retaining the raw outer status. An
   explicitly selected header-only template requires its own successful acquisition
   plus a successful populated baseline. Acquire required sources through
   shared.setup-export.task-level-export using its documented CLI and output/status
   contract and the same selected profile. Apply the schema-source acquisition
   table in ora_reference_lookups.md. Store originals under the active project's
   exports directory. Require compatible task, scope, release and target; never
   manufacture parent data. Source changes require a new proposal and validation;
   do not silently switch after failure. A comparison-only UI export cannot be
   used as transformation input.
5. Follow [task-local preparation, evaluation and readback](references/task-hook-evaluation.md).
   Run scripts/evaluate_revenue_categories.py prepare to validate actual evidence
   and derive the original ZIP from the business request and genuine sources.
   Do not substitute an ad hoc mapper or write passing rule results by hand. This step has no
   authentication, network, import or approval authority. Delegate generic
   file/CSV/ZIP handling to the supported owning workflow; do not create another
   loader. Use shared.validation.setup-data-validator only for its shared
   metadata and ZIP/artifact checks, and
   shared.validation.reference-data-validator only for its declared cross-pillar
   reference-data guidance. Neither shared validator loads or executes this
   task's Ora Resource rules; core.data-loader.task-hook owns that validation
   dispatch in step 6. The task-local evaluator executes the business checks;
   the Hook does not evaluate business predicates automatically. Preserve input hashes, output
   hash and business mapping in
   sanitized project evidence.
6. With active routed task context and Run Book sequence, follow core.data-loader
   and core.data-loader.task-hook through the public CLIs below. First complete
   normal Loader source/schema validation and obtain its persisted preflight
   for the final immutable native ZIP, with no upload approval flag. The initial
   CLI may stop at its approval-required boundary; that exit alone is not proof
   of valid preflight. Require the owning preflight to exist, taskRouted true,
   mappingComplete true and an archive SHA-256 matching the exact retained ZIP.
   Missing or failed preflight blocks Task Hook; never construct one yourself.
   Then invoke Task Hook data-load for the selected task. Handle its returned
   status under its owning contract; ready means evaluate the returned guide,
   graph and source rules, not automatic approval. Evaluate the retained final
   ZIP and immutable original-source mapping, including all declared read-only
   checks, before preview. Run the task-local evaluator evaluate command on
   actual captured evidence, the owner-verified preflight and public Hook plan.
   It records each executed node and derives ordered ruleResults from checks,
   rather than accepting caller-authored passing flags. A ready plan
   or valid ZIP is not evidence that those checks passed. The caller forwards
   the evaluator-generated input as the public assisted protocol requires; only the
   Hook generates preview, approval and verified envelopes.
7. Build the preview through Task Hook build-data-load-preview with its required
   taskContextPath, taskName, sequence, finalData.archiveSha256 and ordered
   ruleResults. Keep the owner-generated preview private. Show the Loader's
   complete approval-required Markdown verbatim only after all applicable checks
   pass or have an explicit, scoped user waiver under the owning workflow.
   Preserve each waived finding and evidence; no implicit waiver or broad pass.
   Obtain contextual approval for that exact target, immutable artifact and
   preview under the owning approval policy; do not request approval twice.
   Only then use approve-data-load-preview and verify-approved-data-load-archive.
   Write the returned taskValidationEnvelope unchanged and submit once through
   the retained preflight with --confirm-upload; do not supply the original
   source or repeat source/mapping/routing arguments on this submission.
   After approval, verify artifact integrity, processing limits, selected
   environment and Run Book binding through the owner. Do not reacquire sources,
   refresh business lookups, rebuild the ZIP or rerun rules. Any changed artifact,
   context or invalid envelope requires fresh validation and approval; never
   reconstruct an envelope or replay an uncertain submission. Artifact
   preparation itself grants no import approval.
8. Return accepted-initiation Markdown verbatim and stop; acceptance is not
   completion. On a subsequent requested status/verification check, use the
   owner's bounded status workflow. Once terminal completion is established,
   independently read back the parent and full code collection, checking every
   requested/defaulted value and preservation of omitted fields, unrelated rows
   and parent controls. Run the task-local verify command against the retained
   approved evaluation snapshot; it does not reopen preparation sources or rerun
   approval-time rules. Separate accepted, saved, verified and available states.
   No automatic replay, cleanup or rollback after uncertainty.

### Public Loader and Task Hook commands

Run these commands from the core.data-loader skill directory, at the workflow
stages above. Placeholders denote selected project/profile paths and artifacts,
not literal input values. They do not authorize execution. Only the owning CLIs
produce the preflight, preview, approval and verified envelope; supply the
protocol JSON on stdin as their documentation requires.

Prepare the immutable source and persisted preflight before Task Hook:

```sh
python3 scripts/upload_and_initiate.py <original-zip> \
  --properties <selected-properties> --project-root <active-project> \
  --task-routed --preflight-envelope-output <private-preflight-json>
```

Resolve the task and evaluate its returned rules, then build its preview:

```sh
python3 task-hook/scripts/task_hook.py data-load \
  --task-context <task-context-json> --task-name "Manage Revenue Categories" \
  --sequence <positive-sequence>
python3 task-hook/scripts/task_hook.py build-data-load-preview --input-stdin
```

After the owning approval gate, pass the returned preview to approval and the
returned preview/approval object to archive verification:

```sh
python3 task-hook/scripts/task_hook.py approve-data-load-preview --input-stdin
python3 task-hook/scripts/task_hook.py verify-approved-data-load-archive \
  --input-stdin --archive <final-immutable-zip>
```

Persist only the returned taskValidationEnvelope object unchanged at the private
envelope path, then submit the retained preflight exactly once:

```sh
python3 scripts/upload_and_initiate.py \
  --properties <selected-properties> --approved-preflight-envelope <private-preflight-json> \
  --task-validation-envelope <verified-task-envelope-json> --confirm-upload
```

## Persistence, errors and approvals

Use project/{project_id}/artifacts/pillars/erp/project-financial-management/
project-foundation/manage-revenue-categories/current/ for sanitized plans,
validation and diagnostics, baselines/ for approved protected-state evidence,
exports/ for original native artifacts, and state/runs/ for durable run records.
Use the manifest's versioning and token usage policy. Reject unsafe paths,
symlinks, overwrite conflicts and project/_template as an output workspace.
Customer values remain untracked in the active project, never in this package.
Follow the Loader's project evidence handoff for every outcome: redacted results
under artifacts/core/data-loader/runs/{run_id}/, artifact registration, run record
and token usage. For Task Hook, persist only the successful archive-verification
output at artifacts/core/data-loader/task-hook/runs/{run_id}/validation-result.json
and record one lifecycle run/token entry, or a failed run on error. Keep its
transient preview and approval material protected and out of business reports;
retain required final evidence before owner-managed envelope cleanup.

Preflight exact task/catalog, inputs, environment/profile/identity, privileges,
read completeness, source compatibility, path containment, payload shape,
native-contract compatibility and current approval before effects. Use only bounded core-client
requests (default 60 seconds); no task-owned transport or polling loop. The
owning authentication service may perform its documented single cached-token
recovery; never retry a mutation automatically. Retrieve owning process logs
when available after a failure. Classify failures and preserve partial results
with an errors array and failed/nonzero status. On timeout record environment,
task, known request/process ID, last status, elapsed wait and the supported next
check. See ora_error_handling.md for the complete taxonomy and stop conditions.

Human reviewers: Project Financial Management pillar lead/SME, A-Team/core
integration reviewer and QA owner for release qualification. Testing, publication,
Git push and SharePoint writes require the user's separate explicit approval.

## Redaction and credential ownership

Redact credentials, tokens, private keys, authorization headers, opaque links,
base64 payloads and sensitive values from diagnostics. Never print or persist
secrets. This task owns no token cache: use only the authentication service's
approved private external cache, validated for selected environment, issuer,
identity/client profile and expiry. Do not override its permissions, atomic
write or symlink safeguards; never read cache contents for diagnostics.

The Apps Common standard-lookup branch owns the declared read-only discovery.
The selected write channel is genuine task-native FSM, not an ApplCore endpoint
or a generic lookup Data Loader object; no APPLCORE business-object handoff or
REST write is selected. Native-contract compatibility remains mandatory;
qualification evidence and SME review are not additional runtime prerequisites
for the supported create/update profile.
