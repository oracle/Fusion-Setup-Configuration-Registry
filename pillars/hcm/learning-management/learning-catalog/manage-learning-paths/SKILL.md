---
skill_id: "hcm.learning-management.learning-catalog.manage-learning-paths"
name: "Manage Learning Paths Setup Task Guidance"
description: "Create, update and verify Learning Paths from direct requests or spreadsheets, including existing Course, Self-Paced and Event activities and optional Private Person and User Group audiences through Core Data Loader."
layer: "pillar"
pillar: "HCM"
offering: "Learning Management"
functional_area: "Learning Catalog"
functional_area_code: "ORA_LEARNING_CATALOG"
task_code: "CUSTOM_LEARNING_PATHS"
task_name: "Manage Learning Paths"
parent_skill_id: "hcm.learning-management.learning-catalog"
available_flag: "Y"
export_import_supported_flag: "N"
csv_export_import_supported_flag: "N"
dataloader_import_mode: "REST"
businessObjects:
  - "learningPaths"
  - "learningItemAudiences"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "orchestration"
execution_mode: "hybrid"
owner_team: "HCM learning management pillar team"
version: "1.8.5"
inputs:
  - "evaluation_questionnaire_selection_and_feedback_settings"
  - "audience_intent"
  - "operation_scope"
  - "preflight_evidence"
  - "live_loader_captured_records"
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "requested_operation"
  - "target_environment"
  - "learning_path_definition"
  - "duplicate_title_decision_when_matches_exist"
  - "section_activity_and_dependency_plan"
  - "current_state_evidence"
  - "execution_intent"
  - "approval"
outputs:
  - "verified_person_and_user_group_audience_associations"
  - "receipt_bound_workflow_checkpoint"
  - "learning_path_indexing_and_specialist_search_result"
  - "qualified_learning_path_evaluation_and_verified_feedback"
  - "verified_user_group_audience_associations"
  - "request_bound_duplicate_title_evidence"
  - "activation_loader_row"
  - "editable_learning_path_selection_workbook"
  - "resolved_existing_activity_items"
  - "source_backed_readiness"
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "dependency_readiness"
  - "change_preview"
  - "execution_authorization"
  - "execution_result"
  - "post_action_verification"
  - "verified_item_navigation_link"
  - "verified_bulk_items_page_link"
  - "verified_item_self_enrollment_link"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.baseline-assessment.topology-manager.environment-info"
  - "core.fusion-api.ess-job-submitter"
  - "hcm.learning-management.learning-catalog.manage-catalog-administration-profiles"
  - "core.fusion-api.apps-common.profile-options"
  - "core.data-loader"
  - "core.fusion-api.rest-api-client"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.fusion-api.apps-common.lookups"
  - "core.fusion-api.apps-common.value-sets"
  - "core.fusion-api.apps-common.descriptive-flexfields"
  - "hcm.hcm-security.hcm-security-profile"
uses_core:
  - "core.data-loader"
  - "core.fusion-api.ess-job-submitter"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/learning-management/learning-catalog/manage-learning-paths/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/learning-management/learning-catalog/manage-learning-paths/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
oracle_supplied_guidance_files:
  - purpose: "Input contract and verification rules"
    location: "ora-resource/ora_input_validation.md"
  - purpose: "Dependency readiness"
    location: "ora-resource/ora_dependency_readiness.md"
  - purpose: "Read-only lookup contracts"
    location: "ora-resource/ora_reference_lookups.md"
  - purpose: "Safe default behavior"
    location: "ora-resource/ora_defaulting_rules.md"
  - purpose: "Mandatory design gates"
    location: "ora-resource/ora_design_enforcement.md"
  - purpose: "Approval, error, and recovery gates"
    location: "ora-resource/ora_error_handling.md"
oracle_supplied_guidance_status: "task behavior contract and target-Describe aligned with request-scoped activity eligibility gates"
applicability:
  industries:
    - "All"
  countries:
    - "All"
  fusion_releases:
    - "26.10 or newer"
side_effects:
  - "After verified setup and exact conditional ESS consent, may submit one global fa-hcm-learningitem ingest through Core ESS and monitor its result; no automatic retries."
  - "Optional Person and User Group audience mutations must use core.data-loader with verified registration; direct audience REST writes are disabled."
  - "After live registration validation, an exact preview, applicable activity resolution, and fresh explicit approval, may create or update a learning path through core.data-loader."
  - "Section deletion uses core.data-loader only; REST is read-only for section-deletion validation and verification."
required_privileges:
  - "ESS submission access for an approved indexing follow-up; permission is assessed through the declared Core ESS route and enforced by Fusion."
  - "For audience additions, learningItemAudiences create access assessed or verified under the declared audience-access policy, plus exact Learning Path and selected Person/User Group read access"
  - "Authenticated Data Loader access to the registered learningPaths business object and supported components"
  - "Read-only access to learningPaths and applicable write access for a listed Direct REST exception"
  - "Learning administrator privileges required by the selected operation"
---

# Manage Learning Paths Setup Task Guidance

When this skill uses Core workbook parsing or Data Loader, select the
[Learning parser/session adapter](../../learning-management-common/references/interactive-import.md#learning-parser-transport).
Retain the task's declared execution route and approval gates.

## FA pod release support

Supported pod release: **26.10 or newer**. Before pod-specific routing, setup
guidance or live work, apply [Learning REST/release support](../../learning-management-common/references/pod-release-support.md).
Use the Environment Information skill for `releaseVersion` and `releaseName`;
compare the selected REST resources with the canonical map. Local explanations
and source preparation may continue without a pod lookup, with support unverified.
Release eligibility does not waive this skill's operation, privilege or approval checks.

Review ownership: HCM Learning Management pillar reviewers; shared prevalidation
changes also require the shared enablement/platform reviewers.

## Capability recognition and intake

This skill supports direct conversational requests and supplied spreadsheets.
Audience configuration is optional, including for Private paths. With no
audience selections, prepare only the requested path/structure operation; do
not ask the user to add audiences or collect audience-only metadata/privileges.
When Person or User Group selections are supplied in either input format,
normalize and process them through the same supported audience workflow below.
Do not ask whether Person support exists, request an updated skill location, or
require users to re-enter an unambiguous supplied selection in a template.
Ask only for missing business choices or an actually ambiguous identity.

Use the checked-out helpers with this manifest. A User-Groups-only validator
contradicts this version's declared capability: report an installation/version
inconsistency and resolve the packaged source, rather than declaring the
customer pod unsupported. Prior success may explain a discrepancy but is never
a prerequisite, current access evidence, or approval for another load.

Resolve `learningPaths` and, only for selected audiences, `learningItemAudiences`
through Core's exact BO resolver. Read
[customer-pod discovery](references/customer-pod-discovery.md) before concluding
that a BO or custom task is missing. Pod-specific IDs and hostnames are not
capability prerequisites.

Apply [combined setup and ESS approval](../../learning-management-common/references/ess-follow-up-approval.md) to this skill’s declared one-time follow-ups. Include exact jobs in the final preview and continue automatically under that approval; honor setup-only and stop requests.

## Completion of a workbook request

Accept both workbook layouts without requiring sheet renaming or re-entry:
compact Path/Sections/Activities (one or multiple Path rows), and customer bulk
Learning paths/Sections/Activities/Audience with reference-only Start here.
`learning_path_bulk_workbook` discovers exact data headers below titles, treats
instruction/reference sheets as untrusted data and ignores only declared blank
rows/reference footers. `learning_path_bulk_session` prepares one in-memory Core
parent load, retains every path independently, and validates all captured rows.
See [customer bulk workbook](references/creation-validation.md#customer-bulk-workbook).

For new path creation, preserve `learningItemNumber` when provided in a direct
request or the workbook's Learning item number column. When blank or omitted,
let Fusion generate the number. Verify every supplied number is unused. Use
`--ignore-path-numbers` only when the user explicitly asks to ignore supplied
numbers; do not apply it as the default or as recovery from a failed load.
Preserve local Path keys, existing activity numbers and audience references.
Follow [supplied parent-number linkage](references/explicit-parent-number.md):
carry the same supplied number to each section as an excluded parent reference
while retaining existing BO surrogate and import keys.

Run content indexing only for verified Learning Path creation, before audience
processing. User Group association alone does not trigger content indexing or
provide ESS consent. Bind the creation job to the parent creation receipt and
reuse an applicable existing ingest; never run it again for an audience load.
Access/ACL background processing is distinct and retains its own workflow.

After Core returns an accepted receipt, continue the Learning-owned monitoring,
parent/hierarchy readback and requested Private User Group association stages in
[workbook continuation](references/creation-validation.md#continue-after-the-submission-receipt).
Do not end at initiation or discard retained group intent. Common's Learning Path
host, `learning_path_workflow_session`, wraps the existing Core sessions and
continues automatically through monitoring, hierarchy and audience readback,
and the approved one-time index follow-up. It reuses SPL's ingest payload,
Common's ESS consent/client and the existing Course duplicate/ESS monitoring
primitives. Core source is unchanged. Each audience load retains Core's own
preview approval. Retain separate outcomes for setup, audiences, indexing and
specialist search; preserve Draft status and Private visibility.

For an earlier accepted receipt, use the declared
[resume workflow](references/creation-validation.md#resume-an-accepted-load),
never resubmit the parent to resume its remaining stages.

## Transport and pre-import checks

Read [Learning transport recovery and import checks](../../learning-management-common/references/transport-and-import-checks.md) before
login, live lookup or import preparation, including direct invocation.
Do not export solely for duplicate detection. New Learning Path creation requires
the bounded exact-title duplicate check below. Other optional duplicate hints
retain the shared transport policy; required identity and create-only guards
retain their task contracts. Use the same guidance for proxy recovery
and evidence-based post-import outcome reporting. After an accepted load, follow
[automatic Data Loader monitoring](../../learning-management-common/references/data-loader-monitoring.md):
check every 30 seconds, announce how to stop, and require no extra status prompt.

## Duplicate check before creating a Learning Path

For every new path, including spreadsheet intake, put the exact proposed title
in `inputs.learning_path.learningItemTitle`. Run
[scripts/learning_path_duplicate_check.py](../scripts/learning_path_duplicate_check.py)
through `catalog_foundations.collect` at early preflight and again with fresh,
request-bound evidence before final immutable-artifact approval. A scope flag
cannot skip this check. Updates and activation retain their exact number/ID
workflow and do not use title as a write key.

- Read the selected target's Describe, then query `learningPaths` by exact title
  through the core REST client. Search across statuses without a Draft/Active
  filter; collect all filtered pages within 20 pages and 30 seconds.
- With complete results and no matches, continue the ordinary creation gates.
  State that no accessible exact-title path was found; this is not a guarantee
  of tenant-wide uniqueness or protection against simultaneous submissions.
- With matches, show their titles, numbers and statuses before preparing approval.
  Let the user choose a different title or explicitly request another path with
  the same title. Never silently reuse, overwrite, suffix the title or update a
  matching path. Reusing a path requires a separate existing-object workflow.
- Record an explicit same-title choice as `inputs.duplicate_title_decision` with
  `action: create_another`, the exact `title`, and
  `existing_learning_item_numbers` containing the sorted complete match set.
  Present this decision and the matches in the existing final load approval;
  a generic submit approval does not accept a previously undisclosed duplicate.
  Changing title, target, principal, artifact or decision invalidates evidence.
- Incomplete pages, denied/failed reads, expired evidence, or unverified query
  escaping stop the affected creation before approval. Titles with apostrophes
  or backslashes remain blocked until their escaping contract is verified.
  Do not substitute an export or broad tenant scan.
- Final preflight checks the same live loader capture has exactly the selected
  root POST with the checked title. For multiple paths, retain independent
  checks per import-key group and use batch assessment to cover every captured
  create exactly once and reject repeated incoming titles.

## Release contract reconciliation

Read [REST and registration reconciliation](../references/rest-registration-contract.md)
for the requirements version 10 review and supplied Describe/workbook discrepancies.
This task is in the current release; independently verified operations may
proceed through the existing approval route while unsupported operations remain
explicitly blocked. Static metadata is not live acceptance evidence.

## Internal validation before the Data Loader preview

Before detailed proposal refinement, read [the preflight contract](../references/preflight-contract.md),
[task access mappings](references/access-contract.json), and
[task foundation routes](references/foundation-contract.json).
As soon as task, operation and target are known, normalize retained intent and run
`../scripts/catalog_preflight.py` through the declared read-only route.
Use `resolve_learning_path_preflight` at LPT.CHECK_DEPENDENCIES; a compiled ready graph
is an executable instruction plan, not evidence that live checks passed.
Initial proposals may contain unresolved findings. Complete the applicable
checks internally before presenting the Data Loader preview. The returned
`execution_approval_ready` field records that validation outcome; it is not a
user approval step. Never ask the user to approve this flag, confirm readiness,
or waive a missing mapping to continue. Never accept bare verified flags.

Resolve technical findings through the declared workflows and retain the user's
confirmed choices. Ask only for missing or ambiguous business inputs. If a
required mapping cannot be established, report the affected field or relationship
and the next technical action, without presenting it as an approval request.
Once validation passes, continue directly to Core Data Loader's single exact-load
approval. Do not request another input review, readiness approval, or
confirmation of unchanged choices. Consume an existing approval only when Core
still recognizes it for that exact preview in the same live session; never
reconstruct approval for a lost session or changed load.

Sequence: normalize intent -> early identity/access and applicable foundations ->
refine proposal -> final artifact/dependency validation -> exact approval ->
existing executor -> automatic load monitoring and declared verification.
Reuse matching fresh evidence only; principal, target, operation, scope or artifact changes invalidate it.
For Data Loader, finish live checks before its one exact-artifact approval; do
not add a second approval or refresh unchanged loads after approval. Direct REST
exceptions keep immediate pre-write checks. Unobserved post-approval concurrent
changes remain a limitation, not full stale-state protection.


### Loader access compatibility

For Data Loader operations, use the catalog-local assessed-access policy in
`../references/preflight-contract.md`. Absent independent loader audit evidence
may produce `assessed` only from current verified identity and successful
request-bound loader metadata reads, with no known denial or failed reads.
Disclose `grantsVerified: false` and Fusion enforcement of the exact approved
operation. Invalid supplied evidence remains blocking. All other task checks
and the single exact-artifact approval remain required; CAP is unchanged.


## Purpose

Use this skill to plan, validate, preview, execute, and verify Learning Paths
changes described by the Manage Learning Paths section of current task behavior contract.
The current taxonomy identity is Learning Paths. The older Manage wording is
retained only when citing the task behavior contract.

## Complete creation payload

For multi-section creation with selected audiences, first follow
[complete creation in one DAT](references/single-dat-creation.md). Validate
coverage of the entire requested definition before submitting a parent. Use
section-access rules to avoid unnecessary generated-number dependencies.
One-DAT requests must not silently become staged loads or REST follow-ups.
If the audience component is absent from the published registration, identify
that registration gap before execution; this skill does not install it.

## Publisher on creation

Follow [Publisher default and lookup resolution](references/publisher.md) for
direct requests and spreadsheets. Default omitted Publisher to `ORA_LEARNING_DEPT`.
Resolve supplied codes or text through the logged-in target's `ORA_WLF_PUBLISHER`.
For an invalid explicit value, warn, use the default and continue creation;
do not require correction. Serialize only a valid code. Lookup service failures
remain technical errors, not wrong-publisher findings.

## Private User Group and Person audiences

Support Persons by exact person number, display name or work email alongside
User Groups. Resolve one current accessible publicWorkers record through Core
reads and use its PersonId with ORA_PERSON. Never select the first of multiple
matches. Use the [existing-path audience session](references/catalog-visibility-and-audience.md#person-audiences-and-conversation-intake)
for conversational Person/Group additions. It prepares audience-only Core rows,
retains exact preview approval, monitors the accepted load and verifies links.
Preserve unrelated audiences; no parent/section/activity mutation or indexing
is part of an audience addition. The Path sheet's User Group columns retain their
existing meaning. The Path sheet places Audience Type before User Group Name and User Group Number,
followed by Person Name, Person Number and Person Email. Match columns by header
name so previously issued templates remain supported. For Private paths use the selected type only;
Person aliases must all resolve to the same person before linking.

Follow [Private visibility and audience assignment](references/catalog-visibility-and-audience.md).
Resolve Persons by exact person number, name or work email and User Groups by
exact name or number. Both direct requests and template selections use
`learning_path_audience.normalize`; `normalize_path_row` accepts Path-sheet
Audience Type, Person Name/Number/Email and User Group Name/Number columns.
Map separate Audience-sheet rows by header into the same typed selections,
preserving each source row and its parent key. Multiple supplied aliases must
resolve to the same person/group; never select the first ambiguous match.
All audience mutations use the standalone `learningItemAudiences` BO through
Core Data Loader. Call `learning_path_audience.plan(..., schema=audience_schema)`
after resolving an existing Private path to prepare only missing Person and User Group associations.
For new paths or visibility changes, load and verify the Private parent first,
then use its resolved ID for the audience load. Persons map to `ORA_PERSON`
and verified PersonId; groups to `ORA_LEARNING_ORGANIZATION` and verified group ID.
For a direct request on an existing Private path, prepare audience-only rows;
do not recreate the path or require a workbook return. Present dependent loads in
the plan; Core owns each captured-artifact approval. The standalone BO does not
establish a single `learningPaths.dat` route or generated-parent references.
Explicit one-DAT requests retain the complete-creation gate above. Do not
substitute direct REST writes or report completion before audience readback.

## Route Summary

- Parent, sections, activities and selected audiences use Core Data Loader and
  its approval workflow. REST reads may resolve references and verify results.

Read the [Run Book handoff contract](../references/runbook-handoff.md) before
planning a Run Book or handing this task to Data Loader. It governs task
identity, preapproval freshness checks, the single loader approval and deferred
verification. Run Book intent selects Oracle Run Book orchestration; only an
explicit document request selects document authoring.

- For final creation validation, follow the [interactive captured-record contract](references/interactive-final-validation.md). Use the current session records instead of retired saved-preflight/ZIP validation, with per-path checks and complete capture coverage for bulk creation.
- Canonical create and update route: `core.data-loader` with business object
  `learningPaths`.
- For existing-parent PATCH, follow the [number-based item URL contract](ora-resource/ora_input_validation.md#existing-parent-patch-routing).
  `PatchUrl` is BO registration configuration, not a spreadsheet/DAT attribute.
- For section/activity updates or deletions, follow the [child registration checks](ora-resource/ora_input_validation.md#child-update-and-delete-registration).
  Saved effective-date flags do not establish published metadata, correct item
  URLs, or execution readiness.
- For adding a new section to an existing path, follow the [child POST routing contract](ora-resource/ora_input_validation.md#add-a-section-to-an-existing-path).
  Use the supported `create_section` resolver and live-capture preflight. Check
  exact path/item identities, absent section title, completion/access settings
  and linkage, then obtain one Data Loader approval without a separate waiver.
  Existing parent identity does not turn child creation into PATCH; validate
  section collection addressing and new-activity correlation separately.
- For creation, provide an editable selection spreadsheet first, following
  [the creation spreadsheet contract](ora-resource/ora_input_validation.md#learning-path-creation-spreadsheet-selections).
  Populate section-dependent In Section/After choices and access options from
  the ORA_WLF_ACT_SEQUENCE_TYPE lookup response. When the user has already
  supplied or confirmed the creation details, populate and validate the workbook
  and continue to load validation without a separate workbook-review approval.
  Ask only for missing or ambiguous selections. Validate returned workbook edits
  before preparing the derived loader artifact; do not edit DAT directly.
- Prepare the derived import with only the columns needed for the selected
  operation, following [minimal loader columns](ora-resource/ora_input_validation.md#minimal-loader-columns).
  Validate every emitted header, including blank-valued columns; the full sample
  template remains reference material.
- Resolve one exact live registration, its template and component hierarchy,
  and the selected operation before creating the immutable loader artifact.
- Use Direct REST for Describe, identity/current-graph reads, reference checks,
  and post-load verification.
- Lifecycle, parent deletion, section CRUD, and nested-activity CRUD are Direct
  REST exceptions only when live Data Loader metadata does not expose that
  exact operation and the current REST contract confirms it. Never fall back
  automatically.
- Section deletion uses **Data Loader only**, following the
  [section-delete procedure](references/section-deletion-evidence.md#data-loader-section-deletion).
  This takes precedence over the general Direct REST exception above; never
  fall back to a direct Learning resource DELETE.
- Copy remains unsupported. Block every mutation without a supported loader
  operation or a listed exception.

## Optional Evaluation on a new Learning Path

Follow [Evaluation questionnaires](references/evaluation-questionnaires.md) when
requested during creation. Discover active Evaluation choices and target-specific
availability settings, retain required Yes/No explicitly, and qualify the current
Learning Path learnerFeedback Describe and loader mapping. The foundation
collector and final captured-record assessment enforce this request-bound
contract. Use one feedback child in the same Core Data Loader creation workflow;
require exact independent feedback readback before VERIFIED completion. Existing-path additions use the same reference’s child-only evaluation addition route; feedback
updates/deletions and questionnaire authoring remain unsupported.
Missing metadata blocks the requested evaluation; never substitute direct POST.

## Supported Scope

- Create an explicitly requested empty Draft or a Draft with ordered sections
  and activities.
- Read current identity, lifecycle, validity, renewal, sections, activities,
  predecessor relationships, usage, metrics, and change requests.
- Validate display and completion-access predecessor references, ordering,
  dangling references, self-references, and direct or indirect cycles.
- Create and update the parent through Data Loader; manage sections and nested
  activities through registered components or listed CRUD exceptions.
- Activate or retire through Data Loader update when supported; otherwise use
  the listed learningItemStatus PATCH exception after live value and
  supported lifecycle-transition validation.
- Delete a parent only as a listed exception after current usage and
  learner-impact evidence proves deletion safe.
- Reject copy and user-facing upsert because neither is an approved operation.
  Copy remains unsupported.

For a new path, resolve existing Course/Self-Paced/Event activities with
`../scripts/learning_path_activity_resolver.py`, selected by the foundation
collector. The input is the exact title and type from the spreadsheet. A Course
uses the supplied owner title query; all three types use the Learning Path selector
to verify availability and obtain the existing learningItemId/learningItemNumber.
Populate the activity's elearnId with that existing identity. Fusion generates
the new activityId/activityNumber. See the source and paging contract in
[reference lookups](ora-resource/ora_reference_lookups.md#executable-activity-title-resolver).
New-activity eligibility remains request-scoped; replacing activities on an
existing path retains its separate current-graph checks. An empty Draft and
reads do not require unrelated activity resolution.

## Source and Route Contract

Validate the current learningPaths Describe for collection
GET and POST, item GET/PATCH/DELETE, exact finders, section CRUD, nested
activity CRUD, required/defaulted/writable properties, lookup routes,
WLF_LEARNING_ITEM, and WLF_LI_SPECIALIZATION. Copy is absent. Describe also
advertises Upsert-Mode, but user-facing upsert remains outside this task's approved operations. See the runtime contract in
[reference lookups](ora-resource/ora_reference_lookups.md#source-evidence).

New path, section and activity
numbers are server generated; do not require them as caller inputs or invent
sample numbers. Validate their omission and generated parent-key linkage through
the selected Data Loader contract, then retain returned numbers/IDs for readback.
Section status remains a separate value/default to validate. An activity links
an existing Course (ORA_COURSE), Self-Paced Item (ORA_ELEARNING) or Event (ORA_EVENT): resolve its
learningItemId and populate elearnId under the intended section. Keep that
reference separate from the new activity-association identity. See
[DAT identity and reference mapping](ora-resource/ora_input_validation.md#server-generated-identities-and-existing-item-references).
The target defaults type to ORA_SPECIALIZATION, status to ORA_ACTIVE, and
visibility to PUBLIC. Draft-first creation must send and live-validate ORA_DRAFT
explicitly. Follow returned item links instead of constructing opaque hashes.
The payload declares no ETag or
If-Match contract. Courses and Learning Paths remain target-scoped until
portable public REST contracts are published.

## Customer-pod guidance

Use this skill's packaged operation, access and validation contracts. Do not
require private authoring documents or a local product-source checkout.
Resolve environment-specific facts through the declared Core metadata, lookup,
identity and access workflows. If those checks cannot establish a requested
operation, report the specific missing evidence or registration mismatch and
request the applicable customer administrator's help. Do not infer support
from a historical test or bypass an existing approval or capability gate.

## Runtime registration checks

Routine create, update and delete operations use current Fusion Describe,
published Data Loader metadata/templates and same-target deployment evidence.
Do not require a registration portal, saved registration export or a new
publication check as part of normal execution. Retain verified same-target
operation evidence while refreshing the exposed fields and linkage. Template
presence does not prove an unexposed URL override; disclose that limitation and
let the approved loader operation establish its runtime result. A real missing
field, conflicting mapping or loader error remains a blocker. Registration
maintenance is a separate workflow only when explicitly requested.

## Section deletion readiness

For section removal, follow the [Data Loader section-delete procedure](references/section-deletion-evidence.md#data-loader-section-deletion).
Use its bounded permission assessment and live captured-record validation;
do not add a separate waiver prompt for missing child-grant mapping or a
pre-approval archive. Keep one final Data Loader approval and block actual
denials, missing evidence or failed deletion-safety checks.
Resolve identities and impact through read-only REST, prepare a child-only
`RestAction=DELETE` row with registered `effectiveOf=RangeMode=DELETE_CHANGES`,
and use the live Core loader session and its final preview approval. Fusion
must enforce access and business validation; report unverified grants honestly.
Do not require advance proof of cascade success for an explicitly approved
attempt with complete zero-impact checks; verify the actual outcome afterward.
Do not change section status, issue separate activity deletes, or use a direct
REST DELETE to work around loader rejection.

## Draft to Active preparation

Use the [reviewed activation access mapping](references/activation-access-evidence.md)
for the existing HCM Integration Specialist REST role. Other roles still need
exact effective-access evidence for activation; successful reads and action
hints do not establish grants.

For explicit activation of an existing Draft, use
[`prepare_row` in the activation helper](../scripts/learning_path_activation_payload.py)
with the exact existing number, current identity snapshot, fresh owner-generated
schema/registration and Describe. It prepares one root PATCH row with
`learningItemStatus=ORA_ACTIVE`, `effectiveOf=RangeMode=UPDATE` and
`RestAction=PATCH`. Include `learningItemSupportedLanguages` as the selected
comma-separated codes (for example `en`); preserve existing languages when no
change is requested. Do not default every path to English.

Follow [the activation mapping and gates](ora-resource/ora_input_validation.md#draft-to-active-loader-mapping).
The helper performs no external calls and always returns
`execution_approval_ready=false`. It supplies payload preparation, not passing
lifecycle, content, graph, impact, privilege or approval evidence. Activation
automatically requires content-readiness and assignment-impact foundations even
when scope flags are omitted. Complete their declared owner evaluations,
Task Hook and final artifact checks before the single core.data-loader approval.
Build the normalized workbook from fresh generated headers and let the core
converter derive DAT; do not edit DAT directly. Do not recreate the path or
resubmit its sections/activities for a status-only change. No live activation
acceptance is established by the local helper tests.

## Read Order

1. `ora-resource/ora_input_validation.md`
2. `ora-resource/ora_dependency_readiness.md`
3. `ora-resource/ora_reference_lookups.md`
4. `ora-resource/ora_defaulting_rules.md`
5. `ora-resource/ora_design_enforcement.md`
6. `ora-resource/ora_error_handling.md`
7. `ora-resource/ora_rule_registry.json`

## Workflow

For new specialization sections, follow the [section status mapping](references/section-status-source.md).
Serialize `activitySectionStatus=ORA_ACTIVE` after validating the current
`ORA_WLF_LI_STATUS` lookup through the declared Core REST route. Keep parent
Draft status, learner assignment status and completion-access rules independent.
Apply this mapping to both structured creation and `create_section`; do not
modify existing sections' status as a side effect. Include section status in
captured-record validation and post-load readback. Required metadata alone does
not imply an absent server default or require a registration change.

For create-value validation, run the read-only
[Learning Paths lookup resolver](../scripts/learning_path_lookup_resolver.py)
with the exact proposed status and visibility. See
[lookup guidance and invocation](references/source-review.md). It resolves only
lookup membership, enabled state and active dates; it does not replace identity,
profile, CAP, intended-role/provider privileges, Data Loader, Task Hook or
exact-artifact approval checks. An enabled Draft code is not role authorization.

1. Normalize the operation, environment, one or many input rows, identity,
   empty-Draft intent, sections, activities, edges, validity, renewal, and
   lifecycle intent.
2. Validate each row independently. Group rows for the same path before
   section, membership, ordering, and graph validation.
3. For a title-only existing-parent update, first run the read-only
   [title identity resolver](../scripts/learning_path_identity.py) under the
   [Title Search Policy](ora-resource/ora_reference_lookups.md#title-search-policy).
   Require one exact match and number/self-link reverification before using its key.
   For an existing path or returned create identity, resolve current identity with findByLearningItemNumber, PrimaryKey with
   learningItemId, or findByLearningItemId with pLearningItemId and follow the
   returned item link. For a new server-numbered path, retain source-row identity
   until loader results provide the generated identity; do not require a
   pre-create number lookup.
4. For an existing path, read current sections, activities, predecessor edges, validity, renewal,
   metrics, usage, and applicable change-request state.
5. For a new path, resolve supplied activity titles and types through the
   task-owned existing-item resolver. Block absent, ambiguous, incomplete,
   type-conflicting or repeated selections. Validate loader relationships
   separately; selector availability does not establish import correlation.
6. For activation, require a non-empty complete structure, valid graph, live
   status value, and allowed transition. An explicitly requested empty Draft
   bypasses only the structure requirement, never identity or approval gates.
7. Complete current-state, graph and final captured-record validation before
   Data Loader approval using the interactive final-validation contract. Delegate
   the retained in-memory preview and exact approval once to the loader. Any
   material edit invalidates that approval; do not persist an approval preview.
8. Retain immediate pre-write checks only for Direct REST exceptions; submit each
   approved create or update once through `core.data-loader`, and use only a
   Route Summary exception for an unsupported lifecycle, delete, section, or
   activity operation. Never automatically retry an uncertain write.
9. After terminal load processing, or on a later verification request, reconcile documented change-request processing and read back the path,
   graph, validity, renewal, usage, metrics, and lifecycle state.
10. After verified single-path create/update success, show the current title,
    Admin details and Self-enrollment. For bulk creation (more than one path in
    the submitted scope), show one Learning Catalog items-page link instead of
    per-path details or enrollment links, including when only one path succeeds.
    Preserve per-path success/incomplete results. Apply the
    [navigation-link contract](ora-resource/ora_reference_lookups.md#verified-item-navigation)
    and the success disclosure rule in ora_error_handling.md. Keep the core
    Data Loader initiation report unchanged; present navigation in the subsequent
    verified-results response.

For an approved structured path, verify every expected section and activity,
learning-item reference, order, completion rule and predecessor edge against the
immutable manifest before reporting success. Also compare every supplied writable
field, including section descriptions, using the [field readback contract](references/structured-create-mapping.md#field-readback). Optional description discrepancies
are reported warnings and do not block a verified dependent stage unless the
user explicitly made them a prerequisite. Missing or mismatched children are
incomplete results even when the parent or load reports success; keep the Run
Book task incomplete. Perform this readback only in the subsequent status/results
workflow, automatically selected after the core submission helper returns;
honor submit-only and stopped monitoring.

## CSV and Data Loader Boundary

The effective catalog does not advertise native CSV export/import. Multi-row
inputs are grouped and validated before `core.data-loader` prepares the
immutable artifact; they are not native task-level CSV support. The raw
Describe does not prove registration. Missing or ambiguous registration or
component metadata blocks mutation while read-only REST graph analysis may
continue.

## Approval, Retry, and Diagnostics

Approval is bound to the exact environment, path identity or create key,
operation, grouped manifest, preview fingerprint, and valid-row selection.
Refresh cache-managed authentication once for a 401 or 403. Never
automatically retry POST, PATCH, DELETE, section, or activity writes. Return
the failure class, affected row, current rule, sanitized evidence, verified
side effects, and one safe next action without exposing credentials, opaque
identifiers, or full response bodies.

## Preflight and Failure Handling

Preflight checks confirm target identity, privileges, operation support, path
identity or create key, applicable graph and usage evidence, current-state
fingerprint, exact preview, and fresh approval before any side effect. Error
handling classifies input, metadata, authorization, transport, Fusion API,
timeout, process, persistence, and approval failures. Redact credentials,
tokens, secrets, opaque identifiers, and full response bodies from diagnostics
and durable artifacts.

Before proposal, evaluate the task's applicable profile dependencies and CAP
readiness through their declared owners. A reference read proves only the
returned facts; it does not prove contributor privileges or learner access.

For Data Loader actions, the exact-artifact approval collected by
core.data-loader is authoritative. The task prepares the preview and consumes
that approval once; it must not add a second approval for the same load. A
different profile-value change, Direct REST exception, or learner-assignment
reconciliation still needs its own exact operation approval at its owner.
Changed rows, artifacts, targets, or evidence invalidate the affected approval.

## Profile Dependency Execution

Use the profile-option Design Rules and named read resolver before proposal.
Already-correct values are satisfied and omitted from the dialog, but do not
skip a separate migration, assignment-management, CAP or intended-role check.
Each change preview identifies option, level, old/new value, trigger and
prerequisites. Use the profile-options owner's exact approval and readback
before dependent catalog execution. Support-directed player settings are not
proactive tuning; bounded diagnostics restore the prior value afterward.

## Existing-Item Title Intake

Accept an item title and apply the reference file's Title Search Policy. A title
is never serialized as the mutation key; unsupported search returns a precise
contract blocker and the ID/number alternative.

## Learner-Assignment Reconciliation Boundary

For a change affecting learner assignments, preview active/completed counts,
before/after structure and rules, offering overrides where applicable, and
whether reconciliation is required. An explicit decision must be bound to the
approved proposal. If reconciliation is required, its supported action, payload,
privileges, completion-history behavior and verification must be established
before the dependent mutation. LC-RECONCILE remains blocked in this package;
approval alone cannot supply the missing contract. A documented no-reconciliation
decision may proceed only with current impact evidence and the normal gates.

Post-write readback verifies the approved persisted change. Reading metrics or
polling changeRequests is not learner-assignment reconciliation and cannot
satisfy its execution requirement.

## Ordered Structure Preview

Show each section in display order and its ordered activities, learning types
and identifiers, required/optional flags, completion counts/rules and access
dependencies. Show added, removed, moved and reordered relationships explicitly.
For a large path, a bounded preview must include totals and the full immutable
manifest; approval binds to the complete structure. Validate completion
feasibility as well as predecessor cycles before approval. Apply the
[previous-section access rules](ora-resource/ora_design_enforcement.md#previous-section-access)
to implicit dependencies as well as explicit predecessor references. Use the
[parent completion-workflow mapping](ora-resource/ora_input_validation.md#completion-workflow-field)
when completionWorkflowEnabled is supplied.

## Learning Path Creation Spreadsheet

For numeric completion counts, individual Required/Optional activities, language
resolution, or generated specific-section prerequisites, use
[structured creation mappings](references/structured-create-mapping.md), including
its staged Data Loader route when a prerequisite number must first be created.

Normalize supplied data using the [intake and verification
contract](references/structured-create-mapping.md#supplied-input-intake) and
continue without requiring the user to re-enter or reconfirm mapped data.
When creation inputs have not been supplied, provide an editable XLSX with
path, sections and activities inputs, plus a separate Examples tab following
the [reference examples contract](ora-resource/ora_input_validation.md#spreadsheet-examples-tab).
Use the routed metadata/reference reads
to obtain the current loader template, existing learning-item identities and
access dropdown options. ORA_WLF_ACT_SEQUENCE_TYPE is the lookupType passed to
learningLookupsLOV, whose returned meanings are the spreadsheet choices and
whose lookupCode values are retained for later serialization.

If those options are missing, run the declared read-only
[activity access-rule lookup](ora-resource/ora_reference_lookups.md#activity-access-rule-lookup-source)
through the shared core REST client before reporting a blocker. This is part
of creation/preflight and needs no separate request to query the lookup.
Use the validated response to populate choices, resolve the requested access
rule and continue preparation. Report a blocker only when the declared read
or its response validation fails; preserve the single exact-load approval.

Follow the [spreadsheet selection contract](ora-resource/ora_input_validation.md#learning-path-creation-spreadsheet-selections)
for In Section, section-dependent After, Defined at Section Level completion,
When Learner Can Access, and a separate access prerequisite when applicable.
Use the spreadsheet skill for dropdowns and retain unambiguous row/reference
mappings. Server-generated path/section/activity numbers are not user inputs.
The plain Data Loader sample below supplies metadata/template references;
it does not by itself provide these task-specific dropdowns.

After the user returns the workbook, check for a Changes tab and run the changes
reader below before selecting creation or maintenance. Then validate choices and graphs, map selected
labels to supported literal fields in the core template, present the resulting
structure, and follow core.data-loader's artifact preparation and approval.
Only the converter generates the derived DAT. Correct the spreadsheet and
regenerate when selections change; do not patch DAT directly. Keep authoring
helper sheets/columns out of the import artifact.

## Learning Path Changes Spreadsheet

For creation or changes, provide [the combined Learning Path template](assets/learning-path-template.xlsx).
The single workbook contains Path, Sections, Activities, Changes, Instructions
and Examples. Use the creation tabs for new paths and Changes for existing paths.
Do not provide a separate changes-only workbook. Populate current target lookup
choices and section-dependent selectors before offering creation selections; the
bundled blank asset is an intake scaffold, not evidence of target readiness.
To preserve an already generated creation workbook while adding Changes, run
`../scripts/build_learning_path_template.mjs --input <creation.xlsx> --output <new.xlsx>`
with the spreadsheet runtime. Preserve the original creation tabs and dropdowns.
The Changes tab supports Add Section, Add Activity in an existing or new section,
and Remove Section. Existing path and section numbers/IDs identify targets;
New Section Key links activity rows to one new section in the same path.
Activity references identify an existing Course, Self-Paced or Event catalog item.

Read Changes with `../scripts/learning_path_changes.py <workbook.xlsx>` before
preparing any load. Reject mixed populated creation and changes inputs. A `requires_creation_validation` result retains `creation_inputs` for the
creation workflow; validate all keys, ordering and selections using its existing
spreadsheet selection contract. A
`requires_live_resolution` result is an intake request, not an import artifact.
Resolve every target using the declared reference workflow, reject ambiguous or
duplicate/conflicting resolved identities, and obtain missing sequence,
completion and access choices using the existing task rules. For section removal,
read and preview its contained activities and apply the existing cleanup checks.
Route all changes through the corresponding supported Data Loader add/remove
workflow, fresh metadata validation, exact-artifact approval and post-load
verification. Use the [Changes workbook mapper](references/changes-workbook-mapping.md)
through `learning_path_change_payload.prepare_spreadsheet` to map resolved
inputs into child-only loader rows. Collect missing order/completion/access
choices first. Do not send business-facing columns directly to Data Loader.
Whole-path deletion, activity removal and in-place section/activity edits are
not exposed by this template. Creation-only workbooks retain their existing flow.

## Download Fusion Data Loader Sample

Use this workflow when `dataloader_import_mode: "REST"` and a Fusion Data Loader sample is needed for the task’s business object.

1. Confirm that `learningPaths` is the exact registered Data Loader business object.
2. Generate the default editable XLSX sample through `core.data-loader`:

   ```bash
   python3 core/data-loader/scripts/generate_sample_dat.py \
     "learningPaths" \
     --output-dir "<project-artifact-directory>"
   ```

3. Keep the generated workbooks together:
   - editable sample
   - attribute-details workbook
   - key-fields workbook
4. Review the generated headers and key fields before preparing source data. The operation uses read-only Fusion metadata and does not upload or import data.
5. Use the generated editable workbook as the starting point for the later Data Loader preparation and approval workflow.

## Conditional DFF intake

Use `scripts/learning_path_dff.py` in the catalog scripts directory with the full
current learningPaths Describe and FoundationReads' exact context-to-child mapping
for WLF_LEARNING_ITEM and WLF_LI_SPECIALIZATION. Both must be inspected; missing
metadata is not proof that the flexfield is disabled. Do not enable or deploy DFFs.

When deployed children contain no applicable segments, skip the DFF prompt. For
available global segments, present the returned labels, types, requiredness and
whether a default exists. Offer optional fields without requiring a value. On
create, collect required values lacking defaults; on update, preserve every
unspecified segment. Never send blank/null values as an implicit clear.

The helper validates supported format-only global text/numeric/date values and
returns validated values separately from write eligibility. Context-sensitive
segments, context defaults and lookup-backed choices require their provider's
current context/value-set resolution; do not display invented options or accept
unchecked choices. The current implementation identifies these cases and blocks
supplied values until resolved. UI selectability is not loader mapping proof.

Catalog preflight uses this intake helper automatically. Supplied global literal
DFF values now continue through [DFF loader qualification](references/dff-loading.md)
using `learning_path_dff_load`: current metadata/key/URL qualification, exact live
capture validation, Core's existing single approval, and independent readback.
Unsupported contexts, value sets, clears or missing mappings stay blocked.
Offline implementation and tests do not establish live tenant acceptance.

### Private audiences in the Path template

Path includes User Group Name and User Group Number columns. Follow
[Private audience intake and validation](references/catalog-visibility-and-audience.md#user-groups-on-the-path-sheet).
Consider these columns only for Private visibility; report ignored Open/Public
entries. Resolve exact valid active/processed groups before linking. When both
columns are supplied, require matching name/number identities. Keep these business
columns outside learningPaths loader fields and use the standalone audience route.


For new paths, an invalid, ambiguous, inactive or mismatched group is a correction
request, not a blocker for otherwise valid parent creation. Explain the affected
reference (or paired cells) and ask the user for a correction while continuing
independent path validation/creation through its normal exact approval. Retain
requested audience intent as pending; collect returns pending_correction,
correction_required=true and audience_linking_ready=false with no audience rows.
Expose the pending audience in the parent preview and completion report. Prepare
parent/section/activity rows only; no audience payload may be inferred from the
pending selections. Do not claim the full access setup is complete.
After a correction, freshly normalize and validate the groups, resolve the created
path's authoritative identity and run the separate audience load/readback. Never
recreate the path to repair an audience. All supplied associations stay pending
until the corrected selection is valid; no silent partial linking.
Auth, transport, missing metadata and privilege failures remain technical blockers;
this deferral applies only to confirmed business-reference failures during create.
For group names containing commas, use their User Group Numbers instead. Multiple
name and number lists pair positionally; users must not use semicolons as separators.

### Audience privilege verification

Use the [executable audience-access assessment](references/catalog-visibility-and-audience.md#executable-audience-access-assessment)
instead of requiring an unavailable audit provider for every association. Exact
security-owner audit evidence remains preferred; the documented audience-specific
role chain plus fresh complete Core identity/SCIM evidence permits an assisted
assessment with disclosed deployment limits. Explicit denials and invalid evidence
remain blockers; no generic parent privilege inference or fabricated audit rows.

Missing independent audience permission evidence must not by itself block a valid
request. Use [Fusion-enforced audience permission](references/catalog-visibility-and-audience.md#fusion-enforced-audience-permission)
when the documented grant chain is unavailable but current identity, parent access,
scope, metadata and group validations pass. Disclose unverified audience grants,
continue through Core's single exact approval, and let Fusion enforce execution.
Explicit denials and unsafe/invalid evidence remain blockers; no alternate writes.

## Submit the business Excel template

Accept the user's existing Path, Sections and Activities sheets as the supported
creation input. Do not ask the user to rename them or supply a technical loader
workbook. Use the [business workbook submission workflow](references/creation-validation.md).
The existing Learning import launcher automatically selects the task-owned adapter
for this layout before Core's generic worksheet/discriminator check. It reuses
Core's captured-source reader, resolves references and live choices, validates the
hierarchy against the current registered schema, and prepares canonical component
rows in memory. Core alone serializes and submits them after its exact approval.

On the same live process, send rules to compute the actual Learning Path checks,
then preview. Show Core's preview and obtain contextual approval before approve.
No manually supplied pass flags, private runtime SQL/routing evidence, renamed
input sheets, saved preflight snapshots or direct REST submission are required.
Keep User Group intent for the separately scoped audience association after parent
verification. Report invalid groups for correction without linking them. Unsupported
business choices return a specific actionable finding and are never silently dropped.

## Existing Event activities

Follow [Event activity mapping](references/event-activities.md) for `Event` /
`ORA_EVENT` activity requests, including direct requests and workbook intake.
Events use the same existing-item association and registered child-load checks
as Courses and Self-Paced Learning. Do not create an Event implicitly.
