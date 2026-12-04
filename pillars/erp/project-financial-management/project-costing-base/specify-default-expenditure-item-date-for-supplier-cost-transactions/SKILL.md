---
skill_id: "erp.project-financial-management.project-costing-base.specify-default-expenditure-item-date-for-supplier-cost-transactions"
name: "Specify Default Expenditure Item Date for Supplier Cost Transactions Setup Task Guidance"
description: "Use from Codex to view, set or create the Site-level PJC_DEFAULT_EI_DATE supplier-cost date-source setting through the shared Apps Common Profile Options capability."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Costing Base"
functional_area_code: "ORA_PJC_PROJ_COSTING_BASE_FA"
task_code: "PJC_DEF_EXPENDITURE_ITEM_DATE_FOR_SUPPLIER_CST_PROFILE_OPT"
task_name: "Specify Default Expenditure Item Date for Supplier Cost Transactions"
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
  - "date_source"
  - "execution_options"
  - "project_context"
outputs:
  - "approved_request_attempt"
  - "profile_option_result"
  - "execution_result"
  - "diagnostics"
  - "audit_summary"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "core.fusion-api.apps-common.profile-options"
  - "core.runbook"
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
uses_core:
  - "core.fusion-api.apps-common.profile-options"
  - "core.auth.fusion-oauth-authentication"
  - "core.fusion-api.rest-api-client"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-costing-base/specify-default-expenditure-item-date-for-supplier-cost-transactions/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-costing-base/specify-default-expenditure-item-date-for-supplier-cost-transactions/current/"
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
  - "Reads the exact profile definition, Site presence/value, level capabilities, choices and native method/field metadata."
  - "May read the authenticated principal's own account and current role assignments for access preflight; never provisions roles or changes permissions."
  - "After branch validation and exact operation approval, delegates one existing-Site PATCH or absent-Site POST through the shared profile-options capability."
required_privileges:
  - "FND_APP_MANAGE_ALL_PROFILE_VALUES_PRIV for a Site-value create or update"
  - "Own-account and role-assignment read access for automatic preflight, or current authoritative mapped privilege evidence if those reads are unavailable"
---

# Specify Default Expenditure Item Date for Supplier Cost Transactions

## Purpose and Task Identity

Maintain the Site date-source setting PJC_DEFAULT_EI_DATE, ApplicationId 10036,
under task PJC_DEF_EXPENDITURE_ITEM_DATE_FOR_SUPPLIER_CST_PROFILE_OPT, Project
Financial Management / Project Costing Base. This selects a date source; it
does not accept a literal expenditure date or process supplier transactions.

## Start Here: Reuse an Existing Project

A request to set this profile is not a request to initialize an implementation
project or create a Run Book. Before considering an initializer, discover local
workspaces at their actual depth, including gitignored project directories.
From the repository root, this read-only inventory works:

```bash
python3 - <<'PY'
from pathlib import Path
for path in sorted(Path("project").glob("*/state/project-state.json")):
    print(path)
PY
```

Read those state files and resolve the selected configuration's HTTPS origin
(scheme, host and effective port). Honor explicit project_context first. If it
is omitted, select the unique existing active Run Book binding for that origin
whose artifacts/shared/runbook/current/setup-task-plan.json contains this exact
task code/name and offering/functional-area context. If there is no exact-task
match but only one existing active binding for that origin, use that project.
If candidates remain ambiguous, ask which existing project to use. Missing,
unreadable, inactive or mismatched bindings hold execution; they never authorize
initialization, Run Book creation or changing an existing binding.

A shallow search such as find project -maxdepth 2 misses state/project-state.json.
An ignored directory omitted by rg is not proof that no project exists. Do not
create a date-named project as a fallback, run an initializer, call create-runbook,
merge-runbook or dashboard, or stamp Data Loader runID. Verify the selected
existing Run Book through read commands with its explicit bound journey ID.

## Codex Consultant Workflow

Execute entirely from Codex with the FSCR repository and configured Fusion
environment. Codex loads the resources, validates the current plan, resolves
references, prepares an exact preview, obtains operation-specific approval,
delegates to the shared profile-options capability and independently verifies
the result. Never require consultant navigation to a Fusion form, CodeSearch,
manual CSV editing or a task-local API client. Shared authentication may
require normal interactive sign-in.

Use router.implementation-router for project execution. An active Run Book is
a project readiness gate; core.runbook explicitly does not submit task data,
initiate this operation, own this capability's approval, or automatically mark
the task complete. The executor is core.fusion-api.apps-common.profile-options
using core.fusion-api.rest-api-client. If that route is unavailable, stop in
Codex with the exact blocker; no browser or loader fallback.

## Supported Operations and Inputs

- View returns the exact observed Site presence, raw current value, available
  choices and capability/eligibility diagnostics. No Site row is an observed
  absence, not a default. A blank or unknown current value can be reported.
- Set with an explicit eligible choice updates one existing Site row. If no
  Site row exists, Set selects the separately gated creation branch.
- Create explicitly requests a new Site row. Any existing Site row blocks
  Create; never turn it into an update or use upsert.
- Choice codes are POTRNSDT = Source document expenditure item date,
  INVGLDT = Transaction accounting date, INVSYSDT = Transaction creation date,
  INVTRNSDT = Transaction date. Accept exact codes or unique exact target
  meanings. Explicit shipped-default intent maps to POTRNSDT.
- Omitted choice on Set with an existing row preserves its raw value as no-op.
  Missing-row Set and Create need an explicit choice. Supplied blank,
  whitespace and JSON null are outside this skill's currently verified write
  surface; native service metadata permits a nullable Profile Value. Clearing
  is an unresolved UI-parity gap, not an Oracle mandatory-field rule or an
  established repository-wide FSCR policy. No silent default or reset.
- Codex derives omitted task/profile/application/SITE identity and verifies it.
  Reject supplied conflicting/blank/null keys, another scope, clearing,
  deletion, profile/lookup/level edits and transaction operations. No deletion
  action or execution route is supported.
- Task export and setup-data validation use the declared shared workflows.
  Native FSM/CSV import remains disabled: catalog dataloader_import_mode=FSM
  does not certify importer matching/null behavior or register a Data Loader BO.

## Read Order

1. ora-resource/ora_input_validation.md
2. ora-resource/ora_reference_lookups.md
3. ora-resource/ora_dependency_readiness.md
4. ora-resource/ora_defaulting_rules.md
5. ora-resource/ora_design_enforcement.md
6. ora-resource/ora_error_handling.md

Read Runtime Rule Execution below before evaluating the shipped registry.
Require exactly this task's code and name, 17 nodes and readiness `ready`.
Verify the graph against its owning source tables before external operations.
Missing or inconsistent guidance holds the request; do not rename task folders,
patch Core, run a substitute route or use a readiness override. Nodes perform
validation, reads, defaults and gates; terminals do not submit or certify a write.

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

## Preview and Execute Phases

Default execution_options.mode to preview. This invocation is read-only even
when operation is Set or Create: resolve references, apply defaults and design
checks, then return the branch-specific preview terminal with an immutable
proposed delta and any missing execution prerequisites. It does not require
mutation approval or claim setup completion.

After the user approves that exact preview, invoke the same task in execute mode
with its artifact/approval binding. Satisfy the unchanged Core guide's approval
preflight before starting this mutation invocation. Refresh context and reject
any changed target, presence, baseline, choice, branch or payload. No implicit
upgrade from preview to execute is permitted. View and preview-classified no-op
remain read-only. An explicit execute-mode Set/Create must still present its
prior approval binding at preflight, even if fresh reads subsequently show no-op;
then return without dispatch or duplicate approval. This does not certify an
uncertain earlier write or missing receipt.

Treat core/ as read-only for this task, including source, manifests, tests and
environment properties. Do not patch Core, rewrite authentication settings or
stamp Data Loader runID to make a task gate pass. Required preview, result and
run records belong in the selected project workspace. If an existing shared
operation would write a Core file, stop before that operation and report the
specific prerequisite; do not repair it or substitute another execution route.

Use the project's existing active Run Book binding for readiness. Compare its
configured environment with the selected Fusion target before external calls;
a mismatch holds the request without rewriting either binding or configuration.
For Run Book verification, use its existing read commands with the explicit bound
journey ID. Do not use dashboard, create or merge as a readiness probe: those
operations stamp Core Data Loader configuration. Do not initialize a project or
activate another Run Book from this task.

Resolve this task's capabilities from its declared profileOptionLevels child
fields; absent flattened parent flags do not prove that Site is disabled.

## Execution Contract

1. Resolve the configured target and fixed task. Execute the context resolver in
   its declared order and complete all pages. Failed reads never mean absence.
   Keep Site row presence separate from a null/blank value.
2. Apply input/default/classification rules. View and preview-classified no-op
   do not require write privilege or mutation approval. An execute-mode
   Set/Create still satisfies the pre-start approval binding described above;
   a fresh no-op result never dispatches or requests duplicate approval.
3. For create or changed Set, require an active definition, Site Y/Y, an exact
   enabled/effective chosen code and the matching native method/field contract.
   During preview, attempt resolve_pjc_supplier_date_write_access from
   ora_reference_lookups.md using the existing Core login and REST client before
   asking the consultant for privilege evidence. A complete current seeded-role
   assignment plus its documented Oracle inheritance is an accepted preflight
   evidence path; it is not full tenant effective-privilege introspection.
   Preview may report missing execution prerequisites. Before execute mode,
   require the routed project gate and current access evidence for
   FND_APP_MANAGE_ALL_PROFILE_VALUES_PRIV. A profile GET/describe alone or an
   administrator-looking username is not write privilege. If the declared
   access reads or role mapping cannot establish access, report their exact
   limitation and request only the missing evidence; do not change permissions.
4. Prepare the immutable preview showing configured target, exact identities,
   create/update branch, observed presence and raw prior value, desired code and
   meaning, endpoint, exact body and payload checksum. Complete this capability's
   one operation-specific approval immediately before submission. Approval of an
   older design or another operation is insufficient.
5. Re-read current presence/value/capabilities. Any material change invalidates
   the preview; never silently switch create/update. Initial isolated testing
   requires no concurrent writer. Only use a server-returned conditional-write
   mechanism when its behavior is verified; a fresh comparison is not atomic.
6. For update, PATCH the independently resolved existing Site item under
   /fscmRestApi/resources/11.13.18.05/profileOptions/PJC_DEFAULT_EI_DATE/child/siteProfileOptionValues/SITE.
   Body contains only ProfileOptionValue with the selected code.
7. For creation, after a complete zero-row Site read, POST to
   /fscmRestApi/resources/11.13.18.05/profileOptions/PJC_DEFAULT_EI_DATE/child/siteProfileOptionValues.
   Body contains exactly LevelValue=SITE and ProfileOptionValue with the selected
   code. The Site resource supplies its level; do not send parent IDs, LevelName,
   audit fields or Upsert-Mode. Audit fields remain system-managed.
8. Reserve the exact approved handoff locally and delegate execution to the
   Apps Common Profile Options workflow below. Record its observed result;
   no task-local script obtains credentials or sends a request.
   Neither authentication refresh nor an uncertain response permits automatic
   replay. Validate returned links against the configured HTTPS origin/effective
   port and exact fixed resource identity.
9. Persist the owning framework's sanitized status/correlation and checksum
   record in the project; protected raw responses remain outside project and
   reusable files. Independently GET the exact Site item and reread parent and
   level business metadata. Require one SITE value equal to the desired code
   and preserved definition/flags. System audit fields may change normally.
   CREATE_READY/UPDATE_READY and HTTP acceptance alone are not completion.
10. Report configured persistence separately from effective-session and
    transaction behavior. If requested, use the shared capability's documented
    profileValues read with its own resolved identity and separately established
    fresh-session evidence. Category restrictions can prevent that read; do not change a
    profile category to make the test pass. Transaction derivation needs a
    separately authorized transaction workflow and fixture.

Only declared GETs (including the own-principal account/role preflight), the
absent-Site collection POST and the existing-Site PATCH are permitted. No
configuration import, alternate-scope operation or route fallback is enabled.
Empty FSM exports prove no current value or default.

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

## Error Handling and Recovery

Load ora_error_handling.md before preview. Return exact missing gates and
classified diagnostics. Duplicate/race POST conflict, changed baseline, failed
readback, lost response or lost receipt holds further writes. Reconcile exact
Site state and available sanitized operation evidence before preparing a new
approved action. Do not retry a mutation automatically or compensate, clear,
restore, change permissions or switch routes.

Redact credentials, access/refresh tokens, Authorization headers, token-cache
contents, private keys and protected raw payloads from diagnostics and reusable
artifacts. Retain only the owning framework's sanitized evidence references.

Shared cached-token read refresh remains bounded by Core. Writes belong to the selected Apps Common Profile Options workflow and
stop on rejection without replay.
This profile maintenance operation submits no standalone ESS job.

## Scope and Product Behavior

POTRNSDT is the delivered seeded choice. It is not the default for an omitted
Set on an existing customer value or proof that New prepopulates Profile Value.
Profile Level/key is fixed SITE; Product/User are not enabled for this task.
Users consume saved profile changes after their next sign-in.

Applicable supplier-date derivation selects the configured source. The source
document branch uses a supplied expenditure date, otherwise the purchase-order
distribution date when a distribution is supplied, otherwise transaction date.
With a purchase-order distribution and the invoice date-override feature enabled,
the candidate is capped at the earliest candidate/project/task/current-award end
date; absent end dates do not constrain it. Then a null result falls back to
current database date and the returned date is truncated to a day. A derivation
exception returns null. This is consumer behavior, not a setup-task computation.

Receipt callers have their own supplied inputs and exclusions; do not equate an
invoice test with receipt coverage. Qualifying receipt import supplies receipt
date, accounting date, existing expenditure date and current database date as
creation input, with no purchase-order distribution for the cap. Inventory item
cost and inventory overhead entries skip that receipt re-derivation branch.
A null returned result preserves the receipt caller's prior expenditure date.


## Testing and Release Status

See the [offline regression checks and assisted cases](../../noship/tests/project-costing-base/specify-default-expenditure-item-date-for-supplier-cost-transactions-unit-cases.md).

Full UI parity is not certified. The task's selected-choice enabled/effective
check is a task eligibility guard: the observed SqlValidation selects this
lookup type without explicit enabled/date predicates. Do not claim that this
SQL alone proves native UI rejection of disabled or expired choices. Current
four target choices are enabled/effective; altered-choice native behavior,
clearing and New/Save/Cancel lifecycle still need controlled verification.

The v0.2.2 existing-Site happy path passed from Codex on 21 October 2026: one approved
PATCH selecting Transaction accounting date returned HTTP 200; independent
item and collection reads matched the selected value, and parent definition
and level business metadata were preserved. This verifies configured
persistence for that existing-Site update, not all four native choices,
effective-session behavior or downstream transaction derivation.

Version 0.2.3 makes the Core read-only boundary explicit, including Run Book
readiness checks that must not stamp configuration. On 21 October 2026, a fresh
same-value request correctly returned no-op. A separately approved v0.2.3
happy-path PATCH then changed INVGLDT to POTRNSDT, returned HTTP 200 and matched
independent item and collection reads. Parent definition and level business
metadata were preserved. Core tracked files were unchanged throughout the run.
These results supplement the earlier version's historical result; they do not
certify the remaining two native choices, creation or downstream behavior.

The v0.2.5 preflight regression on 22 October 2026 reused an existing matching
task workspace, verified current own-account role assignments through the
declared read route, and read its Run Book using the explicit existing binding.
No initializer, new Run Book, profile write or Core configuration stamp was
part of that regression. Its access evidence used documented standard seeded
inheritance, not full tenant effective-privilege introspection. Mutation still
requires a fresh exact preview and approval; this preflight is not a new native
update acceptance result.

Missing-Site creation still requires current scope approval and its own
controlled test. Existing-Site approval does not approve the creation branch.

Start with the normal Codex request: "In the approved sandbox, set Default
Expenditure Item Date for Supplier Cost Transactions to Transaction accounting
date." Resolve current state, prepare one exact approved delta, submit once and
independently read it back. Restore a changed baseline only through its own
approved update plan.

Creation needs an eligible sandbox where the fixed Site row is genuinely absent.
Do not remove an existing row or use another profile to manufacture a fixture.
A schema/POST capability check is not a passed create test. Keep update, create,
input/default evaluations, injected failures, effective-session behavior,
UI Save/Cancel and downstream tests separately identified in the test report.
Never mark unexecuted cases passed.

## Public Guidance

- [Project Management profile options](https://docs.oracle.com/en/cloud/saas/project-management/26d/fapfm/oracle-project-portfolio-management-cloud-profile-options.html)
- [Set Profile Option Values](https://docs.oracle.com/en/cloud/saas/applications-common/26d/facia/set-profile-option-values.html)
- [Profile definitions, SQL validation and levels](https://docs.oracle.com/en/cloud/saas/applications-common/26d/facia/create-and-edit-profile-options.html)
- [Project transaction date derivation](https://docs.oracle.com/en/cloud/saas/project-management/26d/oapjc/how-are-project-transaction-dates-defaulted-in-oracle-projects.html)
