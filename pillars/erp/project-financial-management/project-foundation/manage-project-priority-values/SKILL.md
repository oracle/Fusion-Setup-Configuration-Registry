---
skill_id: "erp.project-financial-management.project-foundation.manage-project-priority-values"
name: "Manage Project Priority Values Setup Task Guidance"
description: "Prepares Project Priority native FSM creation, non-key code updates and separate fixed-lookup text/security maintenance through Data Loader, with preservation checks and explicit clear/DFF route limits."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Foundation"
functional_area_code: "ORA_PJF_PROJECT_FOUNDATION_FA"
task_code: "PJF_MANAGE_PROJECT_PRIORITY_VALUES"
task_name: "Manage Project Priority Values"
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
version: "0.11.4"
inputs:
  - "business_request_and_channel_preference"
  - "deployed_dff_metadata_and_complete_child_state_when_requested"
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "requested_operation"
  - "target_bound_parent_snapshot_and_parent_describe_for_lookup_level_changes"
outputs:
  - "channel_decision_and_preparation_mapping"
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "core.runbook"
  - "core.fusion-api.apps-common.lookups"
  - "core.fusion-api.rest-api-client"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/manage-project-priority-values/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/manage-project-priority-values/current/"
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
  - "Prepares local REST plans or provisional native FSM ZIPs without submitting them; owning core skills control approval and execution."
  - "Reads the fixed Project Priority standard lookup and its codes through Apps Common."
  - "Creates an approved absent customer code or updates explicitly requested non-key fields on an existing customer code through native FSM; preserves all unrelated codes and parent metadata."
  - "Prepares customer-code/DFF changes and separate parent Meaning/Description or REST-access proposals; public owners control execution after route qualification and approval."
  - "Persists sanitized planning, approval, verification and token-usage records through the selected project workflow."
required_privileges:
  - "Authenticated target access and lookup maintenance privileges for the selected Apps Common operation."
  - "Explicitly authorized fixed-lookup metadata or security maintenance for the selected parent operation."
---


# Manage Project Priority Values

## Purpose and read order

Define customer priority values under the existing extensible
PJF_PROJECT_PRIORITY_CODE standard lookup. This task never assigns a priority
to a project or computes ranking. Read ora-resource/ora_design_enforcement.md (Project Priority channel contracts) for
channel selection, normalization, execution ownership and saved-state verification.
For DFF intent also read ora-resource/ora_reference_lookups.md (Deployed DFF workflow) before any base creation.

Use the existing task-scoped ora_rule_registry.json and reachable rule sources:
ora_input_validation.md, ora_dependency_readiness.md, ora_defaulting_rules.md,
ora_reference_lookups.md, ora_design_enforcement.md and ora_error_handling.md.
Require schema-version 3.0, exact task identity, ready nodes, complete anchors,
defined actions/outcomes and acyclic reachability. Runtime never repairs rules.
Record actual node outcomes and follow their declared transitions; an unknown
outcome stops. A ready terminal returns a proposal, never submission approval.

## Supported intent

| Request | Behavior |
|---|---|
| Service-default base create | Prefer provisional native FSM for one or many absent customer codes |
| Tag on create/update | Managed standard text; native existing Tag column or sparse REST field |
| Standard update, disabling/reactivation, sequence or date change | Service-default auto/fsm uses native FSM maintenance through Data Loader; preserve every omitted native cell |
| Explicit standard clear | Retain null intent for Description, Tag, dates and DisplaySequence; apply the native customer-code clear contract. Already-empty is no-op; explicit zero remains zero |
| DFF-bearing create | Retain the proposed REST-base/DFF or FSM-base/DFF phases; both base dispatch and DFF execution remain held until the dependent write routes qualify |
| Existing DFF change | Prepare explicit update_dff intent and metadata validation; execution remains held pending its write-route qualification |
| Lookup-level Meaning/Description | Separate update_lookup_type native proposal for the fixed parent; preserve every code and unrequested parent cell |
| Lookup-level REST access | Separate update_lookup_security native proposal from an explicit business choice; preserve text and codes |
| Explicit REST or non-default-language code update | Existing REST preparation remains available; execution remains held pending REST route qualification |
| FSM non-default language or unqualified native clear | Hold the affected request; never silently reroute |
| Translation, key replacement, deletion, Module/configuration-level or project-assignment change | Unsupported |

Non-DFF service-default maintenance now selects the established Core Data Loader
FSM route. Its normal acquisition, Task Hook and approval gates remain mandatory;
there is no blanket Apps Common qualification hold on this native route. Explicit
REST and DFF writes retain their independent qualification hold. Native preparation
does not establish saved-state behavior or authorize submission.

CSV is the native FSM format, not another importer. DFFs never become native
columns. Missing native prerequisites do not trigger REST fallback. All DFFs
must validate before base work; pending DFF intent is retained separately until
verified base creation permits an executable child proposal. Native packages
with DFF intent contain base rows only and cannot establish full configuration.

Code business inputs include operation=create|update|update_dff, channel, delivery,
language and records. Standard managed fields are Meaning, Description,
EnabledFlag, StartDateActive, EndDateActive, DisplaySequence and Tag, selected
by LookupCode. dff uses resolved deployed API names. See owning input rules
for exact shape and constraints. On create, explicit null or empty-string optional
Description, Tag, dates and DisplaySequence mean leave empty; retain their input
presence and original value in mappings. Required fields cannot be empty.
Language defaults to service-default; omit
Accept-Language consistently. An explicit supported resolved language must be
used on all reads/actions/verification and is bound to approval.

Parent requests use operation=update_lookup_type with changes containing Meaning
and/or Description, or operation=update_lookup_security with changes containing
only RestAccessSecured as Anonymous, Authenticated or Secure. They contain no
records, code key or replacement lookup type, and use service-default language.
Module and configuration-level changes are outside this skill's scope. Parent and child effects,
and parent text and security effects, require separate requests and previews.

## Local proposal preparation

Run python3 -B scripts/prepare_priority_request.py --help. This offline helper
validates and maps business inputs; it performs no authentication, reference
reads, approval, upload or submission. Codex executes the assisted rule graph
and public owning workflows. For explicit REST create proposals use --source
alone; explicit REST updates also use --update-snapshot and --environment for
offline current-state reconciliation. For native creation or maintenance
preparation select --schema-from-baseline for the normal native schema source,
or --template for an explicitly selected fresh header-only source; never both.
Provide --source, --baseline, --snapshot, --project-root, --environment, --output
and --allow-provisional-fsm in either mode. Acquire native originals
through Task Level Export and store them under the active project's exports.
Apply the schema-source acquisition contract in ora_reference_lookups.md.
Baseline mode requires a successful populated export owner outcome and preserves
its original ASM; no separate template export is required. Template mode retains
its independent template acquisition and header-only checks. Both require
complete independent snapshot reconciliation. Retain schema_source kind/hash,
release and ASM hash; unused template fields are null. Local preparation never
establishes the owner outcome. Source changes require a new proposal and current
validation/approval; never silently switch mode after an acquisition failure.
Create emits absent identities only. A matching eligible customer identity is
already configured when every supplied field and documented create default matches;
omitted optionals remain untouched. Differing values require explicit update intent.
Retain already_configured_codes and exclude those rows from the package. When the
whole request is already_configured with zip null and no_write_required, return
without starting a Data Loader session. Pending DFF intent cannot be satisfied by
a base-only comparison. Code update requires exact existing customer
identities, preserves parent bytes and merges requested values into current native
rows. Parent-only maintenance changes only allowed requested parent cells and
keeps the child member header-only. No-op rows are excluded; full no-op emits no ZIP. Never use a comparison export
as business transformation input. Scope acceptance never authorizes import.

Pending DFF is never silently serialized or discarded. After verified base,
explicit update_dff requests use scripts/plan_priority_dff.py with genuine
deployed metadata, complete current state and configured origin. That offline
planner validates desired child values and returns only a proposal. Its private
output may contain opaque item links and must stay outside repository artifacts.

For parent-only native preparation use the same native arguments plus
--parent-schema. One --snapshot supplies both parent and complete-code state;
do not pass a second --parent-snapshot. Explicit REST parent preparation instead
uses --source, --parent-snapshot, --parent-schema and --environment and produces
no ZIP. Snapshots contain environment, aware captured_at, parent, complete items
and hasMore=false. Schema evidence contains environment, aware captured_at and
the actual standardLookups describe response under describe. Parent proposals
retain the requested delta, provenance and preservation evidence. For lookup-type
parent updates, explicit Description null uses the qualified parent Description
clear contract in ora_reference_lookups.md: an empty cell in the existing parent
Description column, all other parent cells preserved, and zero child data rows.
Writable nullable parent metadata and the normal Data Loader gates remain required.
An optional value already represented as empty text or null satisfies a
business clear without a write; retain its original native representation.
An unqualified native clear returns a field-specific native_clear_contract_missing
diagnostic and exit code 2, with no ZIP or submission. This is a missing import
contract, not evidence that Fusion prohibits clearing the field.

## Execution ownership

Use the task-owned authenticated preflight in ora-resource/ora_design_enforcement.md (Project Priority channel contracts).
The native route delegates to the established Data Loader owner for creation,
code update and parent maintenance. Explicit REST and DFF routes still require
independent mutation-policy qualification. Preparation never grants approval.
The normal configured-client workflow plus authorized exact business scope,
current references and approval permits dispatch of the actual business action;
Fusion enforces its authorization. No invented standalone role probe, speculative
write, assumed permission from GET/describe, or override of policy-required
prior role evidence is allowed. Known denial stops; denied mutations never retry.

Standard REST work delegates to core.fusion-api.apps-common.lookups through its
documented standard-lookup workflow and the shared REST client. DFF work selects
the shared REST client's public standard Fusion workflow as declared in the DFF
reference. Task-local scripts never import framework Python functions or implement
HTTP/authentication/approval adapters. scripts/submit_approved_request.py remains
a local create-body compatibility preparer; its submit mode stays retired.

Native FSM execution delegates to core.data-loader's persistent interactive-session
workflow with the genuine active project task-context and actual task sequence.
Retain its process handle, captured nativeSources/records, complete Task Hook
evaluation and immutable preview ID. Do not reopen sources for Task Hook, use
detached runners, saved file approvals, internal helpers or another importer.
The public owner's approval workflow controls once-only upload/initiation.

Target, profile, operation, language, fields, references, artifact or baseline
changes invalidate a proposal. Preserve original input, normalized values,
defaults, explicit clear provenance and unrequested preservation. No-op means
no write. Partial/unknown outcomes stop dependent phases and require read-only
reconciliation, never automatic replay, silent route fallback or assumed rollback.

## Verification and completion

Independently read exact saved records, parent and complete collections through
the declared resolvers. Compare every requested/normalized value and preserved
base/audit field, including all prior identities. Explicit sequence clear retains
null intent under the selected route's clear contract, while omission preserves current state; do not conflate null, empty, 0
or N. Date equality is valid; one-sided changes use merged stored state.
Verify DFFs independently through complete child reads and compare unrequested
child/base state. Native export without DFF members is not DFF verification.

For parent changes independently compare the exact fixed parent, its unrequested
controls and all existing code values against the approved baseline. REST-access
changes require disclosure and verification of the requested access effect;
failed readback remains unverified and never triggers an automatic security reset.
Parent label changes may affect source-linked translations; do not promise
unobserved translation preservation or perform separate translation writes.

Record base_state and dff_state separately. Prepared, accepted, verified,
partially configured, failed, unknown and unattempted are distinct. Source review,
local tests, a ZIP, initiation or terminal status alone cannot prove configuration
success. Saved-state failure does not authorize an automatic corrective write.
Retain acquisition/status provenance and distinguish export process, underlying
FSM process, Data Loader request/data-set and Run Book identifiers.

Persist sanitized route/mapping/provenance, node path, fingerprints, outcome,
limitations and safe resume step through project services, with token usage at
the manifest path. Never persist credentials, tokens, ETags, opaque links or raw
protected responses/bodies in this package or project reports. Native maintenance and DFF phases
require controlled saved-state acceptance before production readiness is claimed.

## Error handling and redaction

Apply ora_error_handling.md and the selected public owner's bounded timeout,
diagnostic and recovery workflow. Redact credentials, tokens, private keys,
Authorization headers, raw protected bodies, opaque item links and ETags from
reports. Retain only sanitized facts, fingerprints and evidence references.
Preparation errors stop before side effects. Unknown/partial mutation outcomes
stop dependent work and use read-only reconciliation; never automatically retry
a live mutation or repeat an import. On polling timeout preserve the known
process, last status, elapsed wait and the owning supported next-check action.
