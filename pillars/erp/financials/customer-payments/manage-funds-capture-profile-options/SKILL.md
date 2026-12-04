---
skill_id: "erp.financials.customer-payments.manage-funds-capture-profile-options"
name: "Manage Funds Capture Profile Options Setup Task Guidance"
description: "Reads and maintains Funds Capture profile values through the Apps Common Profile Options REST services."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Customer Payments"
functional_area_code: "ORA_FIN_CUSTOMER_PAYMENTS"
task_code: "IBY_MANAGE_PROFILES:_FUNDS_CAPTURE"
task_name: "Manage Funds Capture Profile Options"
parent_skill_id: "erp.financials.customer-payments"
available_flag: "Y"
version: "0.1.0"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "orchestration"
execution_mode: "hybrid"
owner_team: "ERP financials pillar team"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "fusion_environment_context"
  - "profile_option_request"
  - "execution_options"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "profile_option_result"
  - "setup_export_result"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "core.fusion-api.apps-common.profile-options"
  - "shared.setup-export.task-level-export"
uses_core:
  - "core.fusion-api.apps-common.profile-options"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/customer-payments/manage-funds-capture-profile-options/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/customer-payments/manage-funds-capture-profile-options/current/"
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
  - "Reads profile definitions and configured or effective profile values through Apps Common Profile Options."
  - "May create, update, or delete an explicitly approved configured profile value through the existing core skill."
  - "May export the task's setup data through the shared task export skill."
required_privileges:
  - "FND_APP_MANAGE_ALL_PROFILE_VALUES_PRIV for configured profile-value writes"
---

# Manage Funds Capture Profile Options Setup Task Guidance

## Purpose

Configure the requested profile values for `Manage Funds Capture Profile Options` under Financials / Customer Payments. Reuse `core.fusion-api.apps-common.profile-options` for REST reads and approved configured-value maintenance.

## Source-Backed Task Behavior

- The catalog fixes this task under Financials / Customer Payments; preserve the exact task identity and confirm each requested profile's task membership rather than relying on a name prefix or exported sample.
- The Apps Common Profile Options contract owns individual configured-value create, update and delete; profile definitions and level-capability rows remain read-only in this wrapper. CSV import is not qualified by these REST operations.
- Confirmed scoped-record state selects create versus update for an unrestricted set request. Preserve explicit create-only, update-only, delete and User create-or-update intent; a failed read never establishes absence.
- Configured-value writes require authoritative enabled/updatable evidence for the exact requested level. When the target metadata differs from the reference examples, delegate metadata and advertised capability reads to Core as described in reference lookups. Unresolved evidence blocks the affected write; a shared documentation change is not a prerequisite. Product writes also require release-specific applicability evidence.
- Core owns exact-target approval and the single mutation submission. Verify the same configured scope afterward, retain uncertain results without replay, and redact sensitive values from outputs and persisted evidence.

These rules are implemented in the linked input, lookup, dependency, design and
error resources below, using the Core contract and effective task catalog.

## Usage

Use this skill to read profile definitions, read effective session values, prepare or maintain configured values, or export the task's setup data. Profile-option codes, definitions, and level settings are read-only; create, update, and delete apply to configured values.

## Core Skill Reuse

Load the existing [Apps Common Profile Options skill](../../../../../core/fusion-api/apps-common/profile-options/SKILL.md) and its [profile-options reference](../../../../../core/fusion-api/apps-common/profile-options/references/profile-options.md) before any profile service work. Core is the single owner of the REST contract: service metadata, finders, resource identities, scope keys, request bodies, user GUID resolution, configured-value operations, authentication, privilege preconditions, approval, retries, and safe diagnostics. Use its supplied contract without rediscovering or copying these mechanics into Funds Capture resources.

Supply the exact Funds Capture task context and requested profile code. Configured-value requests also need the applicable level, scope key, and intended value for writes. Determine create versus update from confirmed current state when the request leaves that choice open. Preserve supplied identifiers and values; a prefix or exported sample does not establish profile membership or accepted values.

### Core Guidance Applicability

Apply the full core guidance to this task's individual-value REST route, selecting the sections needed for the request. The following references define when each part is relevant; they do not replace the core contract.

| Core guidance | Use in Manage Funds Capture Profile Options |
|---|---|
| [Purpose and Sources](../../../../../core/fusion-api/apps-common/profile-options/references/profile-options.md#purpose-and-sources) | Distinguish effective-session reads from configured-value maintenance; retain the read-only definition parent. |
| [Read Effective Profile Values](../../../../../core/fusion-api/apps-common/profile-options/references/profile-options.md#1-read-effective-profile-values) | Answer an explicitly requested effective-value question for the authenticated session and exact requested profile. A collection response does not expand the Funds Capture task scope or verify another user's effective value. |
| [Manage Configured Profile Option Values](../../../../../core/fusion-api/apps-common/profile-options/references/profile-options.md#2-manage-configured-profile-option-values) | Read the exact definition and capabilities; delegate service metadata or ProfileNameFinder discovery when the core workflow needs them. |
| [Level-Specific Child Resources](../../../../../core/fusion-api/apps-common/profile-options/references/profile-options.md#level-specific-child-resources) and [Site-Level Read and Update](../../../../../core/fusion-api/apps-common/profile-options/references/profile-options.md#site-level-read-and-update) | Read or maintain the requested configured scope using core's resource keys and Site defaults. |
| [User-Level Read, Create, and Update](../../../../../core/fusion-api/apps-common/profile-options/references/profile-options.md#user-level-read-create-and-update) | Delegate User reads and writes, including GUID resolution and an explicitly requested User create-or-update operation. |
| [Product-Level Values](../../../../../core/fusion-api/apps-common/profile-options/references/profile-options.md#product-level-values) | Delegate Product-scope reads and writes using the exact application identity accepted by core. |
| [Preconditions and Safety](../../../../../core/fusion-api/apps-common/profile-options/references/profile-options.md#preconditions-and-safety) and the [core manifest](../../../../../core/fusion-api/apps-common/profile-options/SKILL.md#preflight-and-error-handling) | Apply core's write eligibility, documented privilege prerequisite, current-value read, single approval workflow, retry restrictions, and diagnostic contract. |

| Requested operation | Owning workflow | Task outcome |
|---|---|---|
| Prepare or set a supplied value; create/update not specified | core.fusion-api.apps-common.profile-options | Read the exact configured scope; select update when the child record exists or create when its absence is confirmed; show the selected operation in the preview |
| read definition | core.fusion-api.apps-common.profile-options | Read the requested definition and level capabilities without requiring a configured scope |
| read configured value | core.fusion-api.apps-common.profile-options | Read the stored assignment for the exact level and scope; report confirmed absence when no assignment exists |
| read effective value | core.fusion-api.apps-common.profile-options | Read the authenticated session's resolved value without requiring a configured level or another user's identity |
| create | core.fusion-api.apps-common.profile-options | Create the explicitly requested missing scoped value using the core child-resource contract |
| update | core.fusion-api.apps-common.profile-options | Update the exact existing scoped value identified by the core contract |
| create-or-update (User) | core.fusion-api.apps-common.profile-options | Use the documented User create-or-update form only when both outcomes are explicitly requested; do not convert a create-only or update-only request into this operation |
| delete | core.fusion-api.apps-common.profile-options | Remove the explicitly approved scoped value; this does not delete or end-date the definition |
| export | shared.setup-export.task-level-export | Export the exact task package |

## Read Order and Local Validation

1. Load Core Profile Options and its reference above. Core owns the reads and configured-value operations used by this assisted workflow.
2. Read [input validation](ora-resource/ora_input_validation.md), [reference lookups](ora-resource/ora_reference_lookups.md), [dependency readiness](ora-resource/ora_dependency_readiness.md), [defaulting rules](ora-resource/ora_defaulting_rules.md), [design enforcement](ora-resource/ora_design_enforcement.md), and [error handling](ora-resource/ora_error_handling.md).
3. Select the unique IBY_MANAGE_PROFILES:_FUNDS_CAPTURE entry in [the compiled registry](ora-resource/ora_rule_registry.json). Require task and node readiness to be `ready`, no blocking reasons, and `start_node` to be FCP.INPUT. Check unique node IDs, all prerequisite and transition targets, source files and anchors, and each source Task Nodes row against its registry entry. Resolve each named lookup to its rule in reference lookups. If a rule, action, resolver or graph reference is missing, inconsistent or unsupported, stop with `catalog_or_metadata_mismatch` before any external call.
4. Begin at FCP.INPUT. For each visited node, require its prerequisites to have passed, evaluate `applies_when`, and apply its source rules using only the declared action and outcomes. Record inapplicable rules as skipped with their stated normal outcome. Follow exactly `transitions[outcome]`; route a validation failure through FCP.ERROR to FCP.FAILED and stop at a terminal. Delegate applicable reads to Core using the declared resolver; graph traversal does not authorize a mutation.
5. Record the current rule-file identities, exact request context, node IDs, sanitized evidence, defaults or changes, skips and outcomes through the declared project services. On resume, revalidate changed rules or request inputs and refresh evidence as required by Core; do not reuse an approval for a changed target or intended effect or replay an uncertain write.
6. At FCP.READY, pass the validated request and collected evidence to Core Profile Options.

The graph validates the requested profile operation for Core handoff. Its ready terminal does not authorize a write or assert that Fusion saved the requested configuration. Export requests use the Task Export workflow directly.

## Profile Workflow

1. Identify the target environment, exact profile code, and requested read or value change. Apply the conditional inputs in input validation; definition and effective-session reads do not need a configured level or scope.
2. Follow the registry using the read order and local validation above. Core supplies applicable reads, scope defaults and identity evidence. The operation-selection node chooses create or update from confirmed scoped state when needed; the User GUID lookup runs only for creation or explicitly requested User create-or-update.
3. Apply the design and handoff gates. Preserve explicit operation restrictions and the supplied value. Core owns write eligibility, privilege preconditions, preview, approval, transport and retries. The privilege source is recorded in [design enforcement](ora-resource/ora_design_enforcement.md#privilege-requirement-source).
4. For a read, return the requested observation. For preparation only, return the selected operation, current state, proposed change and any unresolved requirements, then stop before mutation. For an execution request, invoke Core's existing approval and write workflow with that evidence using the [Core write handoff](#core-write-handoff); a changed target, operation or intended effect requires a refreshed preview and approval.
5. After a write, ask Core to read the same configured scope and verify the intended stored value or, for delete, the exact assignment's absence. Report effective-session observations separately. If verification fails, retain the write outcome and report verification as unresolved; do not replay the write.
6. Consume Core's execution_result, diagnostics and audit_summary. Return the exact task, requested operation, outcome, applicable current or verified state, and actionable diagnostics as profile_option_result. Apply Core's redaction rules to credentials, authorization headers and sensitive profile values before reporting or persisting evidence through the declared project services.

## Core Write Handoff

For POST, PATCH and DELETE, select the existing Core client's explicit-token
mode so an authentication failure cannot replay the mutation. Complete Core
authentication and current-state preflight before the exact write preview and
approval. Then invoke the existing
[fusion_rest_client.main](../../../../../core/fusion-api/rest-api-client/scripts/fusion_rest_client.py)
in process, supplying the Core-issued token to its existing `--access-token`
argument only in memory. Do not interpolate the token into a shell command,
launch it in a child process argument, print it, or persist it in evidence.

The client's cache-managed mode may refresh and retry GET or HEAD once after
a 401/403. POST, PATCH and DELETE failures propagate without replay. The
[explicit-token mode](../../../../../core/fusion-api/rest-api-client/scripts/rest_client_common.py)
propagates authentication failures without refresh or retry. Require this mode
for each configured value mutation, including User upsert. If it cannot be
selected, stop before submission. A failed mutation returns through Core
diagnostics; any later attempt requires a configured-state read, refreshed
preflight and the applicable approval. Preparation and read-only requests do
not require a mutation token.

## Applicability and Qualification

This is an individual configured-value Core REST workflow. Catalog CSV
export/import support does not qualify a CSV import adapter. Use shared export
for the exact task; do not send these requests through a guessed Data Loader
business object. Student Management is a catalog cross-listing, not a second
implementation or an expansion of the Financials task scope.

Read and preparation operations can proceed with valid evidence. Configured
writes require Core to resolve authoritative requested-level capability evidence
using applicable service metadata. A difference from the reference example does
not require editing shared files. Product writes additionally require explicit
applicability confirmation: public UI guidance deprecates Product level while
the internal service advertises write operations. See the task design rules.
Neither a ready graph nor advertised CRUD proves live
qualification. No live write is claimed by this package.

Keep sensitive values in the approved Core execution channel. Wallet passwords,
wallet locations and engine endpoints can be sensitive; redact them from
previews, logs and durable artifacts. Identify the exact proposed effect with a
nonsecret reference where the value cannot safely be displayed. Do not infer
valid values from an export, a blank validator, or a profile-name prefix.

## Task Export

For an export request, invoke [Task-Level Setup Export](../../../../../shared/setup-export/task-level-export/SKILL.md) with the target environment, offering Financials, functional area Customer Payments, and task IBY_MANAGE_PROFILES:_FUNDS_CAPTURE. Return the resulting task export through that skill's artifact and diagnostic contract.

## Implementation Notes

Use the parent functional-area skill `erp.financials.customer-payments` for sequencing and scope decisions. The manifest declares inputs, outputs and artifact locations. Record durable results and token usage through the declared project services. Required reviewers are the Funds Capture Pillar Lead or SME and an FSCR A-Team/core reviewer.
