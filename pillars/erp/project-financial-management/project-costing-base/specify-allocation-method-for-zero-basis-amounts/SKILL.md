---
skill_id: "erp.project-financial-management.project-costing-base.specify-allocation-method-for-zero-basis-amounts"
name: "Specify Allocation Method for Zero-Basis Amounts Setup Task Guidance"
description: "Views, validates, previews, creates a missing Site value, updates or explicitly blanks the Site allocation method for zero-basis amounts from Codex through Apps Common."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Costing Base"
functional_area_code: "ORA_PJC_PROJ_COSTING_BASE_FA"
task_code: "PJC_PROJECT_ALLOCATION_METHOD_BASIS_AMOUNT_ZERO_PROFILE_OPT"
task_name: "Specify Allocation Method for Zero-Basis Amounts"
parent_skill_id: "erp.project-financial-management.project-costing-base"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "orchestration"
execution_mode: "hybrid"
owner_team: "ERP project financial management pillar team"
version: "0.3.0"
inputs:
  - "approved_request_binding"
  - "fusion_environment_context"
  - "operation"
  - "desired_allocation_method"
  - "project_context"
  - "execution_options"
outputs:
  - "approved_request_attempt"
  - "profile_option_result"
  - "execution_result"
  - "diagnostics"
  - "audit_summary"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "core.auth.fusion-oauth-authentication"
  - "core.fusion-api.apps-common.profile-options"
  - "core.fusion-api.rest-api-client"
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
uses_core:
  - "core.auth.fusion-oauth-authentication"
  - "core.fusion-api.apps-common.profile-options"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-costing-base/specify-allocation-method-for-zero-basis-amounts/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-costing-base/specify-allocation-method-for-zero-basis-amounts/current/"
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
  - "Reserves a durable task-bound attempt in selected project artifacts and records acceptance; raw body, response and diagnostics remain private outside the repository."
  - "Reads the fixed profile definition, enabled levels, active lookup codes, service metadata, and configured Site value."
  - "After exact approval, creates a missing Site value, updates its method, or explicitly stores a blank value through Apps Common; never removes a row."
  - "May export the exact setup task when explicitly requested; does not submit imports."
required_privileges:
  - "FND_APP_MANAGE_ALL_PROFILE_VALUES_PRIV for Site value creation or update"
---

# Specify Allocation Method for Zero-Basis Amounts Setup Task Guidance

## Purpose

Configure how project allocations handle a zero total basis amount. The fixed
profile is `PJC_ALLOC_METH_BASIS_ZERO` in application `10036` (Project Costing).
`ERROR` means **Report as exception**; `SPREAD_EVENLY` means **Spread evenly**.
Only this fixed profile's Site value is in scope. This skill is executed by Codex using
FSCR core services; consultants do not need to open the Fusion UI.

## Setup Task Skill Contract

- task_code: `PJC_PROJECT_ALLOCATION_METHOD_BASIS_AMOUNT_ZERO_PROFILE_OPT`
- task_name: `Specify Allocation Method for Zero-Basis Amounts`
- parent_skill_id: `erp.project-financial-management.project-costing-base`
- pillar: `ERP`
- offering: `Project Financial Management`
- functional_area: `Project Costing Base`
- functional_area_code: `ORA_PJC_PROJ_COSTING_BASE_FA`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Supported operations are `view`, `validate`, `preview`, `set`, `create`,
`update`, `clear`, and explicitly requested `export`. A normal request to set
the method maps to `set`: preview an update when the Site row exists, or a
create when absence is independently confirmed. `create` never overwrites an
existing row; `update` never creates one. `clear` explicitly blanks the value
on an existing row while preserving that row. `preview` can preview any of
these supported effects and always stops without writing.

If no change intent is expressed, an omitted desired method means assessment.
An explicit set/update request without a choice is incomplete and must ask for
the choice. Do not silently downgrade it to view. An explicit create with an
omitted choice previews a blank value, matching the nullable UI field; show
its ERROR runtime fallback. Blank strings and bare nulls on set/update do not
imply clear. Require explicit blank/clear intent and preview its null body.

Read Runtime Rule Execution below, then these task-local resources:

1. `ora-resource/ora_input_validation.md`
2. `ora-resource/ora_defaulting_rules.md`
3. `ora-resource/ora_reference_lookups.md`
4. `ora-resource/ora_dependency_readiness.md`
5. `ora-resource/ora_design_enforcement.md`
6. `ora-resource/ora_error_handling.md`
7. `ora-resource/ora_rule_registry.json`

Apply the exact-task registry preflight below before evaluating the rules.
Follow its task-local graph and source anchors. Its validation terminal
establishes preflight readiness only; it does not submit a change or prove a
successful update.

## Runtime Rule Execution

Use the shipped `ora-resource/ora_rule_registry.json` and its owning Markdown
sources for assisted execution. Compilation and generated-plan checks belong to
development validation; runtime does not invoke development tools or repair
resources. This preflight is not a claim that a compiler or planner was run.

1. Select exactly one schema-version 3.0 registry task matching this manifest's
   task code and name. Require task and node readiness `ready` with no blocking
   reasons. Missing, ambiguous or incomplete guidance stops execution; do not
   use a readiness override.
2. Before external calls, check unique node IDs, a valid `start_node`, supported
   action types (validate_input, resolve_dependency, reference_lookup,
   apply_default, design_enforcement, evaluate_result, execution_gate,
   error_handler and terminal), existing prerequisite/transition targets and terminal nodes
   with no outgoing transitions. Reject cycles, unreachable rules and paths
   whose prerequisites cannot be satisfied.
3. Read every reachable node's source file and heading under this task's
   `ora-resource/`. Compare its Rule ID, sequence, action type, execution route,
   applicability, prerequisites, failure policy and outcomes with the owning
   Task Nodes row. Read every named resolver's unique definition in
   `ora_reference_lookups.md`. A missing source, stale anchor, mismatch,
   unresolved TBD or undefined resolver blocks execution and requires a
   maintained, verified package; never infer or silently repair a contract.
4. Begin at `start_node`. Before each node, require all prerequisites to have
   succeeded in this run and evaluate its applicability. Apply only the
   source-defined validation, dependency, default, design or gate rule.
   A `reference_lookup` performs only its declared read through the owning
   Core capability/client, with the documented request, pagination, match rule
   and output mapping. Apply defaults only under their stated conditions and
   override policy. An error handler classifies the failure and safe next action.
5. Record the observed declared outcome and follow exactly
   `transitions[outcome]`; unknown outcomes stop. End at the selected terminal.
   Readiness, an execution gate or a terminal never grants mutation approval,
   submits a request or proves target persistence. Only this skill's execution
   contract and approved-request handoff can perform its permitted writes.
6. Keep a sanitized task-local run record containing task identity, request
   fingerprint, status, current/terminal node and action type, completed path and outcomes, resolver
   evidence references, missing facts, preview/approval fingerprints, verified
   effects and one safe next action. Exclude tokens, raw payloads, protected
   responses, opaque links and ETags from durable records. On resume, refresh
   time-sensitive facts and compare request/target/baseline bindings; reconcile
   uncertain writes using reads before considering another approved mutation.

Preserve the task-specific preview, exact approval, once-only dispatch and
independent verification requirements below. No graph or source check selects
a different execution route or authorizes a fallback.

Return the exact task code and name, task-specific status, current/terminal
Rule ID and action type, completed path and outcomes, sanitized validated facts,
missing/blocking items, verified effects, one safe next action and resume context.

## Codex Execution Contract

Review ownership: ERP PPM Pillar Lead/SME, FSCR core reviewer, and QA.

Fixed profile option: `PJC_ALLOC_METH_BASIS_ZERO`. Fixed scope: `SITE` / `SITE`.
Reject any override of application, profile, level, or key. Never delete or
remove a row. Do not support upsert headers, profile-definition changes,
level changes, or Product/User values. UI navigation, filtering and sorting
are presentation actions; Codex returns equivalent task facts without a UI.

1. Resolve one configured Fusion environment and project context through the
   normal FSCR implementation route. Reuse a project; if none exists, follow
   repository project-intake rules. Never ask for credentials in the prompt.
2. Normalize the business choice using input validation. Run the fresh graph,
   including complete paginated reference reads. Delegate profile reads to
   `core.fusion-api.apps-common.profile-options` and its declared REST client.
   Use the same core REST client for the documented standard lookup read.
3. For `view` or `validate`, return the actual current state: absent row,
   present blank, recognized code or unrecognized stored text. Report active
   status and enabled/updatable capability as facts, with validation findings.
   Read-only assessment does not require PATCH or POST support, a writable
   Site level, or an active alternative choice. For a change, require active
   definition, enabled/updatable Site, target operation metadata and an active
   requested nonblank code. An existing blank or unrecognized value can be
   replaced with a valid requested choice after disclosing its exact before
   state. Never substitute the product fallback as stored-state evidence.
   Check explicit operation presence conditions before no-op classification:
   create on an existing row is blocked even when its value matches. For
   set/update/clear with valid presence, an exact existing current/desired
   match, including clear when already blank, is a verified no-op. Route it
   through assessment, report capability/activity findings, and require no
   POST/PATCH metadata, write approval or request.
4. For a changed value, show a preview containing environment, exact task and
   profile, application, SITE scope, before value and label, desired value and
   label, presence/absence, normalized POST/PATCH effect, the relative path
   below, and the exact body. Disclose that blank stored values use the ERROR
   runtime fallback. A missing-row create is a different approved effect from
   an existing-row update; never silently switch between them after approval.
   Obtain explicit approval immediately before execution bound to that preview.
   `preview` always stops here without a write.
5. Re-read the definition, Site capability, selected active lookup, and Site
   value immediately before the update. If any approved fact changed, stop
   and produce a fresh preview. This is a conflict check, not an atomic lock.
   Use If-Match only if the target actually returns a supported ETag; never
   invent an ETag. Disclose the remaining concurrency window when none exists.
6. Delegate exactly one approved request to Apps Common. Existing-row changes
   use PATCH on
   `/fscmRestApi/resources/11.13.18.05/profileOptions/PJC_ALLOC_METH_BASIS_ZERO/child/siteProfileOptionValues/SITE`.
   Its body contains only `ProfileOptionValue`: canonical `ERROR`,
   `SPREAD_EVENLY`, or JSON null for explicit clear. A confirmed missing-row
   create uses POST on the same collection path without `/SITE`, with only
   `LevelValue: "SITE"` and `ProfileOptionValue` (canonical code or the
   explicitly previewed create default null). Do not send definitions, level
   flags, audit fields, an upsert header, or any row-removal operation.
   Reserve the exact approved handoff locally and delegate execution to the
   Apps Common Profile Options workflow below. Record its observed result;
   no task-local script obtains credentials or sends a request.
   Do not assemble an inline transport/preflight wrapper or manually pass
   tokens. Never rebuild JSON after approval: whitespace and a final newline
   affect its hash.
7. Independently GET the exact Site item after the response and require
   `LevelValue=SITE` and `ProfileOptionValue` equal to the approved code or
   JSON null. A missing row after clear is failure; clear must preserve it.
   Report success only for a successful response plus matching readback.
   A timeout, lost response, rejection, or mismatch stops execution; reconcile
   with read-only calls before proposing any newly approved retry.
8. Return machine-readable task identity, normalized operation, status,
   current/desired/verified methods, no-op flag, validation path, approval
   fingerprint, diagnostics and safe next action. Register sanitized project
   artifacts and a skill-run/token-usage record using the declared core
   project services. Keep credentials, raw payloads, tokens, opaque links,
   internal IDs and protected runtime material out of durable records.
   Validate persisted records against their schemas. skill-run.status is only
   started, completed, failed or superseded; detailed outcome/stage fields belong
   in the referenced diagnostic artifact, not extra properties on the run record.

For example, the approved body for Spread evenly is
`{"ProfileOptionValue":"SPREAD_EVENLY"}`. Explicit blank uses
`{"ProfileOptionValue":null}`. A missing-row create example is
`{"LevelValue":"SITE","ProfileOptionValue":"ERROR"}`. Restoration is another
previewed and approved PATCH; never perform automatic compensation. A newly
created Site row cannot be restored to absence by this skill.

The configured-value API is the existing FSCR internal Apps Common contract.
The public `profileValues` API is read-only and cannot perform this change.
Fail closed if the target does not expose the required internal capability;
there is no browser execution fallback.

## Approved Provider Handoff

The selected execution route is core.fusion-api.apps-common.profile-options.
Read that skill and its profile-options reference before execution. It owns
authentication, the supported REST client invocation, authorization handling,
one approved write and independent saved-value readback. The task retains its
fixed profile, allowed operations, domain validation and fresh-state rules.
A transport function call or a provider name in a receipt is not this workflow.

The local helper has only prepare, reserve and record commands. It never
acquires credentials or dispatches a request. The former submit command is
unsupported; do not replay an old command or introduce a replacement HTTP client.

1. After read-only preflight, prepare the exact permitted body with
   scripts/submit_approved_request.py prepare --source <private-source.json>
   --output <private-approved-body.json>. Keep raw bodies and provider output in
   private runtime scratch outside the repository. Freeze the returned SHA-256.
2. Show the exact task, environment, profile, level/key, current/proposed values,
   operation, endpoint, body and effect. Obtain actual explicit approval.
   Approval is not inferred from intent, a JSON file or successful reads.
   Refresh baseline facts before proceeding; drift requires a new preview.
3. Record approved=true, task_code, environment, rest_base_url, method, endpoint,
   payload_sha256, approval_reference and the absolute attempt_file in the
   workflow approval binding. Optional language/if_match must be approved and
   supported by the selected provider; never use wildcard If-Match.
4. Run scripts/submit_approved_request.py reserve --approval-file <binding.json>
   --body-file <private-approved-body.json> --properties <selected-properties>
   --output <private-handoff.json> --attempt-file <selected-project-attempt.json>.
   The attempt must be in an existing non-template project's artifacts.
   Reservation durably consumes the approval reference before provider dispatch,
   including across renamed attempt files or artifact directories in the same project.
   A partial reservation is consumed too: reconcile; never reserve again.
   Reservation is not submission, acceptance, approval evidence or completion.
   Durable guard/attempt records contain only the conditional-validator digest;
   raw If-Match/ETag values remain in private runtime handoff/receipt files
   outside the repository. Never copy those private files into project evidence.
5. Hand the frozen operation to the existing Apps Common Profile Options
   workflow under the active implementation workflow. It must consume the
   exact selected environment/properties, method, endpoint, body and any approved
   headers from this handoff. Immediately recheck the frozen body hash, selected
   target and fresh baseline before invoking its declared REST client once.
   Do not invoke a pillar HTTP adapter, invent a Core API, switch to Data Loader,
   probe privilege with a write or retry on authentication/transport failure.
   A reserved attempt permits one dispatch only; after an interruption before
   or during dispatch, use read-only reconciliation instead of executing it.
6. Capture the actual provider result before recording acceptance. Normalize
   that observed result into a task-owned receipt, copying provider, task_code,
   environment, rest_base_url, approval_reference, method, endpoint,
   payload_sha256, action_sha256, language and if_match from the handoff; add
   observed http_status, private evidence_file and its evidence_sha256.
   This is task-owned bookkeeping, not an additional Core output contract.
   The evidence file must contain the captured result of this provider call.
   Never construct a success receipt from expected values or from reservation.
7. Run scripts/submit_approved_request.py record --handoff-file <private-handoff.json>
   --provider-receipt-file <private-observed-receipt.json>. It validates binding,
   target, payload and evidence hash and atomically saves the observed acceptance
   or rejection. A recording failure leaves the reservation consumed. Preserve
   actual provider evidence and reconcile without dispatching again. A lost
   result stays unknown; do not invent an HTTP status to complete bookkeeping.
8. Independently read back through the selected provider and apply every
   task-specific verification below/above. Local accepted status always has
   verified=false: it is HTTP acceptance only. Report successful saved-value
   verification separately, and advise re-login for next-session visibility.
   No-op/view never reserve a write. Repeated receipt recording is idempotent;
   it never invokes the provider or permits a second write.

## Setup Task Metadata

- Task name: `Specify Allocation Method for Zero-Basis Amounts`
- Task code: `PJC_PROJECT_ALLOCATION_METHOD_BASIS_AMOUNT_ZERO_PROFILE_OPT`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

Catalog export/import and CSV flags remain `Y`; these flags describe product
eligibility, not certification of every operation in this task skill.

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Do not submit FSM/CSV import from this skill. Task-specific matching,
   omission/null behavior and preservation of unrelated profile rows are not
   certified. An empty task export is not proof that the Site value is absent
   and must not be used as a restoration package. A future certified import
   must use `core.data-loader` with a validated immutable native package and
   that workflow's approval; never bypass it with a direct import call.

Use this task metadata when invoking those skills:

- Offering: `Project Financial Management`
- Functional area / Setup Object: `Project Costing Base`
- Setup task name: `Specify Allocation Method for Zero-Basis Amounts`
- Setup task code: `PJC_PROJECT_ALLOCATION_METHOD_BASIS_AMOUNT_ZERO_PROFILE_OPT`




## Defaults and Allocation Behavior

Report as exception (`ERROR`) is the product default and the runtime fallback
when no effective value is available. It is not a permission to overwrite an
existing value or to fill an omitted set/update request. Preserve an existing
`SPREAD_EVENLY` value unless the consultant explicitly requests a change.

The UI requires the profile level and its key; Codex supplies their fixed SITE
values and verifies them. The generic profile value model permits null, but
an omitted value on explicit create defaults to blank and its preview must
show the ERROR runtime fallback. Set/update requires a nonblank choice;
explicit clear is a separate intent and preserves the Site row. Application,
profile and audit fields are not consultant input.

With ERROR, applicable missing/zero-basis allocations produce exceptions.
With SPREAD_EVENLY, applicable prorate allocations use an equal share among
eligible basis targets. Target Percentage and Prorate retains its line grouping
and target percentage. Positive and negative amounts summing to zero also
reach the zero-total case. Do not spread across unrelated lines or override
target eligibility/exclusions. Updating this profile does not generate,
regenerate, recalculate, or validate an allocation batch, and does not prove a
downstream allocation result or immediate cache propagation to every session.

## Other Channels

FSM and CSV export share the task export route above. ESS supports the export
process only; it is not a separate setter. FBDI and HDL are not task routes.
Do not manufacture files, jobs or endpoints for those channels.

## Error Handling and Redaction

Apply ora_error_handling.md before preview and execution. On any failure,
classify input validation, catalog mismatch, auth/authz, transport/environment,
Fusion API, approval blocker or artifact persistence; stop with diagnostics and
a safe next action. An uncertain write requires read-only reconciliation and
fresh approval before any retry. Core owns request timeouts; this task has no
mutation job or polling loop. For a requested export, retain the owning export
workflow's bounded polling and process-log handling. Redact credentials,
secrets, bearer tokens, token caches, Authorization headers and protected
runtime data from every report. Record any verified side effect separately
from an output-persistence failure.

## Verification Examples

Before production adoption, complete a target-sandbox happy-path update and
independent readback through this Codex contract. The preflight graph and these
examples do not themselves certify a successful live update.

- “In my sandbox, preview Allocation Method for Zero-Basis Amounts as Spread
  evenly.” Resolve all preconditions and show the exact change; submit nothing.
- “Show the current Allocation Method for Zero-Basis Amounts in my sandbox.”
  Read and report the stored Site value; do not infer it from the default.
- “Set Allocation Method for Zero-Basis Amounts to Report as exception.”
  Resolve the environment; if already ERROR, return a verified no-op;
  otherwise preview and obtain exact approval for one existing-row update.
- “Create the missing Site value as Report as exception”: POST only if absence
  is confirmed, after showing and approving the exact create effect.
- “Clear the Site profile value”: preview a null PATCH preserving the row;
  obtain exact approval and verify the row remains with a null stored value.
- “Delete this setting”: refuse without mutation.

## Oracle References

- [Project Management profile options](https://docs.oracle.com/en/cloud/saas/project-management/26d/fapfm/oracle-project-portfolio-management-cloud-profile-options.html)
- [Zero total basis amount](https://docs.oracle.com/en/cloud/saas/project-management/26b/oapjc/what-happens-if-the-total-basis-amount-in-an-allocation-is-zero.html)
