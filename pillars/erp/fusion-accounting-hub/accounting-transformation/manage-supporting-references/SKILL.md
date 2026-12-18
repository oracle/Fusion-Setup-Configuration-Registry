---
skill_id: "erp.fusion-accounting-hub.accounting-transformation.manage-supporting-references"
name: "Manage Supporting References Setup Task Guidance"
description: "Resolve, validate, and prepare Supporting References and source assignments through live REST lookups and the approved core Data Loader workflow."
layer: "pillar"
pillar: "ERP"
offering: "Fusion Accounting Hub"
functional_area: "Accounting Transformation"
functional_area_code: "ORA_FIN_ACCOUNT_TRANSFORM"
task_code: "XLA_MANAGE_SUPPORTING_REFERENCE"
task_name: "Manage Supporting References"
parent_skill_id: "erp.fusion-accounting-hub.accounting-transformation"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "REST"
businessObject: "accountingSupportingReferences"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "import"
execution_mode: "hybrid"
owner_team: "ERP fusion accounting hub pillar team"
version: "0.1.12"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "requested_operation"
  - "supporting_reference_definition"
  - "supporting_reference_assignment_intent"
  - "target_fusion_environment"
  - "data_loader_request_id_or_ucm_content_id"
  - "execution_approval"
  - "dimension_update_request"
  - "balance_definition_capacity_evidence"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "supporting_reference_identity_matches"
  - "selected_supporting_reference_evidence"
  - "supporting_reference_naming_result"
  - "supporting_reference_delete_readiness"
  - "supporting_reference_creation_result"
  - "dimension_update_result"
  - "rest_state_comparison"
  - "captured_load_validation_result"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "core.data-loader"
uses_core:
  - "core.auth.fusion-oauth-authentication"
  - "core.fusion-api.rest-api-client"
  - "core.data-loader"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/fusion-accounting-hub/accounting-transformation/manage-supporting-references/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/fusion-accounting-hub/accounting-transformation/manage-supporting-references/current/"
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
  - "Reads live Fusion REST and Data Loader metadata."
  - "Creates, updates, or deletes supporting references and source assignments only through core.data-loader approval and execution."
required_privileges:
  - "Read access to the selected REST resources and Data Loader business object."
  - "Operation-specific Fusion setup privileges for approved mutations."
---
# Manage Supporting References

## Purpose and route

Use this task for browsing, selecting, creating, updating, deleting, and verifying
Supporting References and their source assignments. The REST resource and Data
Loader business object are `accountingSupportingReferences`; its child is
`supportingReferenceSources`. All Fusion writes belong to `core.data-loader`.
Do not call REST writes directly or build a task-local loader.

Supporting-reference identity expresses a reusable business purpose across
applications. Derive omitted names/codes from that purpose, excluding application
names, event-class labels and source-system prefixes. Application/event context
belongs to source-assignment eligibility, not reference ownership or identity.
Eligible sources from different applications may share the same reference; retain
the one-source-per-parent/application/event-class rule.

The catalog's CSV export/import flags describe available catalog capabilities.
This task uses REST lookups and the registered core Data Loader workflow.
A failed REST or loader operation must stop at its declared error gate.

## Core Data Loader artifact contract for 26D

Use the installed `core.data-loader` file-based preflight and approval workflow.
Read `core/data-loader/SKILL.md`, `core/data-loader/task-hook/SKILL.md`, and
`core/data-loader/references/task-rule-registry-execution.md` before loading.

Core must first finish source conversion, mapping and validation, persist the
final immutable upload archive and its preflight envelope, and verify
`taskRouted: true`, `mappingComplete: true` and the matching archive SHA-256.
Then invoke Task Hook's `data-load` with the selected task context, exact task
name and positive sequence. Evaluate its returned graph against records read
from that exact prepared archive, using verified live field and key mappings.
Compare every action, identity, value, omission and parent/child relationship
with the validated request; proposed rows alone are not artifact evidence.

Return ordered `ruleResults` through `build-data-load-preview`, with
`finalData.archiveSha256` identifying the inspected archive. Display core's
official preview and follow its contextual approval policy, including only its
explicit same-request exceptions. After approval, use Task Hook's
`approve-data-load-preview` and `verify-approved-data-load-archive`; persist the
returned `taskValidationEnvelope` unchanged. Submit using the retained preflight
and verified task envelope through core's `--approved-preflight-envelope`,
`--task-validation-envelope` and `--approve-upload` interface.

Keep archives and internal preflight/preview/approval artifacts in the selected
project's permitted directories under core's storage and redaction rules.
Never handcraft or modify an envelope or perform task-local submission.
A changed source, mapping, target, task context or archive invalidates the
pending validation/approval and requires fresh preflight and Task Hook checks.
After approval, submit the retained exact archive without reopening original
sources, regenerating payloads or repeating live validation. Retain confirmed
request receipts and follow core's recovery and transient-artifact cleanup rules.

## Runtime workflow and preflight

Apply diagnostic redaction throughout this workflow as required by the owning
[error-handling contract](ora-resource/ora_error_handling.md); retain only the
sanitized evidence permitted by that contract.

1. Read the task-node execution guide at
   `core/data-loader/references/task-rule-registry-execution.md`,
   this manifest, the compiled registry, and a current ready execution plan.
   Apply only operation-relevant rules from the six resources below.
2. Classify browse, exact get, create, parent update, source add, source-origin
   update, explicit source replacement/removal, or parent delete. Resolve the
   target from `core/auth/fusionEnv.properties` through core authentication.
   Use the core REST client for declared GETs with `REST-Framework-Version: 9`.
   For a new parent, omitted name/code fields are pending derivation, not missing
   user inputs. Resolve them through `resolve_supporting_reference_create_naming`
   after applicable source context and limits are known, before final identity
   validation or loader population. Preserve explicit fields; disclose generated
   values and their provenance in core's protected preflight/preview artifacts without an extra
   naming confirmation. See the Create Naming Procedure in the defaulting rules.
3. Inspect current describe contracts, resolve exact identities and required
   source candidates, and read affected existing state. A bounded browse is
   valid; absence, uniqueness, capacity and full-child comparisons require
   complete relevant pagination and authorized visibility.
   Before constructing any balance-enabled insertion payload or populating a
   loader artifact, run `verify_supporting_reference_capacity` for the entire
   proposed batch. If capacity would be exceeded or cannot be proved, report
   the counts and blocker upfront and stop that insertion preparation.
   Before preparing a parent DELETE, run
   `verify_supporting_reference_delete_readiness`: block when the current
   `DimensionFlag` is true, or when any JERS line references the exact supporting
   reference code/type. An unavailable or incomplete JERS check also blocks
   deletion. Do not disable dimension or remove JERS assignments automatically.
4. For a mutation/sample, read the current `core/data-loader/SKILL.md`.
   Pass offering Fusion Accounting Hub, functional area Accounting Transformation,
   task Manage Supporting References, task code `XLA_MANAGE_SUPPORTING_REFERENCE`,
   and BO `accountingSupportingReferences`. Obtain its live editable sample,
   attribute-details and key-fields workbooks together. Never author a guessed
   DAT layout from REST metadata alone.
5. Prepare only the requested parent/child delta using the live loader mappings.
   Preserve omitted fields and unrelated children; omission is never removal.
   Use explicit `RestAction` per supported operation. An empty child list does
   not authorize clearing assignments. For a new parent, use registered parent
   linkage only; if combined parent/child creation cannot be proved, stage parent
   creation and later source creation after verified parent success.
6. After core prepares and retains the immutable final ZIP/preflight, invoke
   Task Hook data-load and validate the exact archive records using current
   mappings and this task's business rules. Reconcile all actions, identities,
   parent/child links, values, defaults and null/omission semantics with intent.
   Return ordered ruleResults and finalData.archiveSha256 through
   build-data-load-preview. Unsupported layout, linkage or ordering blocks.
7. Display core's official preview and follow its contextual approval contract.
   Then obtain Task Hook approval and verified archive envelope, persist that
   returned envelope unchanged and submit through core's approved preflight.
   Submit the retained exact archive; do not regenerate or revalidate it after
   approval. Changed source, mapping, target, task context or archive requires
   fresh preflight, Task Hook validation and approval.
8. After accepted initiation, return core's complete report and Request ID
   immediately. Do not poll or claim semantic success in that request.
9. On a later explicit status/verification request, first obtain core's matching
   terminal-success receipt for the exact artifact, target, BO and operation.
   Then GET the exact parent and complete affected child scope; compare requested
   changes and unchanged fields. Failed, partial or uncertain loads require
   reconciliation, not automatic replay or compensation.

## REST and loader boundary

| Component | REST contract | Loader distinction |
|---|---|---|
| Parent | Collection GET/POST; item GET/PATCH/DELETE. SupportingReferenceId is server-generated/read-only. | Registered root is accountingSupportingReferences. SupportingReferenceId has user-key alternatives BalancingFlag and SupportingReferenceCode. Never invent an ID. |
| Parent fields | SupportingReferenceCode, BalancingFlag and SupportingReferenceTypeCode are create-only. SupportingReferenceName, SupportingReferenceDescription, EnabledFlag and DimensionFlag are updateable subject to business guards. | Name/Description are accepted business aliases mapped to the REST names; emit the canonical registered field names. |
| Source child | Collection GET/POST; item GET/PATCH/DELETE. ApplicationId, EventClassCode, SourceApplicationId, SourceCode and SourceTypeCode are create-only. Only SourceOriginCode is mutable. | Child discriminator supportingReferenceSources. customSupRefSourceAssignment is a loader surrogate with the five-field source user key; it is not an exposed REST body attribute. |
| Parent linkage | Use returned parent/child self or canonical links, including REST v9 @context.links. Child navigation keys are opaque. | Child SupportingReferenceId is the parent surrogate; BalancingFlag and SupportingReferenceCode are parent user-key alternatives. These linkage columns are not child REST body fields. |
| Booleans | BalancingFlag, EnabledFlag and DimensionFlag are JSON booleans, with nullable DimensionFlag. | Verify the current loader's textual Boolean and null/omission encodings; template String metadata does not change the REST type. |
| Unexposed fields | EntityCode, AmbContextCode, YearEndCarryForwardCode, DisplayOrder, DimensionValueSetCode, UpdatedInEssbase, SuppRefOrder and audit/version fields are not exposed parent/child business inputs. | Do not send unexposed fields or manufacture surrogate values. Required unsupported business changes block. |

A source replacement changes create-only identity: it is an explicit removal
plus insertion, never a child identity PATCH. Preview both effects. Require
proven loader ordering/atomicity or stage separately approved operations with
verification between them; disclose the possible temporary assignment gap.
No automatic delete/recreate, rollback, or cleanup follows a failed change.

For an explicitly requested source replacement, resolve one exact existing
assignment under an exactly resolved customer or seeded parent and validate the replacement source
before preparing deletion. Keep the parent, application and event class fixed;
preserve all unrelated assignments and parent fields. An identical assignment
is a no-op. Use the normal core Data Loader validation, preview, approval and
staging workflow.

For parent rename, explicit DimensionFlag disable/clear, parent deletion,
standalone source removal and paired replacement, do not require proof of
publication status, cube/provisioning state, journal/balance usage or canDelete.
These lifecycle checks are delegated to Fusion's validation of the approved
operation. Parent deletion additionally requires the dimension/JERS readiness
check above; its missing or incomplete evidence blocks preparation and preview.
Other missing lifecycle metadata does not substitute for or expand that guard.
Do not claim that the reference is unpublished, unused or safe to deprovision.
Require exact current identity, operation-specific ownership, explicit change/removal
intent, supported field/action and loader mapping, preserved unrelated state,
and core's normal approval before mutation. Honor actual Fusion rejections and
report them without automatic retry, dependency cleanup or another execution route.

## Seeded reference maintenance

A seeded parent (`SupportingReferenceTypeCode=S`) permits eligible source
additions, explicit dimension changes, and custom source-assignment removal
through the normal core workflow. Do not reject those operations solely because
the parent is seeded. Keep seeded parent deletion prohibited; other seeded header
edits are outside these exceptions. Resolve exact child identity and explicit
removal intent, preserve unrelated state, and honor Fusion's rejection without
retry or a different route. Parent-delete dimension/JERS guards do not apply to
source removal or an explicitly requested dimension change.

## Source selection and identity

Use `accountingSourcesLOV` as the formula assignment eligibility authority.
A complete, unique eligible tuple that passes the task's required validations
is sufficient without a second `accountingFormulas` lookup. Use
`inspect_formula_definition` for requested metadata or diagnosis of missing or
conflicting source evidence. If that supplemental lookup is unavailable, empty,
ambiguous or partial, report the metadata limitation and continue only when the
finder independently proves every required assignment value and constraint.
Do not report the metadata request as successfully verified. A confirmed
identity or datatype disagreement still blocks selection; never overwrite the
source tuple with catalog values. Catalog presence or `Status=Active` cannot
replace an absent or ineligible finder candidate. The definition service exposes
neither formula level nor `EnabledFlag`; do not invent either.

`accountingSourcesLOV` with `findSupportingReferenceSources` is the primary
eligibility resolver. Preserve returned ApplicationId, EventClassCode,
SourceApplicationId, SourceCode, SourceTypeCode and nullable SourceOriginCode.
Resolve application and event names through their own LOVs. Do not infer source
type from application IDs or copy Account Rules/JLR formula policies. The generic
`accountingSetupSources` resource is supplementary source detail, not a substitute
for the supporting-reference finder.

For a JERS request, select identity only by code, name or description in that
priority order, using the lookup contract. A tie requires user selection.
No match routes to this task's approved creation workflow; verify the exact new
reference and requested sources before returning its code/type to JERS.
Map REST SupportingReferenceName/SupportingReferenceDescription to the business
Name/Description aliases only at that handoff. Structural eligibility can block
a selected identity but must not silently select another one.

A balance-enabled reference defaults DimensionFlag to false on create when
omitted; preserve an explicit supported dimension value. Changing an existing
dimension requires a separate explicit approved update;
if it fails, preserve and disclose the actual state before the independently
approved JERS workflow continues. JERS assignment counts, links and writes
are owned by the JERS skill and follow that skill's declared execution route.

## Resource read order

1. [Input validation](ora-resource/ora_input_validation.md)
2. [Reference lookups](ora-resource/ora_reference_lookups.md)
3. [Dependency readiness](ora-resource/ora_dependency_readiness.md)
4. [Defaults](ora-resource/ora_defaulting_rules.md)
5. [Design enforcement](ora-resource/ora_design_enforcement.md)
6. [Error handling](ora-resource/ora_error_handling.md)

Preserve project artifact/version/run conventions and token-usage tracking.
Store sanitized receipts only; no credentials, raw customer rows or opaque
navigation keys in reusable guidance or durable task-node records.

## Evidence and verification limits

Refresh target-specific REST and Data Loader metadata before preparation.
Contract or registration availability does not establish successful mutation
or permission to delete. For JERS usage checks, confirm exact code/type pairs
in assignment rows and complete the filtered scope before a negative decision;
expanded children can still be paginated. An empty unscoped source LOV does
not prove source absence: use the scoped supporting-reference source finder.
Keep validation dates, timings, sample identities and execution results in the
owning project's run records, rather than in reusable skill instructions.

Balance-enabled Supporting References have 30 total slots: 5 reserved for seeded
references and 25 for customer-created references. Count existing seeded and
customer definitions separately, including disabled definitions. Never count
seeded definitions against the 25 customer slots or borrow unused seeded slots.
Before preparing an insertion payload, verify the complete current target count
and the entire proposed batch through the capacity resolver. Report a projected
breach to the user with existing seeded/customer counts, requested new customer
count, projected total and remaining customer capacity; do not create the payload.
Unknown ownership or incomplete visibility blocks capacity proof. Existing-parent
updates and source assignments consume no additional definition slot.
One-source-per-event-class remains enforced.

The implementation follows the shared live REST lookup and core Data Loader
approval conventions used by Account Rules, Journal Line Rules and Accounting
Attributes. Account Rules also provides Mapping Sets REST reference guidance.

## Maintainer checks

Recompile the registry and build its execution plan with the repository's
developer authoring tools after any resource change. These are authoring checks,
not prerequisites for a deployed skill to invoke developer tooling. Runtime
uses the shipped registry through the core Data Loader Task Hook.

Validate the native FSCR manifest schema and source/registry consistency.
Compiler readiness proves a complete rule graph, not permission or live
business-operation success.
