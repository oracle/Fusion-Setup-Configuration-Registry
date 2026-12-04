---
skill_id: "erp.financials.collections.manage-collections-strategies"
name: "Manage Collections Strategies Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Collections Strategies under the Collections functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Collections"
functional_area_code: "FIN_COLLECTIONS_DEPLOYED"
task_code: "ORA_IEX_MANAGE_COLLECTIONS_STRATEGIES"
task_name: "Manage Collections Strategies"
parent_skill_id: "erp.financials.collections"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "erp.financials.collections"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/collections/manage-collections-strategies/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/collections/manage-collections-strategies/current/"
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
    - "26.10 deliverable; target release compatibility requires qualification"
side_effects: []
required_privileges: []
---

# Manage Collections Strategies Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Collections Strategies` under `Collections`.

## Source-Backed Task Behavior

- Before preparing selected task links or ordinary transaction-type segments, read
the value-specific export binding contract in `ora-resource/ora_reference_lookups.md`.
Provide current native prerequisite sources through the selected workflow and
bind them under `resolvedScope.strategyReferenceVerification`. The local adapter
checks their bytes, task/environment/release identity, declared coverage and exact
selected identities. A source-code resolver, a `satisfied` flag or a successful
unrelated import is not a substitute. Missing, ambiguous, ineligible, wrong-set,
stale and unavailable evidence stop the affected candidate. Group-only requests
do not acquire unnecessary master-reference requirements.

- Apply the group LOV rules in `ora-resource/ora_input_validation.md`; conditional
categories need same-target feature evidence. These are authored domain controls,
not claims that the native FSM scalar setter implements the same validation.

## Setup Task Skill Contract

- task_code: `ORA_IEX_MANAGE_COLLECTIONS_STRATEGIES`
- task_name: `Manage Collections Strategies`
- parent_skill_id: `erp.financials.collections`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Collections`
- functional_area_code: `FIN_COLLECTIONS_DEPLOYED`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Collections Strategies` under `Collections`.

## Setup Task Metadata

- Task name: `Manage Collections Strategies`
- Task code: `ORA_IEX_MANAGE_COLLECTIONS_STRATEGIES`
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

- Offering: `Financials`
- Functional area / Setup Object: `Collections`
- Setup task name: `Manage Collections Strategies`
- Setup task code: `ORA_IEX_MANAGE_COLLECTIONS_STRATEGIES`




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

Use the parent functional-area skill `erp.financials.collections` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Aggregate boundary and representation

Treat strategy groups, their templates, translations, selected transaction
segments and ordered links to existing reusable strategy tasks as one nested
business design. Object-filter rows are preservation context; this skill does
not author filter SQL or reusable task definitions. Keep this treatment distinct
from a dunning plan.

Read the task's `ora-resource/ora_input_validation.md`,
`ora_reference_lookups.md`, `ora_dependency_readiness.md`,
`ora_defaulting_rules.md`, `ora_design_enforcement.md` and
`ora_error_handling.md`. Compile/validate the rule registry through the native
resource-authoring workflow before consuming its task graph. Catalog flags
establish routing, not target enablement, privileges or successful execution.

The task-local `e2e-adapter.json` and `scripts/fsm_task_adapter.py` implement
offline package normalization, validation, deterministic construction and
reconciliation. `scripts/collections_strategy_model.py` checks aggregate
relationships and derives source-owned transport context. These helpers do not
authenticate or submit imports. The active Run Book and selected Data Loader
remain authoritative for execution and approval.

## Identity, scope and changes

When a request includes this task and another in-scope FSM task, identify both
task scopes and ask one bounded question confirming separate task workflows or
the user's selected scope before preparing the Strategies design or candidate.
For example, ask whether to handle the two tasks as separately reviewed
workflows and start with Manage Collections Strategies. Listing the other task
owner or requesting missing field values alone does not complete this scope
clarification. Route the other task through its own owner after scope is
confirmed; never execute it through the Strategies adapter.

Respect explicit task exclusions in a scoped document. Do not ask to add an
explicitly excluded task, or confuse several records within Strategies with
several FSM tasks. Keep bulk/mixed record preflight under the selected task.

Use explicit create or same-identity update intent; never silently convert a
duplicate create or absent update into upsert. Group identity is level/name;
template matching is level/name with explicit group ownership. Child identity
includes its complete parent context. Work-item order is part of the matching
key: a different task/order/segment does not replace an omitted old link.

Every selected child must have exactly one explicitly reviewed parent row in
the candidate aggregate. An unchanged parent is an explicit preservation
update. Preserve its fresh baseline values. Do not insert hidden parent rows
or change parent ownership to make an import fit.

Translations are scoped by template and language, with an additional global
language/translated-name collision guard reflecting the import helper's
alternate key. This implementation does not expose translated-name updates
until their export-language/base-name effect is qualified. Other same-identity
translation values remain subject to source-backed field contracts.

Transaction-type segments require exact transaction name and set context.
The regular segment display alias derives from that transaction name; the
other-transactions alias is source-derived blank. `ORA_ALL_OTHERS` must be an
explicit business choice. No BU, set, locale, segment discriminator, score,
timing, target ID or business default is inferred from an example.

## Preservation and validation

Retain every canonical CSV header in its exact order. A blank writable value
is explicit null; it is not omission. On update, carry forward every omitted
writable value from the fresh exact-task baseline and preserve unrelated rows.
Service-read-only audit columns remain blank in candidates and are owned by
the entity history mechanism. Reject customer attempts to set audit or derived
technical fields.

Resolve reusable tasks before parent/child generation. Native import hooks
resolve task names, set codes and transaction name/set references; optional
public preflight is separate. Do not fabricate IDs or promise a native
missing-reference error: reviewed hooks may retain unresolved values or use
sentinels. Any application-validation override must follow the selected core;
it cannot grant an unsupported operation.

### Reusable Strategy Tasks: conditional prerequisite handoff

The owning setup is **Manage Collections Strategy Tasks**,
`ORA_IEX_MANAGE_COLLECTIONS_STRATEGY_TASKS`, implemented by skill
`erp.financials.collections.manage-collections-strategy-tasks`. This is a
conditional setup dependency when ordered work-item links are requested, not
an unconditional requirement to create another record or install that skill
for group-only work. Reuse an exact valid existing task, including seeded
tasks; it need not have been created by FSCR. Do not create reusable task
definitions or alter their timing, conditions or escalation in a Strategies
package.

Use `resolve_strategy_task` and the dependency resource to distinguish a
verified match, confirmed absence, ambiguity and unavailable evidence. A task
name missing from the Strategies export alone does not establish absence:
that export can show only tasks already referenced by strategies. If evidence
is incomplete, obtain it through the selected workflow or report that exact
gap. Never turn a failed or unauthorized read into a missing-task decision.

For a confirmed missing task, stop preparation of the affected strategy
candidate and return a prerequisite handoff to the owning project/Run Book
workflow. Preserve the original normalized request, environment, parent
identities, task names, order, values and unresolved choices through the
existing project services, subject to the active core's retention policy.
For memory-only sessions, retain protected state only in the live process;
do not persist source records, mappings, previews or approval envelopes.

Explain the missing task and ask whether to prepare its creation unless the
current request already explicitly authorizes that exact prerequisite and its
values. Keep existing authority; do not ask the user to repeat it. A strategy
approval alone does not authorize creating its reusable task. Names alone are
not complete creation input: the owning skill must clarify its required
business values without inventing defaults.

The project workflow must resolve the exact owner skill/task identity from
the selected available skill catalog and check release compatibility before
delegation. If absent, disabled, ambiguous or incompatible, report a blocked
handoff and its owner. Do not copy a skill from another branch, add an
unavailable skill to an executable route, or substitute direct REST, UI or
database writes. Merely naming the owner here is not proof it is installed.

The owning Strategy Tasks workflow retains its own business-design
confirmation, candidate-specific execution approval, Run Book/task binding,
single submission, outcome checks, fresh saved-state verification and
cleanup/retention decisions. Apply its active approval contract; permission
to prepare a prerequisite is not execution approval. Never transfer a
Strategies approval, candidate or session into that workflow, or combine task
definitions with a Strategies import.

After the owning workflow reports terminal success and fresh same-target
read-back of every exact requested task and applicable validity, the project
workflow may resume the original Strategies request. Refresh affected
reference and parent/duplicate evidence, preserve requested order and omitted
values, and re-normalize/revalidate the parent design. Its own design and
exact-candidate execution gates still apply; no stale approval is replayed.
Do not ask for unchanged business input again. Declined creation, failure,
partial persistence or unknown outcome leaves the parent blocked at its
recorded recovery stage; resumption never retries a prerequisite write.

This task declares the dependency and its safe handoff boundary. Cross-task
sequencing, durable continuation and writes remain owned by the project,
Run Book and selected Core workflows, not the task rule registry.

Preflight the entire bulk/mixed request before submission, including exact
identity, conflicts, dates, integral ordered positions, parent relationships
and preservation. Atomic preflight is not transactional rollback. Scores and
timing require the requested business meaning; no unproven numeric range or
reusable-task timing operation is added. Declared string precision is recorded
in resources; byte/Unicode acceptance and application limits require product
validation rather than a guessed boundary.

## Saved state, progression and lifecycle

Use the active core's separate design confirmation and execution preview /
approval protocol for one immutable candidate. Submit once. Establish actual
terminal processing outcome and warnings; initiation alone is not success.
Obtain a fresh same-task export and reconcile all selected group/template,
translation, ordered task and segment references, omitted values and unrelated
rows. An unavailable fresh read-back prevents a verified success claim.

Disable/end-date is a group/template field update, subject to the selected
business design. Physical deletion, reassignment, strategy-instance cleanup
and operational execution are outside this setup adapter. Verify strategy
progression/escalation separately through a supported operational workflow and
an isolated approved customer/account. No setup import establishes that result.
After a failed or unknown outcome, read actual persisted state before proposing
a fresh design and approval; never retry a write automatically.

## Required Collections consumer boundary

The Collections parent supplies the task-bound consumer helpers in
`../scripts/consumer_security.py` and `../scripts/consumer_security_support/`.
Ship/install that declared parent dependency with this task; missing or linked
helpers stop the workflow. This is consumer policy, not an authentication,
transport, package-processing or approval service.

For the selected existing project, use `scripts/guarded_fsm_adapter.py
--project-id <project_id> -- <normal offline adapter arguments>` for manifest,
normalize, build, validate, determinism, rollback and reconcile. The underlying
`fsm_task_adapter.py` remains the unchanged business/package implementation,
not the workflow entry point. Explicit source files may be external but must be
canonical single-link regular files. Outputs stay in fresh pinned directories
under that project's artifacts/exports; retain the returned guarded artifact
paths. Unsupported safe-directory platforms stop without fallback.

After the normal router/Run Book selection and approvals, use
`scripts/guarded_task_export.py --task-code ORA_IEX_MANAGE_COLLECTIONS_STRATEGIES --project-id <project_id>
--expected-username <selected-account> <normal Shared export arguments>` and
`scripts/guarded_data_loader.py --task-code ORA_IEX_MANAGE_COLLECTIONS_STRATEGIES --project-id <project_id>
--expected-username <selected-account> <native-command> -- <native arguments>`.
The native commands are validate_data_load_file, upload_and_initiate and
get_data_load_info. No tokens are accepted on the CLI. Every in-memory token,
including refreshes, must resolve through the public Core identity boundary to
the selected account before protected business calls. Native preflight and
Task Hook approval still bind the exact artifact, task, actor and target.
Do not call the unrestricted exporter/loader as a fallback.

These guards do not enable a blocked operation, qualify unresolved fields or
dependencies, bypass native validation, add a retry or authorize an import.
Core retains the token cache: effective-user cache binding remains a separate,
open dependency qualification. No global Core cache guarantee is inferred.
