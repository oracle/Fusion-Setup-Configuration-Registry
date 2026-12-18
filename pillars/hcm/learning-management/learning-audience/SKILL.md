---
skill_id: "hcm.learning-management.learning-audience"
name: "Learning Audience Implementation Guidance"
description: "Provides HCM Learning Management implementation guidance for the Learning Audience functional area."
layer: "pillar"
pillar: "HCM"
offering: "Learning Management"
functional_area: "Learning Audience"
functional_area_code: "ORA_LEARNING_AUDIENCE"
type: "planning"
execution_mode: "hybrid"
owner_team: "HCM learning management pillar team"
version: "0.1.41"
inputs:
  - "implementation_objective"
  - "project_context"
  - "learning_audience_scope"
  - "learning_audience_requirements"
  - "pm_user_group_intake_csv (optional new-group source)"
  - "pm_user_group_members_csv (manager and optional participant source for new groups)"
  - "pm_user_group_intake_xlsx (optional Groups and Members workbook)"
  - "pm_user_group_person_list_attachments (optional explicitly registered chat files)"
outputs:
  - "functional_area_setup_plan"
  - "configuration_guidance"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
  - "pm_user_group_intake_template (optional private runtime file)"
  - "pm_user_group_members_template (optional private runtime file)"
  - "pm_user_group_spreadsheet_template (optional private XLSX download)"
depends_on:
  - "shared.baseline-assessment.topology-manager.environment-info"
  - "shared.implementation-planning.offering-task-map-builder"
  - "shared.implementation-planning.task-dependency-resolver"
  - "shared.setup-export.functional-area-export"
uses_core:
  - "core.data-loader"
  - "core.fusion-api.rest-api-client"
  - "core.fusion-api.ess-job-submitter"
  - "core.fusion-api.apps-common.lookups"
  - "core.project-mgmt.artifact-version-manager"
  - "core.project-mgmt.artifact-registry-manager"
  - "core.project-mgmt.project-state-manager"
  - "core.diagnostics.role-access-check"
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
  - "design_decisions"
  - "configuration_blueprints"
  - "validation_results"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "setup_task_sequence"
    default_location: "project/{project_id}/artifacts/pillars/hcm/learning-management/learning-audience/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/hcm/learning-management/learning-audience/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/learning-management/learning-audience/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "CUSTOM_MANAGE_LEARNING_AUDIENCE_CRITERIA"
  - "CUSTOM_MANAGE_USER_GROUPS"
applicability:
  industries:
    - "All"
  countries:
    - "All"
  fusion_releases:
    - "26.10 or newer"
side_effects:
  - "May remove explicitly approved managerCriteria through core.data-loader after fresh last-manager validation; no direct REST deletion."
  - "May submit and poll Reconcile User Groups through the core ESS service automatically after verified successful setup with associated manager or participant criteria, under explicit approval of the exact conditional follow-up."
  - "May write a blank PM user-group intake XLSX or CSV templates to private runtime storage after local preflight; dry-run writes nothing and existing files are never overwritten."
  - "May read the Participant Selection Rule LOV through the declared core REST client when the user requests current spreadsheet choices; retain a sanitized audit and private target-bound evidence."
  - "May submit an explicitly approved Learning Audience mutation through the selected Data Loader workflow."
required_privileges:
  - "Access to the target Fusion environment and privileges for the selected read or mutation operation."
  - "For name, person-number, person-ID and exact work-email lookup, require target-visible workersLov identity records under DataSecurityPrivilege WlfLearningAssigneeByAdmin."
---

# Learning Audience Implementation Guidance

When this skill uses Core workbook parsing or Data Loader, select the
[Learning parser/session adapter](../learning-management-common/references/interactive-import.md#learning-parser-transport).
Retain the task's declared execution route and approval gates.

## FA pod release support

Supported pod release: **26.10 or newer**. Before pod-specific routing, setup
guidance or live work, apply [Learning REST/release support](../learning-management-common/references/pod-release-support.md).
Use the Environment Information skill for `releaseVersion` and `releaseName`;
compare the selected REST resources with the canonical map. Local explanations
and source preparation may continue without a pod lookup, with support unverified.
Release eligibility does not waive this skill's operation, privilege or approval checks.

Apply [combined setup and ESS approval](../learning-management-common/references/ess-follow-up-approval.md) to this skill’s declared one-time follow-ups. Include exact jobs in the final preview and continue automatically under that approval; honor setup-only and stop requests.

## Transport and pre-import checks

Read [Learning transport recovery and import checks](../learning-management-common/references/transport-and-import-checks.md) before
login, live lookup or import preparation, including direct invocation.
For import/upload, use the [live Learning Data Loader route](../learning-management-common/references/interactive-import.md);
it supersedes retired file-based handoff submission stages in this area.
Do not export solely for duplicate detection. Optional duplicate hints
are bounded and nonblocking; required identity and create-only guards
retain their task contracts. Use the same guidance for proxy recovery
and evidence-based post-import outcome reporting. After an accepted load, follow
[automatic Data Loader monitoring](../learning-management-common/references/data-loader-monitoring.md):
check every 30 seconds, announce how to stop, and require no extra status prompt.

## Failure handling

On input, catalog, access, transport, Fusion API or process failure, stop the
affected operation and record its stage, status, target, safe external IDs and
next action in the project run. Reconcile an uncertain upload or initiation
before any retry; a failed child must not be reported as a completed group.
Redact credentials, tokens, private person identifiers and attachment contents
from diagnostics and durable artifacts. Keep filled intake files in private
runtime storage, not the tracked repository or project workspace.

For Manage User Groups, include the
[post-upload navigation link](manage-user-groups.md#post-upload-navigation)
after accepted upload and initiation and in the final successful-load response.

## Purpose

Provides HCM Learning Management implementation guidance for the Learning Audience functional area.

## When to Use

Use this functional-area skill after Learning Management scope is confirmed and the project needs learning audience setup planning, baseline export, import sequencing, or validation checkpoints.

## Catalog Metadata

- Pillar: `HCM`
- Offering: `Learning Management` (`ORA_LEARNING_MANAGEMENT`)
- Functional area / Setup Object: `Learning Audience` (`ORA_LEARNING_AUDIENCE`)
- Membership and task order: [effective task hierarchy](../../../../knowledge/setup-task-catalog/effective/offering-functional-area-task-catalog.json)

The catalog-code alignment does not rename this folder or its canonical skill
ID, `hcm.learning-management.learning-audience`. Both tasks retain their
`CUSTOM_` task codes and existing Data Loader business-object mappings.

## Setup Tasks

1. [Manage Learning Audience Criteria](manage-learning-audience-criteria.md) (`CUSTOM_MANAGE_LEARNING_AUDIENCE_CRITERIA`)
2. [Manage User Groups](manage-user-groups.md) (`CUSTOM_MANAGE_USER_GROUPS`)

## Inputs

- `implementation_objective`
- `project_context`
- `learning_audience_scope`
- `learning_audience_requirements`
- `pm_user_group_intake_csv`: optional source for new user groups, using the
  task-local template and one visibility input, Administrator Visibility.
- `pm_user_group_members_csv`: optional companion source with one additional
  manager or participant per row, linked to a group CSV record.
- `pm_user_group_intake_xlsx`: optional workbook with Groups and Members sheets,
  linked by a user-defined Group Key. It includes Work Email person references
  and participant selection-method dropdowns with rule details.
- `pm_user_group_person_list_attachments`: optional private chat attachments
  explicitly registered by path for `file:<exact filename>` person-list inputs.

## Outputs

- `functional_area_setup_plan`
- `configuration_guidance`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`
- `pm_user_group_intake_template`: optional blank CSV in private runtime storage
  outside the repository; mapped source rows and filled files remain private.
- `pm_user_group_members_template`: optional companion people CSV in the same
  private storage.
- `pm_user_group_spreadsheet_template`: blank Excel workbook for the user to
  download and fill in; keep its filled copies outside the repository.

## User Group decisions and post-save processing

Apply explicitly typed person corrections to the identified member before
resolution; discard superseded references and earlier-target evidence. See
[corrected people and environment changes](references/user-group-decisions-and-processing.md#corrected-people-and-environment-changes).
Before the final Data Loader preview, present the conditional ESS proposal as
separate Learning Management context and explicitly obtain approval covering
the load and that follow-up in one question. Retain its operation/artifact binding in host memory; never
treat task-readiness waiver consent as data-load or ESS approval.

Read [participant choices, required title validation and ESS follow-up](references/user-group-decisions-and-processing.md) for every create/update/criteria-removal request. Intake returns participant choices; obtain or retain the explicit empty-create choice before preparing a manager-only group. Automatically check accessible group titles before preparing creates or renames using the bounded core-client GET adapter; reject duplicates and incomplete reads. See the reference for comparison policy, rename self-exclusion and collection-size limits. Include the exact conditional Reconcile User Groups follow-up in the setup approval preview. After automatic load monitoring and verified successful creation/update/criteria removal, automatically submit one immediate parameter-free job through core ESS when either manager or participant criteria are associated, including retained criteria on updates. Use EarHcmEss and the declared default job scope; no group-ID parameter is required. Retain the request ID and poll without resubmitting. Follow the linked procedure for approval binding, readback counts and batch handling.

## Implementation Notes

Both tasks use the flat metadata files above and share `ora-resource/` guidance.
Read [sources and input validation](ora-resource/ora_input_validation.md) for
the task contracts, [visibility defaults](ora-resource/ora_defaulting_rules.md),
and [dependency readiness](ora-resource/ora_dependency_readiness.md)
for the HCM Tool handoff. Catalog identity does not establish live provider
readiness or change the selected execution route and approval requirements.
Use the embedded guidance and public Oracle documentation for customer-facing
explanations. Implementation policies are not Oracle defaults or proof of
current tenant state; the customer does not need unavailable authoring sources.
Apply the request-specific readiness rules in ora_input_validation.md through
Task Hook. The complete registry does not require an authoring waiver for Person
or Analysis requests. Unsupported conditional operations remain blocked; evaluate
actual captured rows, live metadata and manager safeguards before approval.
When asked to download a fill-in spreadsheet for Manage User Groups, generate
the [PM spreadsheet template](manage-user-groups.md#download-a-fill-in-spreadsheet)
through `user_group_intake.py write-spreadsheet`. Review the local dry run, write
to a new private Downloads directory and return the resulting file link. This
blank template requires no Fusion login, live metadata or completed creation
prerequisites. Read the completed workbook with `read --input <file.xlsx>`;
register each supplied chat file with a repeatable `--attachment <private-path>`.
Match only an exact registered basename; never search the filesystem for files.
The optional Changes tab supports Add/Remove of Manager or Participant criteria
on an existing group, using its Group Number or Group ID. Add rows identify a
person; Remove rows identify either a person or an exact Criterion ID. Keep
creation input tabs empty when submitting Changes. The reader returns
`requires_live_resolution` with `change_requests`, not loader rows. Resolve the
parent, person and role-specific criterion through the existing update/removal
workflow, reject duplicate/conflicting resolved targets, and enforce the last
manager safeguard against the complete proposed batch. Technical URL keys are
derived by the skill. Present the exact Data Loader preview and use the existing
polling, readback and conditional reconciliation continuation. Use the [Changes workbook mapper](references/changes-workbook-mapping.md)
to prepare resolved rows through `user_group_changes.prepare_spreadsheet`.
Participant additions include all six selection methods; list/Analysis inputs
use Selection Method and Details. Existing filtered lists require separate
source-mapping evidence. This tab does not offer root deletion, arbitrary field
PATCH or creation of new filtered-list definitions.
Retain Groups/Manager/Participant associations through Group Key. New templates
have a Manager sheet with Group Key, Person ID, Name, Person Number, Work Email
and Username; require at least one identity value per populated manager row. Pass the full person alternatives object to person_lookup.py; try populated columns left to right, advance only on no match, stop on the first verified match and do not query later columns. Ambiguity, candidate selection and lookup errors stop fallback.
Name uses partial_name discovery with explicit candidate confirmation and fresh
ID verification. The Participant sheet has Group Key, Selection Method and
Details, retaining the six verified participant choices. Role is determined by
the sheet, not a dropdown. Resolve people through the declared Audience identity
workflow before preparation. Never guess whether a Participant Person value is
an ID, number, name or username; establish its identifier type first.
Include a separate Examples tab with synthetic rows and filling instructions;
exclude it and Instructions from intake and imports. Earlier Members workbooks
retain their original semantics; reject mixed legacy/new layouts. Report errors
and expanded-row provenance against the original sheet and physical row.
Worker assignments filtered list and
Learning assignments filtered list each require one or more comma-separated
filtered list names in Details. Derive each Rule Name from that list's matched
Name; do not ask for or add a separate Rule Name input in the current workbook.
The confirmed Worker assignments selection lookupCode is ORA_HCM_LIST; the
captured Learning assignments code is ORA_LEARNING_RECORD_LIST. Keep the code
with its corresponding finder and participant role; neither code resolves a
specific list's sourceId.
Older workbooks with a supplied Rule Name keep their original semantics. Split names into
distinct participant inputs with stable row and entry provenance. After XLSX
submission, validate each name using the corresponding target hcmLists finder
through scripts/filtered_list_lookup.py and the shared core REST client. Require
complete pages, one exact match in the correct Subscriber/ObjectName scope,
Active Y and ListId; keep ListId as lookup evidence until the payload mapping
is verified. A supplied read-back example confirms that a Learning assignments
filtered list participant returns ORA_LEARNING_RECORD_LIST with a decimal-string
sourceId and sourceDisplayName, but it does not prove that hcmLists ListId is
sourceId. Verify that relationship on the active target and against the live
loader schema before preparing this source type; never reuse example IDs,
environment paths or runtime versions. For Participant Person number list and
Person work email list, Details accepts either inline values separated by
newlines, commas or semicolons, or `file:<exact filename>` naming a registered
chat attachment. Do not mix inline values and a filename in one cell; different
Members rows may use either mode. Accept UTF-8 TXT with one value per line, or
one-column CSV/XLSX with the required `Person Number` or `Work Email` header for
the selected method. XLSX must have one worksheet and text identifiers without
formulas. Apply the format, path, file-size and expansion limits in
[person-list intake](manage-user-groups.md#expand-person-lists-from-inline-values-or-chat-files).
Preserve zeros, email case, group ownership and workbook/attachment checksum
and entry provenance. Changed attachment content requires fresh resolution.
Resolve every entry separately as person_number or email on the selected
target. Reject empty entries and resolve all errors and duplicate identities
across inline/file sources before preparing the load. Keep each selected list
as one participantCriteria POST plus a native FILE attachment. Preserve
ORA_PERSON_LIST or ORA_PERSON_EMAIL_LIST and omit generated sourceId.
Use user_group_person_attachment.prepare_children with complete target-bound
per-member results and the current Core schema;
see [participant person attachments](references/participant-person-attachments.md).
For intake without lists, prepare_intake_children remains the direct-person
and Analysis preparation helper. During group preparation, use the live registered
parent user-key mapping: current import-key registrations share
`LearningOrganizationImportKey` between each new parent and its criteria, while
older title-linked registrations copy the owning parent's exact title. Use the
existing parent_ref association, never title matching, to choose the parent. Follow the
[child-title preparation rules](manage-user-groups.md#automatic-single-group-file-preparation)
for conflicts, missing titles and live-schema validation. For Analysis report criteria, map the exact
report name in Details to participantCriteria with sourceType ORA_ANALYSIS
and reportName, under the declared payload contract. Do not require or invent
a sourceId, report-ID lookup or person lookup for that criterion. The reader
retains these as analysis_criteria; the helper includes them alongside resolved
people. Validate reportName against the selected live loader schema before
publication. Existing filtered-list criteria require the declared target-bound
list lookup and verified ListId-to-sourceId mapping; missing evidence blocks only
the affected criteria. Creating or changing filtered-list definitions is a separate
unsupported operation in this skill. Account for every input entry; do not omit rules,
guess IDs or expand reports or filtered lists into people.
When current dropdown choices are requested, follow the task's independent
read-only LOV discovery route; this does not authorize group creation.
For explicitly requested CSV intake, use the
[task-local CSV template and reader](scripts/user_group_intake.py) described in
[Manage User Groups](manage-user-groups.md#pm-group-intake-csv). This CSV contains
only Title, Description and Administrator Visibility, with Title required per
populated record. The companion `user-group-members.csv` accepts Group Row,
Role, Identifier Type and Person, one person per row. Collect manager
and optional participant references there or in chat, retaining each person's
role and intended group. New groups require at least one explicitly supplied,
resolved manager. Do not infer or add the logged-in or session user; include
that person only when the user supplies them as a manager. Participants may be
empty. Its single Administrator
Visibility input maps to `visibilityAdministrator`. Raw core
loader samples remain technical references for final artifact preparation;
their ESS and response-only Meaning columns are not additional PM questions.
For a new POST, default omitted, null or blank `visibilityESS` to `ORA_NONE`
on every target without asking for default authorization. Validate that code
against the current target lookup, preserve explicit values, and preserve
omitted PATCH fields as described in [defaulting rules](ora-resource/ora_defaulting_rules.md).
For manager and participant identity, the task's person adapter supports name,
PersonId, person number, exact work email and exact Username. It shares Learning
Resources' candidate-selection semantics, with an Audience-specific
`workersLov` finder that searches `WorkEmailAddress` under
`WlfLearningAssigneeByAdmin` for names, numbers, IDs and work emails. This does
not change Learning Resources or CAP; instructor eligibility and existence
checks do not apply to this identity step. See
[person lookup guidance](manage-user-groups.md#create-update-and-duplicate-review).
The separate source template does not establish CSV import support, satisfy
the ESS lookup-validation gate, or authorize submission. Preserve the selected
Data Loader validation and approval workflow.
Track token usage for any generated project artifact or skill-run record using
the manifest policy.

See [request-specific readiness evaluation](references/readiness-profile-authoring.md)
when adding or changing supported operation rules.

## Maintain existing managers

For explicit manager replacement or removal, follow [manager maintenance](references/manager-maintenance.md). Validate the final set, add and verify replacements first, and block only removals that leave zero managers. Use only the guarded Data Loader managerCriteria DELETE workflow, with fresh manager readback before each separate removal load. Generic manager membership-changing PATCH/DELETE workbook rows must not bypass that guard.

## Registration validation for existing User Groups

Keep database surrogates separate from URL-only keys. The returned opaque
learningOrganizationItemKey is not a numeric learningOrganizationId. Require
that key to survive the generated template as String on every row whose URL
uses it, with payload exclusion and verified parent linkage. Registration persistence and
Data Loader attribute exposure are separate checks. Follow the temporary
Mandatory on Create workaround and blank-key creation guidance in
[Existing-Parent Criteria Loads](manage-user-groups.md#existing-parent-criteria-loads)
only when needed by the target registration. The F4 creation, manager addition
and manager/participant removal loads succeeded after the registration correction;
this does not establish support on other pods. Recheck published metadata and
creation correlation before loading on each target.
Preserve LearningOrganizationImportKey for new-parent/criteria linkage and the
criteriaId child identities. No registration mismatch permits direct REST writes.

Before preparing existing-group criterion rows, run the registration preflight
documented in [Existing-Parent Criteria Loads](manage-user-groups.md#existing-parent-criteria-loads).

## Dependency ownership and audit names

The HCM dependency audit uses the names in the first column. Resolve them to
the current owners below; legacy names are not additional executable skills.
Only dependencies required by the selected, supported operation apply. Provider
availability alone does not authorize an operation outside the declared task contract.
The task-rule registry is complete; evaluate request-specific evidence rather than
requesting a blanket readiness waiver.

| Audit dependency name | Current owner | Use and boundary |
| --- | --- | --- |
| `hcm.hcm-tool.hcm-filtered-lists` | Unavailable provider | No matching provider skill exists in this repository. Creating or modifying filtered-list definitions remains blocked pending an HCM Tool provider. Existing-list User Group criteria use the declared list lookup and independently verified sourceId mapping. This dependency does not block direct-person or Analysis criteria; do not substitute a generic REST mutation. |

## Participant person-list attachments

For Manage User Groups, Person Number List and Person Work Email List creation
uses the native participant criterion plus person attachment Data Loader flow in
[participant person attachments](references/participant-person-attachments.md).
Retain the selected list type; resolve every entry before preparing one file per
source rule. Direct inline FileContents execution is not qualified after a
document-handling failure; establish the supported Data Loader document-processing
contract before another live create. Use current metadata and normal Core approval.

A user may explicitly select a separate REST document transfer followed by a
tracker-only Data Loader load; use the receipt-bound deferred trial described in
[participant person attachments](references/participant-person-attachments.md#explicitly-selected-deferred-transfer-trial).
This is a distinct route with its own immutable transfer approval; never treat
it as Data Loader-only or select it silently after a failed inline upload.

## Names for managers and participants

Accept a person's full or partial name for either role, including the plain
`Name` label and `kind: name` alias. Search with the existing name resolver,
select the matching candidate and freshly verify PersonId before adding the
resolved person to the requested role. Resolve ambiguity with candidate selection;
report no match or invalid identity rather than requesting a different identifier
as routine intake. For untyped Person Details, offer Name as an identifier choice.


## Existing filtered-list mapping (v1)

Apply the [source-backed filtered-list contract](references/filtered-list-source-contract.md). It supersedes
older statements below or above that ListId-to-sourceId equivalence is unknown
or requires independent per-run proof. Resolve the unique active list on the
selected target, then map sourceId=ListId through the shared preparation helper.
Use the target-observed versioned resources or runtime hcmLists collection.
Preserve all live schema, registration, duplicate, approval and readback checks.
