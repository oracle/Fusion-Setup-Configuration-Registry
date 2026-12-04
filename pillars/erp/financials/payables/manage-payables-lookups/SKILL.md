---
skill_id: "erp.financials.payables.manage-payables-lookups"
name: "Manage Payables Lookups"
description: "Reads Payables lookup types and codes, creates codes through the selected REST/FSM route, and creates or updates types. Lookup-code updates are unsupported."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Payables"
functional_area_code: "FIN_PAYABLES_DEPLOYED"
task_code: "AP_MANAGE_PAYABLES_LOOKUPS"
task_name: "Manage Payables Lookups"
parent_skill_id: "erp.financials.payables"
available_flag: "Y"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "orchestration"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
inputs: ["project_context", "fusion_environment_context", "lookup_request", "execution_options"]
outputs: ["normalized_request", "validation_result", "execution_result", "verification_result", "skill_run_record", "token_usage_record"]
depends_on: ["core.fusion-api.apps-common.lookups", "core.data-loader", "shared.setup-export.task-level-export"]
uses_core:
  - "core.data-loader"
  - "core.fusion-api.apps-common.lookups"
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
  required_fields: ["activity_start_time", "skill_id", "task", "trigger", "artifacts_written", "files_read", "estimated_input_tokens", "estimated_output_tokens", "estimated_total_tokens", "estimation_method", "notes"]
state_updates: ["design_decisions", "configuration_blueprints", "validation_results", "token_usage_records"]
workspace_outputs:
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/payables/manage-payables-lookups/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
applicability:
  industries: ["All"]
  countries: ["All"]
  fusion_releases: ["Current Oracle Fusion Cloud release"]
side_effects: ["Reads lookup resources and performs approved REST operations or FSM task CSV imports through existing Core/shared services."]
required_privileges: ["Fusion privileges for the selected lookup operation or FSM task export/import"]
---

# Manage Payables Lookups

## Purpose

Use this skill for AP_MANAGE_PAYABLES_LOOKUPS in Financials / Payables.
The task owns business validation, saved-context checking and its operation-specific
REST guidance. Reuse [Core Apps Common Lookups](../../../../../core/fusion-api/apps-common/lookups/SKILL.md)
and the existing Core authentication/transport services without modifying them.
For this task, the [Payables Generic contract](references/generic-lookups.md)
selects the exact finder and paging behavior; its operation-specific instructions
take precedence over Core's broad ApplicationCode description.
Reviewers are the Financials/Payables SME, core owner and QA.

## Authenticated account

Follow the mandatory [authenticated-account contract](../references/authenticated-actor.md)
for every live lookup read, reference check, export, import, status check and
write. Use [guarded REST](../scripts/guarded_rest.py) with task code
`AP_MANAGE_PAYABLES_LOOKUPS` for Core REST reads, including pagination and
post-write readback. Retain the resolved acting account and include it in the
existing operation preview. Subsequent invocations must name that same account;
the first discovery may resolve it when no account was selected.

For BOSS module taxonomy only, use guarded_rest.py with --reference-service boss
under the authenticated-account contract's read-only exception. Fusion scope
verifies selfDetails; boss_scope reads taxonomy in the same configured environment
and client context. Do not infer the BOSS username from the Fusion identity or
reuse this reference exception for writes, exports or imports.

Every initial, explicit or refreshed standard Fusion token must pass the actor
gate before a business request; the BOSS taxonomy exception follows its separate
service-context checks above. The existing write preflight uses the same gate with the
approved account; the FSM route uses the guarded Data Loader below. An account
or context mismatch stops the operation. This adds no approval step and does
not change Core cache behavior for other skills.

## Supported operations

| Request | Route | Scope |
|---|---|---|
| Find or read types and codes | GET | Exact LookupType; discover ViewApplicationId when omitted, then bind the exact parent |
| Read a code's creator | GET through Core | Return the exact code-level CreatedBy using the audit-read workflow below; never substitute parent or translation audit fields |
| Create a Generic type | POST on genericLookups | New customer User type, explicit ViewApplicationId including 200, validated Payables module and exact absence check |
| Create a code in view 200 | Core Data Loader, FSM task CSV import | Existing eligible User or Extensible parent; validated task ZIP and approval required |
| Create a code in another view | REST POST on the selected parent's lookupCodes collection | Existing eligible User or Extensible parent; resolved view must not be 200 |
| Update an existing type | PATCH on the returned parent item link | Meaning, Description and ModuleId, subject to policy and reference validation |

## Unsupported operation: update a lookup code

Lookup-code updates are not supported by this skill, for any field, view or lookup
category. Return `CODE_UPDATE_UNSUPPORTED` at intake, before authentication,
discovery, code reads, preview preparation or approval. The local checker returns
`BLOCKED`; this is a task capability restriction, not a claim about Oracle APIs.

Do not send a code PATCH, delegate it to Core, convert it to create/upsert, or use
FSM matching-row behavior as an update route. Code/creator validation settings,
receipts and approvals cannot enable this operation. Code reads, creator
inquiries, code creation and lookup-type updates retain their selected workflows.

## Lookup category routing

Generic new-type requests use the [type-create workflow](references/generic-type-create.md), including an explicitly requested ViewApplicationId of 200. This is a documented-contract path, not a claim of successful creation in every deployment.
Only explicitly selected Standard new-type requests use the [Standard lookup workflow](../../../../../core/fusion-api/apps-common/lookups/references/standard-lookups.md).
An explicitly requested Set-enabled lookup uses [core's Set-enabled contract](../../../../../core/fusion-api/apps-common/lookups/references/set-enabled-lookups.md).
Establish its type and reference-set identity before selecting that view; a named Generic request never falls back to another category.
Core delegation remains subject to this task's supported operations; Core capabilities do not enable lookup-code updates here.

## View-200 code creation: FSM only

Never use a lookup REST API to create a lookup code whose resolved
`ViewApplicationId` is `200`. Route it to the
[FSM code-create workflow](references/fsm-code-create.md), including seeded and
customer-created parents and both ANON and SECURE access. This is the user's
explicit Payables routing rule, not a claim that Oracle universally prohibits
REST creation. Do not try REST first, switch lookup categories, use upsert, or
reinterpret a create as an update to bypass it.

Resolve identity before choosing the route; owning `ApplicationId` is separate
from `ViewApplicationId`. This creation rule does not change GET or lookup-type create/update support.
Lookup-code updates remain unsupported.
The [Core Data Loader](../../../../../core/data-loader/SKILL.md) owns every FSM
submission, including preflight, Task Hook validation and exact-artifact approval.
Invoke its selected public CLIs through the [Lookups loader guard](../scripts/guarded_data_loader.py)
as required by the FSM workflow, retaining native arguments and approval records.
Do not submit through a Shared import script or direct import API. Missing FSM
prerequisites stop creation, never trigger a REST fallback.

## View-200 code absence checks

For lookup-code creation with resolved `ViewApplicationId=200`, do not check
whether the code is absent and do not ask for absence confirmation or search
evidence. Record the check as not performed, never as verified. Keep parent
identity, configuration, field validation, approval and saved-value verification.
This exception applies to code creation, not new lookup types or other views.

FSM can match an existing row. Disclose that importer behavior for a genuine
create request and do not claim insertion without evidence. It is not an update
capability: reject explicit update intent or supplied evidence of an intended
existing-code edit; do not relabel it as creation.

## Read order

1. [Input validation](ora-resource/ora_input_validation.md).
2. [Reference resolution](ora-resource/ora_reference_lookups.md).
3. [Dependency readiness](ora-resource/ora_dependency_readiness.md).
4. [Defaults](ora-resource/ora_defaulting_rules.md).
5. [Business policy](ora-resource/ora_design_enforcement.md).
6. [Errors and verification](ora-resource/ora_error_handling.md).

For task rules, select AP_MANAGE_PAYABLES_LOOKUPS in the compiled
[registry](ora-resource/ora_rule_registry.json). Before proceeding, check task
identity, ready status, the start node, unique node IDs, an acyclic graph, each
reachable source anchor and resolver, action, prerequisite and transition. Stop
if the graph or source is missing, inconsistent or not ready. Start at the declared start node; execute
only applicable declared actions after their prerequisites pass, record each
node's sanitized evidence and declared outcome, and follow its matching
transition to a terminal. Stop on a missing or unrecognized outcome. The graph
returns rule results to the invoking workflow; the REST execution contract below
owns the subsequent operation and its preview and approval.

## Preflight and REST execution

For Generic type creation, use [the type-create workflow](references/generic-type-create.md)
instead of the existing-parent steps below. It rejoins the same approval,
single-request Core transport and fresh-verification discipline. Do not discover
the identity of a not-yet-created type or treat its expected absence as a missing parent.

1. Reject lookup-code update requests with CODE_UPDATE_UNSUPPORTED before any live operation. For a supported request, resolve the selected environment, operation and exact LookupType. ViewApplicationId is optional at intake, but mandatory in the resolved identity and any write preview. Bind the view ID to the requested type; use an existing type's view for a new type only when the user explicitly scopes it to that view. Read-only requests need no mutation approval.
2. Use [identity discovery](references/generic-lookups.md#identity-discovery) through Core's shared REST client when ViewApplicationId is omitted. Resolve a unique exact type automatically; ask for a choice only when distinct identities remain ambiguous. Honor an explicitly supplied view without fallback. Resolve existing-parent context through the export-first and conditional REST rules in [ora_reference_lookups.md](ora-resource/ora_reference_lookups.md): for view-200 code creation, sufficient current task-export parent evidence avoids a redundant parent REST read; otherwise use the exact REST resolver. Other operations retain their REST parent-resolution requirements. Follow actual returned parent/child links when the selected operation needs REST resource addresses. Discovery does not grant write eligibility.
3. For a code create with resolved view 200, follow the FSM code-create workflow. For other code creates, inspect the selected code collection for collisions with sufficient privileges and complete paging. For a type update, read the exact current type. For an explicit creator inquiry, use the [code audit read](references/lookup-code-audit.md). Preserve each response's association with the selected parent. Return read-only results here without write-body, policy-preview or mutation-approval requirements.
4. Apply the task resources and the [Generic REST write contract](references/generic-lookup-writes.md). Use a minimal JSON body containing the requested writable fields and applicable explicit create default. Preserve unrequested values by omitting them from PATCH. Validate explicitly requested nulls against the selected field contract.
5. Use [check_configuration_context.py](scripts/check_configuration_context.py) to bind saved Generic context to the exact REST preview and apply task policy. Apply defaults_applied before preview and require prepared_body_sha256 to match the exact prepared JSON body. Its receipt checks supplied evidence; current environment, privileges, response provenance and resource association remain workflow checks.
6. Present the exact environment, selected resource, HTTP method, normalized body and business effect. Obtain approval immediately before a POST or PATCH, bound to that preview. A changed resource, body or environment needs refreshed approval.
7. Execute once using the [Payables write-transport instructions](references/generic-lookup-writes.md#write-transport), which validate the trusted origin locally and delegate to the existing Core transport, with the returned resource path and reviewed body. Retain sanitized HTTP status and request identifiers. On failure or timeout, follow the error resource before considering another write.
8. Read the affected resource again through Core. Compare requested fields and the unchanged business values captured before a type update. Report verified completion only when the requested values and applicable preservation assertions hold; a successful write alone is execution evidence.

Do not send a retrieved resource wholesale as a PATCH body. Identity, audit and security fields are not ordinary edits.
Do not infer writable fields from a GET response or infer additional schema fields from similarly named lookup views.

## Configuration check

The checker accepts type/code create and type update previews. A code-update
preview returns `CODE_UPDATE_UNSUPPORTED` before saved-parent or field validation,
regardless of supplied options, current-resource evidence or approval fields. It
produces no prepared body or approval for that operation.

For supported previews, provide operation, resource, targetKey with exact
LookupType and integer ViewApplicationId (plus LookupCode for code create),
and the proposed body. Type updates require the exact currentResource and its
requested before-values. Code create in view 200 returns `FSM_IMPORT_REQUIRED`
and selects Core Data Loader's FSM route; this REST checker does not validate CSV ZIPs.
For a ModuleId change, moduleEvidence must contain the exact ModuleId and a nonempty
evidence reference from current application-taxonomy validation. Missing authoritative
evidence blocks that change, not unrelated supported field updates.
For type creation, supply complete empty exact type/view query pages instead of an
existing parent, and the module ownership evidence defined in the type-create workflow.
The checker returns an ABSENT context, applies CustomizationLevel U only when omitted,
and never treats that receipt as approval or live success.

```bash
python3 pillars/erp/financials/payables/manage-payables-lookups/scripts/check_configuration_context.py \
  --preview '<rest-preview.json>' --lookup-type '<exact type>' \
  --view-application-id <explicit integer> --response-page '<parent-page.json>' \
  --output '<new-configuration-receipt.json>'
```

Repeat response-page for every returned parent page. The checker delegates identity,
paging and configuration parsing to the task-local Generic context helper. It does not grant approval or make HTTP requests.
The receipt field core_context and error code CORE_CONTEXT_UNRESOLVED identify
context supplied by this Payables task.
Exit status 0 means saved-input policy validation passed; 1 means blocked or evidence
could not be written. Neither status proves live eligibility or execution.

## Durable results

Persist sanitized request fingerprints, rule outcomes, approval fingerprints, HTTP result identifiers,
verification results and a safe resume stage in the project workspace. Register durable outputs and
record the run and token usage. Redact credentials, tokens, authorization headers and
protected field values. Keep temporary request bodies and protected response material out
of tracked files and durable reports. Never record a raw server error as safe diagnostics.

For failed or partially completed runs, include status, stage, failure_class,
message, recommended_action, environment, skill_id, artifact_refs and available
HTTP/process identifiers in the durable diagnostic. Record the checks performed;
preserve successful outputs and identify each failed unit in errors with stage,
entity_id, message, failure_class and recommended_action. The offline checker
receipt is an input to this workflow diagnostic, not a replacement for its
environment and execution context.

## Contract ownership

Operation-specific field contracts are maintained in this task's internal references.
Configuration levels are U = User, E = Extensible and S = System. Apply the
configuration eligibility rules before preparing a write. Standard-task UI
instructions do not restrict the separate Generic REST type-create contract.
