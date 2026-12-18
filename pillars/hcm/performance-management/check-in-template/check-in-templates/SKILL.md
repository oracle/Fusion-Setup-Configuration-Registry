---
skill_id: "hcm.performance-management.check-in-template.check-in-templates"
name: "Check-In Templates Setup Task Guidance"
description: "Provides task-specific setup guidance for Check-In Templates under the Check-in Template functional area."
layer: "pillar"
pillar: "HCM"
offering: "Performance Management"
functional_area: "Check-in Template"
functional_area_code: "ORA_CHECK_IN_TEMPLATE"
task_code: "ORA_MANAGE_CHECK_IN_TEMPLATES"
task_name: "Check-In Templates"
parent_skill_id: "hcm.performance-management.check-in-template"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "hybrid"
owner_team: "HCM performance management pillar team"
version: "0.2.6"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "check_in_configuration"
  - "task_context"
  - "fusion_environment_context"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
  - "data_load_execution_result"
depends_on:
  - "core.fusion-api.apps-common.lookups"
  - "hcm.performance-management.performance-management-common.manage-administrator-profile-values"
  - "hcm.benefits-configuration.benefits-eligibility.eligibility-profiles"
  - "hcm.hcm-tool.questionnaire"
  - "hcm.hcm-tool.profile-types-and-content-section-configuration"
  - "shared.setup-export.task-level-export"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/performance-management/check-in-template/check-in-templates/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/performance-management/check-in-template/check-in-templates/current/"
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
  - "Delegates source validation and captured-session preflight to core.data-loader."
  - "Only after core session approval, delegates one native FSM ZIP upload and import initiation to core.data-loader."
required_privileges:
  - "Target environment, Run Book, metadata and FSM upload/import access required by the selected core.data-loader route."
---

# Check-In Templates Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Check-In Templates` under `Check-in Template`.

## Setup Task Skill Contract

- task_code: `ORA_MANAGE_CHECK_IN_TEMPLATES`
- task_name: `Check-In Templates`
- parent_skill_id: `hcm.performance-management.check-in-template`
- pillar: `HCM`
- offering: `Performance Management`
- functional_area: `Check-in Template`
- functional_area_code: `ORA_CHECK_IN_TEMPLATE`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Check-In Templates` under `Check-in Template`.

For a request to create a questionnaire, route directly to the existing
[HCM Tool Questionnaire workflow](../../../hcm-tool/questionnaire/SKILL.md).
Do not require a Check-In content lookup, semantic context, or template import
as a prerequisite to that workflow. The association checks below apply only
when creating or changing a Check-In template that uses the questionnaire.

Route an eligibility-profile-only creation request to
[Eligibility Profiles](../../../benefits-configuration/benefits-eligibility/eligibility-profiles/SKILL.md)
and a profile-value-only request to
[Manage Administrator Profile Values](../../performance-management-common/manage-administrator-profile-values/SKILL.md)
before Check-In input validation. These requests need no template selector,
template semantic context, or Check-In archive.

For every user-facing Check-In Template answer, clarification, plan, preview,
validation finding, or result, use the exact attribute labels in
[Check-In Template UI labels](references/ui-labels.md). Preserve the UI's
wording and capitalization, including **Worker**, **Manager**, and **Create
meeting invite**. Qualify repeated labels with their displayed role or section,
such as **Worker — Enable mark as done**. Interpret synonyms in the request,
then use the UI label when discussing the setting; preserve quoted source text
and user-supplied record names. Keep technical keys unchanged in CSV, JSON, and
code. In prose, include a technical key only when needed for an explicitly
technical explanation, alongside the UI label. For an unconfirmed UI mapping,
state the gap instead of inventing a label. Translate internal validator
findings into this wording before presenting them to the user.

For business-design reviews and standalone samples, follow the
[Approval preview](references/approval-preview.md). For a live Data Loader
approval, display the session Markdown verbatim as specified below; do not
replace it with a separate configuration approval. Present a clear
list or Markdown table directly in the response using exact UI labels and
role/section context. For creation, summarize proposed settings and defaults.
For updates, show current and proposed values for every changed field, including
clears and dependent resets; summarize relevant unchanged settings concisely.
Use ordinary value descriptions without recreating UI controls, columns, or
field order. Do not generate an HTML preview file unless explicitly requested.
Derive actual confirmations from the validated final data and target evidence;
a false flag alone does not establish that a control is disabled. Present
business-design detail before the final session approval; it does not authorize
loading or add a second approval gate. Clearly label sample-only previews as
illustrative; those requests need no Fusion operation or approval.

Begin from the requested workforce outcome, not Fusion setup terminology. Accept requirements from the user's prompt, the conversation, or a supplied document; no BRD label or attachment is required. Extract population, participants, cadence, discussion content, questionnaire intent, and annual-performance relationship before asking for configuration fields. Ask only for a business decision that cannot be safely inferred or resolved from the established pattern.

Apply the [Performance Management](../../SKILL.md) Infer First Intake Policy. For a Check-In Template, carry stated population, manager roles, create/delete permissions, discussion topics, and recurring intent directly into the plan. Distinguish template fields from related integrations, security, retention, campaign, notification, and reporting work. Do not ask for Fusion IDs or codes when the task can resolve them through its declared lookup.

For a recurring monthly or quarterly request, plan the resolved Touchpoints template type unless the requester explicitly says the check-ins are annual-performance-process-only or the stated requirements conflict. Cadence itself is an operating practice, not an additional Check-In Template configuration field. Preserve a separately stated annual-document or review-period relationship; it does not by itself require asking the requester to reclassify a recurring template.

Treat every dependent-field rule in [Defaulting Rules](ora-resource/ora_defaulting_rules.md) as a non-bypassable data invariant. A request, instruction, approval, or import artifact that asks to retain a contradictory dependent value is invalid; normalize the dependent value when the rule prescribes a reset, then reject the payload if any invariant remains unsatisfied. Do this before preview, approval, or any mutation.

## Requirements and Conditional Dependencies

### Owning workflow handoffs

Reference lookup and prerequisite creation are different operations. Resolve
existing questionnaires and eligibility profiles through the declared reference
lookups. Missing, ambiguous, invalid, or unreadable references do not authorize
creation. When creation is explicitly requested, delegate to the owning
Questionnaire or Eligibility Profiles workflow; do not build its payloads here.
Keep the target environment, project context, exact requested name/content or
population, and the consuming template/role unchanged.

For eligibility creation, pass the selected end-user `fusion_elpro_setup_xlsx`
when supplied. The provider owns its workbook intake, supported runtime,
catalog/preflight checks, Benefits Plan Copy preparation, approvals, execution,
and result. If no workbook is supplied, follow its intake requirement; do not
generate or import sample profiles or infer criteria from a name. Preserve
Performance usage and the requested population through the provider's supported
contract. Do not fold Plan Copy or Questionnaire HDL into the Check-In FSM ZIP.
An unavailable provider route/runtime or approval is a dependency blocker, not
permission for a browser, direct REST write, or alternate loader.

After verified provider completion, resolve the exact resulting profile through
`resolve_check_in_eligibility_profile` before binding its CHECKIN association and
requested Required flag. An accepted job or generated archive is not completion.
On partial success, preserve the created prerequisite and report the pending
template; do not recreate, delete, or automatically retry it. Provider approvals
remain authoritative; template approval does not authorize prerequisite writes.

### Conditional profile options

Use the PM [Manage Administrator Profile Values](../../performance-management-common/manage-administrator-profile-values/SKILL.md)
task for effective reads and any explicitly requested profile changes. Apply
`resolve_check_in_feature_profiles` only to the selected type/features:

- Touchpoints templates require effective `ORA_HRE_ENABLE_TOUCHPOINTS=Y`.
- Performance templates with enabled feedback, competency, or skills topics
  require effective `ORA_HRA_PERFORMANCE_DOCUMENTS_AND_GOALS_REDWOOD_ENABLED=Y`.
  This is not a blanket prerequisite for goals-only Performance templates, nor
  a Redwood requirement for Touchpoints based solely on their type.
- Specific non-Team-Sync Touchpoints manager selections must satisfy
  `ORA_HRE_SUPPORTED_MANAGER_TYPES` as well as `PER_SUPERVISOR_TYPE`. The profile
  contains `ALL` or a comma-delimited code list; it is not a Boolean. Preserve
  an explicit All manager types selection; do not expand or narrow it silently.

Missing, ambiguous, stale, wrong-target, or unreadable effective evidence leaves
the applicable dependency pending. Do not infer N, use a configured site value
as effective-session proof, or enable a profile automatically. A requested
change follows the owner task's preview/approval and fresh effective readback
before the Check-In workflow resumes. After a session-sensitive change, report
pending re-login/readback rather than assuming an immediate effective value.

`SkillsDiscussionTopicDisplayFlag` and `CompetencyDiscussionTopicDisplayFlag`
in the UI are capability results, not profile option codes. They do not replace
the existing section/subscriber configuration checks and do not authorize an
additional UI ADF action or browser lookup.

Read the six task resources directly from this skill's `ora-resource/` folder
and its `ora_rule_registry.json` before preparing data. These local paths do
not depend on shared resource discovery.
Record each extracted requirement with its source reference, global or
per-template scope, participant roles, resolved field mapping, and whether the
value is explicit intent or a disclosed default. A template-specific exception
overrides an inherited requirement only when the source states that exception.
Do not use a comparator's disabled flags to discard an applicable requirement.
The agent supplies trace references such as `conversation:user-message` for
conversation intent or a safe document locator for document input. Do not ask
the user to provide `source_ref` or other technical trace identifiers.

When no template name is supplied, propose a unique population-and-purpose name
such as "People Team Goal Check-In" or "Organization 1:1 Check-In". Keep an
explicit user name and stated manager roles; do not substitute generic labels,
change participants, or infer all manager types from missing technical codes.
All-manager-types scope is permitted only when reviewed intent explicitly
accepts it. Resolve a named manager relationship through the declared provider;
if authorized context cannot resolve an omitted or ambiguous relationship,
retain the missing scope as a genuine business decision instead of broadening it.

Preserve attachment and transcript upload/storage, authorized viewing, manager
locking, open-document response editing, discussion notes, retention, and
runtime record fields as their own requirement/verification work items. Resolve
their supported native capability or responsible process/security owner before
claiming the requested outcome. Uploading a transcript does not select generated
transcript capture; notes about selected topics do not independently enable a
general discussion topic. Do not invent CSV flags for these behaviors.

Explicit automatic Outlook creation, updates, cancellations, or synchronization
means `CalendarInviteFlag=Y` for every applicable template. Do not ask whether
the user wants ICS when automatic behavior is already stated. An enabled
template flag does not prove that the integration works. Conditionally invoke
[Manage Administrator Profile Values](../../performance-management-common/manage-administrator-profile-values/SKILL.md)
to resolve the effective `ORA_HRA_REAL_TIME_CALENDAR_INTEGRATION_OPTION` value
and its authoritative meaning; accept `Microsoft 365 Calendar` or the legacy
`Microsoft Office Calendar` label, without guessing a raw code or rewriting
the returned meaning. If it differs, present the exact profile, environment, level,
current value, and resolved desired value and offer its supported approved
update. A profile mutation needs the owning workflow's exact-target approval and a
fresh effective readback before resuming. Otherwise retain the intended flag in
the blueprint and hold the calendar-enabled import.

Track the related Office365 integration work separately using Oracle's
[real-time Office365 integration setup](https://docs.oracle.com/en/cloud/saas/readiness/hcm/26c/tama-26c/26C-talent-mgmt-wn-f49536.htm#Steps-to-enable-and-configure).
Hand off AI Agent Studio setup, Entra registration and consent, Office365 tool
authorization, required profiles, and role access to the responsible integration
owner. There is no declared automated Office365 owner skill in this route;
do not invent one or an endpoint. Missing external setup may permit a correctly
configured template import after the calendar profile gate passes, but blocks
functional automatic-sync readiness. Report worker opt-in, both attendees,
update/cancellation behavior, and sync-failure feedback as functional checks
when the requirements specify them.

Supplied question text/options or an explicit existing-questionnaire name or ID
selects structured questionnaires; do not ask for roles or mutual visibility
already stated in the source. For a named or identified existing questionnaire,
use the declared provider's read-only lookup first. Require exactly one eligible
current, active target candidate matching every supplied name, ID,
and subscriber selector, then read its complete questions, response types/options,
and scoring.
Do not ask the user to retype that existing content. If question content is also
supplied, it must match the candidate's readback exactly. Freeze the selected
identity and complete readback content in the preview context. A similar name
or an unverified name assertion is insufficient. For an
enabled role, default its `ShowMarkAsDoneForWkrQstnrFlag` or
`ShowMarkAsDoneForMgrQstnrFlag` to `Y`. Independently default
`MgrCanViewWkrQstnrFlag=Y` for an enabled worker questionnaire and
`WkrCanViewMgrQstnrFlag=Y` for an enabled manager questionnaire, subject to
explicit privacy restrictions. Enabling both roles therefore defaults both
visibility flags to `Y`. `HideWkrQstnrUntilWkrMarksAsDoneFlag` and
`HideMgrQstnrUntilMgrMarksAsDoneFlag` govern delayed disclosure and default to
`N`; they do not enable the Mark as Done action. Role enablement does not imply
scoring. An optional questionnaire without selected content or an existing
questionnaire reference remains off.

Worker and Manager identify the intended template assignment slots, not a
separate Oracle questionnaire eligibility property. Do not require a
`role_valid` flag or inspect browser selectors to establish an additional role
classification. Use `resolve_role_questionnaire` for template association and
reuse current approved target export/readback evidence from the Questionnaire
workflow. When required association evidence is missing, follow that workflow's
existing [post-load readback boundary](../../../hcm-tool/questionnaire/references/sequential-dat-upload.md#request-contract),
including its source-selection and approval gates; do not invent a provider
resolver or a browser fallback. Missing evidence holds the template association,
not the separate questionnaire creation request. A generic LOV name, local DAT,
or accepted load request alone does not establish complete association readiness.

If a referenced existing questionnaire is missing, keep its role defaults in
the safe plan and report the unresolved lookup. Disambiguate multiple matches;
do not create a questionnaire from a name alone. Request content only if the
user actually wants a new questionnaire after lookup fails.

For explicitly requested questionnaire creation, invoke the existing
[HCM Tool Questionnaire](../../../hcm-tool/questionnaire/SKILL.md) workflow with
the supplied questions, role intent, and response options without first trying
to satisfy Check-In association checks. For template requirements that supply
questions without an explicit create request, resolve reuse first; route any
requested new questionnaire to the same provider. That provider owns
reference resolution, live HDL metadata, any required Question Library or
Questionnaire Template dependencies, preparation, validation, and the current
`core.data-loader` approval and execution workflow. Do not implement these steps
in Performance Management or add a second approval for the same action. Return
the provider's actual result for a questionnaire-only request. If a Check-In
association was also requested, resume Check-In reference resolution using the
provider result and its selected evidence route. Never associate a guessed
questionnaire, claim creation from DAT generation or accepted initiation alone,
or fold questionnaire creation into the Check-In FSM archive.

When **Skills in Skills Center** is selected, use this pillar's GET-only
prerequisite lookup described below. Configuration of a missing prerequisite
remains owned by
[Profile Types and Content Sections](../../../hcm-tool/profile-types-and-content-section-configuration/SKILL.md).
Require one and the same active Person `Skill` section to have both resolved
Performance Management and Skill Center subscriber assignments. The intersection
must use the same section identity; catalog presence or two different sections
does not satisfy it. A full Profile Types export is not required when current
section and subscriber GET responses establish this relationship. For
undifferentiated skills discussion, disclose
the business-intent default `DevelopedSkillFlag=Y` and
`DevelopingSkillFlag=Y`; honor a source that narrows the category. Do not emit
the transient UI `includeSkillFlag` as a CSV column. Bind the actual export
header mapping to source evidence. A missing section/subscriber intersection
holds skills-enabled import while the safe blueprint and provider proposal
continue.

### GET-only Skills prerequisite lookup

This is a Performance Management prerequisite read, executed through the
unchanged `core.fusion-api.rest-api-client`. It does not invoke the owning
provider's create/import workflow or its restricted standalone verification
helper. No profile section, subscriber assignment, or existing reference is
changed by this lookup.

1. Bind the reads to the selected target environment. Get
   `/hcmRestApi/resources/11.13.18.05/describe.openapi` with
   `metadataMode=minimal&resources=talentProfileTypes`. Require collection GET
   operations for `talentProfileTypes`, `contentSections`, and the section's
   `subscribers`. A `partialDescriptionForCatalogOpenAPI` response can contain
   schemas and links but no `paths`; follow its same-target metadata references
   to the complete API definition before judging capability. Inspect the
   referenced section/subscriber response schemas for their actual fields.
2. Read `/talentProfileTypes/1` under the same REST base and require the exact
   `ProfileTypeId=1`, `ProfileTypeCode=PERSON` identity. Resolve **Skill** from
   `contentTypesLOV`, preserving its actual content-type ID and `ContextName`.
   Resolve **Performance Management** and **Skill Center** from
   `talentProfileSectionSubscribersLOV`, retaining their actual codes and IDs.
   Require unique, authoritative meanings; never copy IDs from another target.
3. Fully paginate `/talentProfileTypes/1/child/contentSections`. Use the plain
   collection: `findPersonSections` excludes the public Skill section. Select
   rows with the exact resolved Skill content-type ID and `ActiveFlag=true`.
   An inactive, missing, or null active flag does not establish readiness.
4. Fully paginate each selected section's `/child/subscribers`. Use the
   section identifier returned by that parent's collection, and retain any
   resource key returned by Fusion when addressing an item. Resolve each
   actual assignment to its subscriber catalog identity. Require both target
   subscribers on one section, rather than combining separate sections or
   treating global catalog presence as an assignment.
5. Produce current target-bound evidence with `source_type=profile_types_rest`.
   Include `rest_evidence` with the verified Person ID/code, `owner_resource`,
   the returned `owner_resource_key` when present, `sections_resource`,
   `sections_pagination_complete`, the resolved
   `content_type_id`/`content_type_context_name`, and true
   `content_type_verified`, `subscriber_catalog_verified`, and
   `capabilities_verified` checks. Each `section_subscriptions` row records
   `active=true`, its Person/content-type IDs, complete `subscriber_codes`,
   the returned `section_resource_key` when owner keys are recorded, exact
   `subscribers_resource`, and `subscribers_pagination_complete=true`. Returned
   keys must match their numeric IDs and the same enterprise. The owner path
   may use its verified numeric alias; the subscriber path preserves the
   recorded section key. Store each section once. Preserve source responses, hashes, request paths,
   and pagination evidence in temporary storage; record only a sanitized
   summary in the project. Continue to bind `export_mapping` to the actual
   Check-In candidate ZIP and its native Skills headers.

Failed, ambiguous, incomplete, stale, or wrong-target reads leave the
prerequisite unverified. They do not establish that Skills is disabled and do
not authorize an export or a prerequisite mutation. Existing authoritative
export evidence remains usable when it explicitly proves the same active
section and assignments. An unrelated Profile Types export failure must not
invalidate a complete, current GET-based proof. Report that export failure
separately; do not claim its underlying data has been repaired.

## Local Semantic Validation

For blueprint and completed-outcome checks, run
`scripts/validate_check_in_configuration.py --input <context-json> --stage <stage>`
with `planning` or `functional`, respectively. Import uses the pillar-owned gate
below, which invokes the same validator against the exact archive and reference
evidence. A standalone `import` check is also available for diagnosis; it does
not produce an approved loader handoff. The offline validator exports
`normalize_requirements(requirements)` and
`validate_final_data(context)`; it reads supplied evidence and performs no
Fusion calls or prerequisite writes. Its versioned contract is described in
[Design Enforcement](ora-resource/ora_design_enforcement.md#semantic-validation-contract).
Record other explicit native template intent in each template's `template_fields`
as field-level `{value, source_ref}` entries, using the validator's supported
native names and types. This covers stated create/delete permissions, selected
goal/topic flags, manager policy, and comparable supported fields. Complete the
remaining routed type, eligibility, date, status, review-period, and runtime
capability checks separately; the local validator covers its declared semantic
subset and does not establish full requirements conformance alone.

### Diagnostic redaction

Follow the [Error Handling Guidelines](../../../../../governance/error-handling-guidelines.md)
before displaying or persisting diagnostics, including delegated-provider
errors, exception messages, logs, validation results, and skill-run records.
Redact credentials, passwords, authorization headers, cookies, access/refresh
tokens, token-cache contents, client secrets, private keys, tenant secrets,
wallet data, and full base64 payloads. Never print or persist these values in
diagnostic output, including temporary diagnostic files.

Remove sensitive customer and employee details, questionnaire content/answers,
and raw source or target-readback payloads from diagnostics. Summarize API errors
and process logs rather than copying their raw bodies. Retain the failure class,
stage, safe environment identifier, TaskCode, HTTP status, endpoint path without
sensitive URL values, ProcessId/requestId/ECID when available and safe, and the
recommended action. If content cannot be reliably redacted, withhold it and
report the diagnostic limitation without exposing the original content.

Persist only sanitized requirement summaries, statuses, and safe evidence
references in the project workspace. Live loader hashes and approval state
remain in session memory, not project artifacts. Keep raw customer source,
question content, target readback/evidence, and sensitive environment values in
approved external storage or temporary locations permitted by AGENTS.md.
Never put customer examples or credentials in this skill or tracked artifacts.

### Pillar-owned import gate

Use `scripts/check_in_import.py --interactive-session` for Check-In loads.
It extends the unchanged core Data Loader session with the local semantic gate;
core still owns capture, source validation, Task Hook rules, preview, approval,
expiry, upload and initiation. Do not invoke the generic loader directly for
this task: it does not independently enforce the Check-In semantic subset.

First complete the routed project/catalog/dependency preflight and prepare the
reviewed import-stage configuration. The context is input, not an approval
artifact. Keep its customer content in approved untracked storage. Start one
persistent process from the repository root:

```text
python3 -B pillars/hcm/performance-management/check-in-template/check-in-templates/scripts/check_in_import.py --interactive-session <native-fsm.zip> --check-in-configuration <context.json> --task-context <task-context.json> --task-name "Check-In Templates" --sequence <selected-sequence>
```

Use the existing core environment arguments when needed. This route accepts one
native FSM ZIP, which may contain multiple reviewed templates; it does not
support mixed-source batches or DAT/CX mapping overrides.

1. Retain the same process/PTY handle and its open stdin/stdout connection.
   Core captures the native ZIP, target configuration and task plan once. The
   pillar captures the semantic context and evaluation time once, checks the
   selected Check-In task, and binds them into core's execution-plan digest.
2. At `awaiting_task_rules`, read the returned execution guide and rule
   resources, execute their applicable nodes, and send the ordered `rules`
   command. Use the returned captured data, never reread source files. The
   pillar validates its captured native ZIP and supplied prerequisite evidence
   before accepting rules or producing a preview. Passing caller assertions or
   a readiness override cannot waive a semantic error or missing guidance.
   Semantic warnings are retained in the design rule result.
3. Send `preview`. Display core's Markdown verbatim and await the existing
   workflow's user approval. Send `approve` with that pending `previewId`
   through the same connection. There is no second pillar approval command.
   Core verifies the complete captured execution plan and preview before its
   single upload/initiation attempt.
4. Requested changes require `cancel`, corrected inputs, a new session and
   fresh approval. Later disk edits cannot change the retained load. Lost
   handles, EOF, cancellation or expiry require fresh validation and approval;
   never replay a saved receipt or old affirmative into a new process.
5. Return core's accepted-initiation report. Do not automatically poll.
   A later requested status/functional check follows its declared route.

Read [core Data Loader](../../../../../core/data-loader/SKILL.md) and its
[session protocol](../../../../../core/data-loader/references/session-protocol.md)
before starting. Do not persist session snapshots, preview/approval JSON,
execution hashes, or generated load payloads. The former `build-preview`,
`approve-preview`, and `verify-archive` commands fail closed with migration
guidance; they cannot authorize a load.

For live import, `target_environment` must equal the canonical selected
Run Book server and `archive.sha256` must match the captured native ZIP.
Requirements, evidence, assessment time, native bytes, target and rule results
are bound in the in-memory execution plan/preview. The semantic assessment
retains its original evaluation time within the session's expiry window;
approval does not perform target rereads or repeat prerequisite workflows.

For functional-stage validation after import, use a fresh target export or a
current readback-derived native CSV archive containing the actual resulting
template rows. Bind its new digest and source evidence to the same target and
reviewed intent through `archive.provenance` with kind `target_export` or
`target_readback` and current verified source/time/environment evidence.
Reusing the original import payload cannot prove post-import
state or functional readiness. The integration owner must also verify the
requested end-to-end Outlook behavior.

## Setup Task Metadata

- Task name: `Check-In Templates`
- Task code: `ORA_MANAGE_CHECK_IN_TEMPLATES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

The local manifest describes this task's FSM CSV capability. Before any routed
external operation, the selected task must also resolve uniquely in the active
central catalog with the required availability and CSV support flags. This
pillar does not add or override central catalog entries. If the task is absent,
disabled, or ambiguous, retain the safe blueprint and local validation report,
record a catalog blocker, and stop the affected export, live lookup, or import.
Request correction from the catalog owner through the established process;
do not fabricate catalog/task-context records or use a direct API as a bypass.

When those catalog and workflow prerequisites pass:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Evaluate the direct task-local resources and semantic validator, then validate
   reference data with `shared.validation.reference-data-validator`.
3. Start the pillar-owned `check_in_import.py --interactive-session` route above.
4. Evaluate its captured task rules, display the core session preview, and send
   approval to that same process; core submits the retained native archive.

Apply the offering-wide [CSV Import Guidance](../../csv_import_guidance.md)
when preparing an import archive.

Use this task metadata when invoking those skills:

- Offering: `Performance Management`
- Functional area / Setup Object: `Check-in Template`
- Setup task name: `Check-In Templates`
- Setup task code: `ORA_MANAGE_CHECK_IN_TEMPLATES`

## CSV Export Result Summary

After a successful export, inspect every `*.csv` member in the downloaded ZIP
or extracted folder. Count data rows only, excluding the header row, and exclude
non-CSV files. Include this in the final response with comma-formatted counts:

The ZIP contains **<total> total data records** across its CSV files.

| File | Records |
| --- | ---: |
| `<CSV filename>` | `<data-row count>` |




## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`
- `check_in_configuration`
- `task_context`
- `fusion_environment_context`

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`
- `data_load_execution_result`

## Implementation Notes

Use the parent functional-area skill `hcm.performance-management.check-in-template` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Post-import verification

After Fusion reports an import as successful, include this clickable verification link in the final result: [Open Check-in Templates]({restBaseUrl}/fscmUI/redwood/performance/checkin-templates/checkin-templates-search). Resolve `{restBaseUrl}` from the active target Fusion environment and remove any trailing slash; never hard-code an environment URL. The link lets the user verify the data and must not be opened automatically or used to imply an import succeeded before Fusion reports success.
