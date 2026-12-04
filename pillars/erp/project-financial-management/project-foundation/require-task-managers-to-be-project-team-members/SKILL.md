---
skill_id: "erp.project-financial-management.project-foundation.require-task-managers-to-be-project-team-members"
name: "Require Task Managers to be Project Team Members Setup Task Guidance"
description: "Views or sets whether task managers must be project team members by maintaining the existing Site value of PJF_TM_PROJ_MEMBER through Codex and the common Profile Options provider."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Foundation"
functional_area_code: "ORA_PJF_PROJECT_FOUNDATION_FA"
task_code: "PJF_TASK_MANAGERS_MUST_BE_PROJECT_MEMBERS_PROFILE_OPTION"
task_name: "Require Task Managers to be Project Team Members"
parent_skill_id: "erp.project-financial-management.project-foundation"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "orchestration"
execution_mode: "hybrid"
owner_team: "ERP project financial management pillar team"
version: "0.2.0"
inputs:
  - "approved_request_binding"
  - "fusion_environment_context"
  - "profile_option_request"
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
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.fusion-api.apps-common.profile-options"
  - "core.fusion-api.rest-api-client"
  - "core.auth.fusion-oauth-authentication"
uses_core:
  - "core.fusion-api.apps-common.profile-options"
  - "core.fusion-api.rest-api-client"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/require-task-managers-to-be-project-team-members/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/require-task-managers-to-be-project-team-members/current/"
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
  - "Reads the fixed profile definition, level capabilities, service metadata, and existing Site value."
  - "After current exact preview approval, delegates one existing Site-value PATCH through the common Profile Options provider."
required_privileges:
  - "FND_APP_MANAGE_ALL_PROFILE_VALUES_PRIV for an existing Site-value update"
---

# Require Task Managers to be Project Team Members Setup Task Guidance

## Purpose

Use this task from Codex to view or set **Task Managers Must Be Project Team
Members**, fixed profile `PJF_TM_PROJ_MEMBER`, at **Site** level. Yes stores `Y`;
No stores `N`. The delivered initial value is No/N. Omitted change intent means
view, never resetting a customer's value to the initial default.

The setting controls the project-team prerequisite in supporting task-manager
consumers. It does not add project members, assign managers, change workforce
eligibility or certify every task-import route. Users consume changed profile
values on their next sign-in; persisted configuration and consumer acceptance
are separate results.

## Setup Task Skill Contract

- task_code: `PJF_TASK_MANAGERS_MUST_BE_PROJECT_MEMBERS_PROFILE_OPTION`
- task_name: `Require Task Managers to be Project Team Members`
- parent_skill_id: `erp.project-financial-management.project-foundation`
- pillar: `ERP`
- offering: `Project Financial Management`
- functional_area: `Project Foundation`
- functional_area_code: `ORA_PJF_PROJECT_FOUNDATION_FA`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use one target environment and one requested Site value per invocation. Examples:

- "View Require Task Managers to be Project Team Members in the selected sandbox."
- "Require task managers to be project team members in the selected sandbox."
- "Set Task Managers Must Be Project Team Members to No in the selected sandbox."

For set, `profile_option_request` supplies `operation: set` and an explicit
`membership_required` of Yes, No, Y or N. Codex translates clear natural-language
intent into that request; clarify ambiguous intent. For view, omit the desired
value or use `operation: view`. An explicit set without a value is missing
required input, not a view. A view with a supplied change is contradictory.

Profile Level is a required UI field and is derived as SITE for this task.
Profile option identity is fixed. Application, module, display name, definition
dates and description are read-only reference information, not change inputs.
Product Name and User Name do not apply to this Site operation. Blank/null
values and unsupported input fields fail validation. The task's nonblank Y/N
update policy prevents any implicit clearing of the configured value.

All configuration operations run from Codex through the declared API provider.
Do not navigate, click Save, automate a browser, or ask a consultant to complete
the setup in the UI as an execution fallback. Normal OAuth sign-in may require
the user's browser authentication; it does not move configuration work to UI.

## Read Order and Registry Gate

1. Read Runtime Rule Execution below.
2. Read this manifest and `ora-resource/ora_rule_registry.json`.
3. Apply the exact-task registry preflight below. A ready flag alone cannot
   override missing rules or inconsistent source/graph definitions.
4. Require readiness `ready`; load the source heading of
   every reachable node. Load `ora_error_handling.md` before any preview.
5. Read `core/fusion-api/apps-common/profile-options/SKILL.md` and its linked
   profile reference, then the shared REST client and OAuth skill instructions.

The task graph validates inputs, reads the fixed target state, applies the
documented intent/default rules and returns VIEW_READY, NOOP_READY or
UPDATE_READY. UPDATE_READY hands control back to this skill's execution
contract below. A validation terminal does not mean a write occurred.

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

## Setup Task Metadata

- Task name: `Require Task Managers to be Project Team Members`
- Task code: `PJF_TASK_MANAGERS_MUST_BE_PROJECT_MEMBERS_PROFILE_OPTION`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## Catalog Metadata and Optional Export

The Y export/import flags and generated `dataloader_import_mode: FSM` describe
catalog capability. They do not select a Data Loader route for the Site update.
No registered REST Data Loader business object is claimed.

Only when an FSM export is explicitly requested, use
`shared.setup-export.task-level-export`, then the declared setup/reference
validators. An empty export does not prove that a Site row is absent or that N
must be written. Native FSM import is outside this skill's executable scope;
do not use catalog flags to bypass the selected common-provider update.

Use this task metadata when invoking those skills:

- Offering: `Project Financial Management`
- Functional area / Setup Object: `Project Foundation`
- Setup task name: `Require Task Managers to be Project Team Members`
- Setup task code: `PJF_TASK_MANAGERS_MUST_BE_PROJECT_MEMBERS_PROFILE_OPTION`




## Codex Preflight and Execution Contract

1. Resolve one registered target and the selected FSCR implementation project.
   Use the routed workspace workflow; do not guess an environment. Read its
   configured standard Fusion API origin without displaying credentials.
   Treat every tracked core file, including environment properties, as
   read-only. Select the existing client configuration with its supported
   `--properties` argument; if an authorized external runtime configuration is
   needed, keep it outside the reusable repository and project artifacts.
   Never modify shared code, authentication settings or core documentation to
   make this task run. An unavailable target configuration is a blocker.
2. Evaluate the planned task graph. Its live resolvers read the fixed profile,
   all level rows, the Site collection and the exact Site item, plus advertised
   service capabilities for a set. Follow complete pagination. This task reads
   level flags from `profileOptionLevels`; never assume those flags exist on
   the parent profile response.
3. Validate the exact profile, active definition, SITE capability and one
   existing SITE value of Y or N. Set additionally requires enabled/updatable
   Site flags, advertised Site PATCH/field mutability and management access.
   Missing/ambiguous or failed reads block set. Do not create a missing row.
4. For VIEW_READY return the fresh current code and label with no write. For
   NOOP_READY return a verified no-op, with no PATCH. For UPDATE_READY prepare
   the exact environment, profile, SITE/SITE key, before/after codes and labels,
   environment-wide effect, fixed PATCH resource, body and payload SHA-256.
   Obtain explicit runtime approval for that preview. Design sign-off does not
   approve a live change.
5. Use only this existing item through
   `core.fusion-api.apps-common.profile-options`:

   ```text
   /fscmRestApi/resources/11.13.18.05/profileOptions/PJF_TM_PROJ_MEMBER/child/siteProfileOptionValues/SITE
   ```

   The exact UTF-8 JSON body contains only `ProfileOptionValue`, with the
   explicit normalized `Y` or `N`. Never send LevelValue, LevelName, parent IDs,
   profile definitions, timestamps, audit fields or additional attributes.
6. Designate the framework's durable sanitized receipt before dispatch. Retain
   normalized intent, target alias, previous/desired values, payload checksum,
   approval binding, submission stage and safe resume state. Put temporary
   payload bytes and raw HTTP responses only in protected runtime scratch
   outside the reusable repository and project artifacts. Use existing core
   services; never create another HTTP client or credentials store. The task's
   local helper only binds and records the approved provider handoff; it cannot execute it.
7. Immediately before dispatch, refresh definition, levels and exact Site
   baseline. Any material difference invalidates the preview and approval.
   If another actor has already set the requested value, reconcile and return
   no-op without PATCH. A read-before-write check is not an atomic lock: use a
   controlled administrator window and do not claim concurrency guarantees.
8. Reserve the exact approved handoff locally, then delegate the one permitted
   PATCH to the Apps Common Profile Options workflow as described below.
   Record its observed result without mutation replay.
9. Independently read the Site item and collection, definition and level
   business metadata. Require one SITE row equal to the desired code and
   preserved definition/level flags. Server-managed audit fields may change.
   Report verified update only after these checks. HTTP acceptance or a ready
   validation plan alone is not completion.
10. Return the task code/name, viewed/no-op/verified-update/failed/unknown status,
    completed rule path, safe validated facts, approved checksum, sanitized
    correlation evidence when permitted by the framework, verification result,
    blockers and one safe next action. For effective-session or downstream
    acceptance, use a fresh sign-in and a separately authorized consuming task
    workflow; never create memberships or task assignments in this skill.

Only the documented GETs and one existing-item PATCH are allowed. There is no
create/upsert, clear, delete, alternate scope, direct ESS job or import action.
A removal request is unsupported; do not reinterpret it as No, clear, or any
other mutation. A failed API operation never authorizes UI fallback.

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

## Errors, Timeouts and Recovery

Apply `ora_error_handling.md` and the existing FSCR diagnostic contracts.
Classify input, identity/catalog, authorization, transport, Fusion API,
approval, receipt persistence and verification failures distinctly. A failed
read is not absence. A missing or non-Y/N Site value is a blocked baseline.
Do not attempt to repair definition, scope, privilege or missing rows here.

Reads may use the core client's one authentication refresh; API reads use its
bounded timeout, normally 60 seconds. No process polling applies to PATCH.
After any rejected/uncertain PATCH, lost response, lost receipt or failed
readback, stop and reconcile the exact Site value and original operation.
Do not retry, compensate or restore automatically. Any necessary subsequent
update is a new exact preview and approval. Redact tokens, credentials,
Authorization headers, private keys and protected raw responses.

## Inputs

- `fusion_environment_context` — required exact registered target
- `profile_option_request` — view, or set with explicit Yes/No/Y/N
- `project_context`
- `execution_options` — includes the task runtime approval boundary

## Outputs

- `profile_option_result`
- `execution_result`
- `diagnostics`
- `audit_summary`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the parent functional-area skill for sequencing and scope. Record sanitized
project artifacts, skill runs and token usage through the manifest's existing
project services. Do not store credentials or protected runtime material in
those artifacts. Reviewer group: ERP Project Foundation pillar lead/SME and QA.

Start acceptance with one normal Codex request: "In the approved sandbox,
require task managers to be project team members by setting the Site value to
Yes." Resolve current state, preview, obtain runtime approval, dispatch once
and independently read back. A current Yes produces no-op and does not prove a
changed-value test. The acceptance matrix distinguishes offline graph checks,
read-only live checks, configured persistence and refreshed-session behavior.
A controlled sandbox changed-value update and independent configured-state
readback have passed. Refreshed-session and downstream consumer acceptance
remain separate checks. See
[acceptance checks](../../noship/tests/project-foundation/require-task-managers-to-be-project-team-members-unit-cases.md) for the prepared case and the
separate verification results.

## Public Guidance

- [Project Management profile options](https://docs.oracle.com/en/cloud/saas/project-management/26d/fapfm/oracle-project-portfolio-management-cloud-profile-options.html)
- [Set Profile Option Values](https://docs.oracle.com/en/cloud/saas/applications-common/26d/facia/set-profile-option-values.html)
- [Profile definitions, SQL validation and levels](https://docs.oracle.com/en/cloud/saas/applications-common/26d/facia/create-and-edit-profile-options.html)
