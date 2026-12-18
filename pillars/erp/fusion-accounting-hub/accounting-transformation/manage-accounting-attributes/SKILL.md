---
skill_id: "erp.fusion-accounting-hub.accounting-transformation.manage-accounting-attributes"
name: "Manage Accounting Attributes Setup Task Guidance"
description: "Search, validate, and maintain event-class accounting attribute source assignments for Manage Accounting Attributes. Use for application/event-class assignments and defaults, not Account Rules or assignments inside an individual Journal Line Rule."
layer: "pillar"
pillar: "ERP"
offering: "Fusion Accounting Hub"
functional_area: "Accounting Transformation"
functional_area_code: "ORA_FIN_ACCOUNT_TRANSFORM"
task_code: "XLA_MANAGE_ACCOUNTING_ATTRIBUTES"
task_name: "Manage Accounting Attributes"
parent_skill_id: "erp.fusion-accounting-hub.accounting-transformation"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "REST"
businessObject: "accountingAttributeAssignments"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "import"
execution_mode: "hybrid"
owner_team: "ERP fusion accounting hub pillar team"
version: "1.0.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "requested_operation"
  - "application_and_event_class"
  - "accounting_attribute_assignment_definitions"
  - "setup_data_source_or_artifact"
  - "target_fusion_environment"
  - "data_loader_request_id_or_ucm_content_id"
  - "execution_approval"
outputs:
  - "accounting_attribute_search_results"
  - "validated_assignment_definition"
  - "data_loader_artifact_or_preview"
  - "operation_result"
  - "verification_result"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "core.data-loader"
uses_core:
  - "core.data-loader"
  - "core.auth.fusion-oauth-authentication"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/fusion-accounting-hub/accounting-transformation/manage-accounting-attributes/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/fusion-accounting-hub/accounting-transformation/manage-accounting-attributes/current/"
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
  - "Reads supported Fusion REST references and registered Data Loader metadata."
  - "May create, update, or delete event-class attribute assignments through the approved core.data-loader workflow."
  - "Assignment-create requests also prepare the configured missing source mappings unless the user explicitly addresses that attribute."
  - "Fusion may propagate eligible inserted assignments to journal rule definitions and mark related journal entry rule sets incomplete."
required_privileges:
  - "Read access to the selected Accounting Attributes, application, event-class, and source resources."
  - "Access to the registered accountingAttributeAssignments Data Loader business object and the requested operation."
---

# Manage Accounting Attributes Setup Task Guidance

## Purpose

Manage the sources assigned to predefined accounting attributes for a subledger
application and event class. The writable resource is
`accountingAttributeAssignments`; `accountingAttributesLOV` is a read-only
catalog of attributes. Creating an assignment does not create an accounting
attribute definition.

The workflow uses read-only REST resolution, complete validation, then `core.data-loader` for
mutation preparation, approval, initiation, and later status. The task-specific
rules below replace Account Rules field rules; never reuse its value-type,
formula-origin, system-source, COA, or condition defaults here.

Source metadata establishes the design contract, not deployment or Data Loader
registration. Before a mutation preview, require current target metadata for
`accountingAttributeAssignments`, supported operations, and all required fields
and keys. A missing registration blocks the REST load route; do not substitute
direct writes or FSM import. Live execution has not been proven by this package's
authoring-time source checks.

## Preflight checks

Before external reads, confirm the active workflow selected this task, the target
environment and authenticated identity match that workflow, and the caller has
the required read privileges. Resolve application, event-class, attribute, and
source identities only as required by the selected intent; browsing does not
require mutation-only inputs or a loader template. Before a mutation preview,
validate the task/catalog identity, operation-specific privileges, current Data
Loader registration, writable fields and keys, complete applicable lookup
evidence, and task-local input, defaulting, design, and error-handling rules.
Run the mapping evidence checker where required and reconcile semantic rows with
the verified preflight's prepared archive records. Missing, ambiguous, incomplete, or
conflicting required evidence blocks the affected route.

Delegate source capture, validation, preview, approval, and submission to
`core.data-loader`. Its current preflight and approval contract is authoritative;
task validation does not grant mutation approval. A changed source, target,
mapping, or task context requires a fresh preflight and Task Hook validation and approval.

## Error redaction

Redact diagnostics and task evidence before displaying or persisting them.
Never print or persist credentials, access or refresh tokens, token-cache
contents, private keys, authorization headers or URLs, full encoded payloads,
or customer-sensitive response bodies. Exclude protected IDs, ETags, and opaque
navigation from task-node records. Report only the failure class, stage,
sanitized message, operation, safe environment reference, and external request
identifier when available. Keep necessary protected execution state within the
owning core service's approved storage or validated load workflow; do not copy it into
reusable skill files or project diagnostics. Follow
`ora-resource/ora_error_handling.md` for task-specific disclosure and recovery.

## Setup Task Skill Contract

- task_code: `XLA_MANAGE_ACCOUNTING_ATTRIBUTES`
- task_name: `Manage Accounting Attributes`
- parent_skill_id: `erp.fusion-accounting-hub.accounting-transformation`
- pillar: `ERP`
- offering: `Fusion Accounting Hub`
- functional_area: `Accounting Transformation`
- functional_area_code: `ORA_FIN_ACCOUNT_TRANSFORM`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `REST`
- businessObject: `accountingAttributeAssignments`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Support attribute browsing, scoped assignment searches, exact assignment GET,
create, supported PATCH, explicit delete, and post-load verification. Scope is
the event-class setup task. An individual Journal Line Rule's
`AccountingAttributesAssignments` child is a different resource and requires
that task's workflow. Never modify it as a substitute for an event-class
assignment. Creation of applications, event classes, sources, or formulas is
also outside this task.

Infer read intent from ordinary language; users need not name GET or an API.
Apply this routing before asking for fields or invoking lookups:

| Intent | Route and scope |
|---|---|
| List/browse the attribute catalog or assignment collection | Read only the requested bounded page, with continuation state. No application, event class, exact attribute, or loader template is required unless the requested scope needs it |
| Find assignments using a source | Resolve supplied source names in the selected namespace, then search assignment rows using supported predicates or exact in-memory comparison. Report event-class assignments only, not all JLR/JERS usage; do not apply create-only suitability gates |
| Show one exact assignment | Resolve a complete business identity or returned navigation and require one exact row; do not silently select the first search result |
| Prepare or perform an assignment change | Apply the operation-specific rules below; preparation is not authorization to submit |
| Sample, source file, or explicit load | Delegate intake, mapping, conversion, and submission decisions to the current core.data-loader contract. Its unqualified-create/sample distinction still applies |
| Later status or verification | Use the retained load receipt through core.data-loader, then the terminal-success verification gate below |

Searches may legitimately return zero, one, or many rows. Require uniqueness
only when selecting an exact identity. An explicit all-results or completeness
request requires full relevant pagination; a bounded result must say it is
bounded. Unsupported partial/fuzzy matching is not an exact match: explain the
supported search scope rather than inventing a predicate.

## Automatic source mappings during assignment creation

When preparing new assignments, augment the request for each selected owning
application/event class using the policy in
[Defaults](ora-resource/ora_defaulting_rules.md#automatic-source-mapping-procedure).
Use `DEFAULT_AMOUNT` for `ENTERED_CURRENCY_AMOUNT` and `DEFAULT_CURRENCY` for
`ENTERED_CURRENCY_CODE`. Entered Amount and Entered Currency Amount are aliases
for the same attribute; process it once under the fixed mapping.

For Conversion Date, Accrual Reversal Accounting Date Source, First Distribution
Identifier, Conversion Rate, and Conversion Rate Type, select one eligible
existing source when available. The declared discovery resolver supplies the
complete candidate set; the defaulting policy selects by evidenced business fit.
It never assigns every eligible source or selects from an incomplete response.
Never ask a source-selection question for automatic conditional assignments.
If a completed review finds no suitable source or leaves multiple equally
suitable choices, skip that assignment, record the reason, and continue.
Conditional discovery uses only ordinary sources in the owning application's
context, excluding application 602. An explicit 602 mapping never expands that
candidate pool. See the namespace-isolation lookup rule.

Explicit user instructions for an attribute/event class suppress all automatic
source choices for that scope, even when the explicit choice fails validation.
The automatic conditional selection/skip policy applies only when the skill
chooses a source itself. For a user-addressed attribute/event class, honor the
supplied details under normal validation; do not discover alternatives, silently
skip the requested mapping, or substitute an automatic source.
Preserve existing assignments when the user has not requested a change. Reuse
matching input and persisted rows rather than adding duplicates. The policy
does not widen event-class scope, create sources or EventSources, or run for
reads, sample-only requests, standalone PATCH/DELETE/replacement, or status.

Automatic source selection is separate from `DefaultFlag` derivation. Apply the
existing flag rules afterward; accrual reversal remains nondefault. Include
generated assignments in the captured load data, preview, approval, audit,
and later verification, with no separate routine inclusion question.
Require the [Mandatory Mapping Coverage Receipt](ora-resource/ora_defaulting_rules.md#mandatory-mapping-coverage-receipt)
for every selected event class before proceeding, including explicit, existing,
generated, skipped, and blocked outcomes. The final Task Hook must reconcile
generated outcomes with the active loader preflight's prepared archive rows; validating only rows already
present in that capture cannot establish automatic-policy completeness.
Before reporting this skill's design validation as passed, run its local
[mapping evidence checker](scripts/mapping_evidence.py). Follow the
[machine-readable evidence contract](references/mapping-evidence.md); it covers
review completion, source selection and comparison with prepared archive data.
The checker is invoked by this skill, not registered in or automatically run by
the shared Task Hook/uploader. Shared framework enforcement is outside scope.
The checker performs no Fusion calls and grants no approval. Evidence references
must trace to the actual declared reads/reviews; the checker cannot establish
the truth of a supplied business judgment or fabricate missing runtime proof.

For explicitly requested application sources or subledger application sources,
use the task-specific [source namespace contract](ora-resource/ora_reference_lookups.md#lookup-execution-rules):
resolve the exact source in application `602`, then derive `SourceTypeCode=Y`.
These source-namespace labels are distinct from owning-application context.
Keep assignment ownership in the selected application/event class; do not
borrow Account Rules defaults or perform conditional discovery in 602.

For each explicitly requested named mapping with no source category/type or
source namespace/application, use `resolve_assignment_source` in this order:
same-application source, then same-application formula, then application `602`
source. Generic wording such as "source" or "map" does not restrict the category.
Select one exact eligible match at the first matching stage without confirmation
or checking lower-priority categories. Advance only after a complete successful
zero-eligible result; ambiguity or failed/incomplete evidence does not permit
fallback. The formula stage requires returned `SourceApplicationId` equal to
the owning application. The 602 stage derives `SourceTypeCode=Y` after exact
identity and eligibility validation, without an extra namespace question.
Honor explicit type/namespace/application choices. Resolve each mapping
independently in a combined request, retaining resolved choices while asking
only about ambiguous mappings. Follow the detailed ordered lookup contract;
automatic mappings for unaddressed attributes and final loader approval retain
their existing rules.

For ordinary sources resolved exactly by `accountingSetupSources`, derive
`SourceTypeCode=S` when the returned source `ApplicationId` is not `602`.
Use the resolved source application, not the assignment's owning application.
Run the [source derivation helper](references/mapping-evidence.md#automatic-source-type-derivation)
before preparing explicit POST/replacement rows; automatic candidates use the
same derivation inside the mapping evaluator. Never ask the user to supply the
type or classify a resolved source as seeded/custom. Reject a conflicting
supplied type; preserve existing types for unchanged PATCH/DELETE identities.

## Business meaning and completeness reviews

Accounting attributes identify the transaction data used to build accounting
headers and lines. This task maps existing sources to predefined attributes;
it does not populate transaction values or create master attribute definitions.
`JournalEntryLevelCode` describes header/line applicability, while
`AssignmentLevelCode` identifies the assignment's consumer:

| Assignment level | Task boundary |
|---|---|
| EVT_CLASS_ONLY | Event-class assignment; existing default changes are restricted |
| EVT_CLASS_JLT | Event-class choices feed Journal Line Rules; a default can initialize a new JLR and other eligible assigned sources remain selectable there |
| EVT_CLASS_AAD | Header/JERS context; Accounting Date is required, accrual-reversal date is optional and cannot be default |
| JLT_ONLY | Journal Line Rule context, not this task's event-class write route |

The functional overview documents these five FAH predefined mappings. Source
names here are reference examples; only the explicit automatic policy above
and in the defaulting resource defines runtime defaults:

| Accounting attribute | Attribute code | Documented source name |
|---|---|---|
| Accounting Date | GL_DATE | Transaction Date |
| Distribution Type | DISTRIBUTION_TYPE | Accounting Event Type Code |
| Entered Amount | ENTERED_CURRENCY_AMOUNT | Default Amount |
| Entered Currency Code | ENTERED_CURRENCY_CODE | Default Currency |
| First Distribution Identifier | DISTRIBUTION_IDENTIFIER_1 | Line Number |

For an explicitly requested completeness review, compare current required
attribute metadata with persisted event-class assignments and report gaps. The
reference table lists five minimum mappings, but it does not prove target
assignments exist or exhaust every subledger's conditional requirements. UI
placeholder rows are not persisted assignments. Do not treat this reference
table as a blanket instruction to create all five mappings, impose a complete
readiness review on an unrelated single-row change, or
certify Create Accounting/JLR/JERS readiness from these mappings alone.

## Setup Task Metadata

- Task name: `Manage Accounting Attributes`
- Task code: `XLA_MANAGE_ACCOUNTING_ATTRIBUTES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: catalog-supported; not selected for this REST workflow
- Data Loader import mode: `REST`
- Business Object: `accountingAttributeAssignments`

## Runtime workflow

1. Classify the request using the intent table. Browse/search does not require
   a loader template or upload.
   Resolve application/event-class context only when the requested scope needs it.
2. Use the configured environment through the core authentication and REST
   client services. Send `REST-Framework-Version: 9`. Keep credentials in those
   services. Perform only read-only requests during resolution and validation.
3. Use only applicable task-local rules and named resolvers. Retain existing
   rows and all pages needed for identity, duplicate/default checks, and the
   proposed final event-class state. A partial patch retains omitted assignments.
   For assignment creation, resolve explicit attribute aliases first, apply
   automatic source mapping only to unaddressed scopes, and validate the expanded
   rows before deriving DefaultFlag or deciding the whole request is a no-op.
   Early semantic checks do not replace archive-record Task Hook validation.
4. For a mutation or sample, invoke `core.data-loader` with task code
   `XLA_MANAGE_ACCOUNTING_ATTRIBUTES`, task name `Manage Accounting Attributes`,
   offering `Fusion Accounting Hub`, functional area `Accounting Transformation`,
   and business object `accountingAttributeAssignments`. Obtain the current
   editable sample, attribute-details workbook, and key-fields workbook together.
   A REST resource registration is not proof of Data Loader registration.
5. Translate validated semantic fields into only the current template's columns.
   Preserve identifiers as digit strings in spreadsheets. Do not invent a file
   discriminator, alternate key, hidden ID, mandatory field, or null marker.
   Let the Data Loader contract determine how unchanged identity fields are
   represented for PATCH/DELETE and how explicit clearing is encoded.
6. Data Loader owns source conversion, mapping, final archive persistence,
   preflight, Task Hook dispatch, preview, approval and submission. Require its
   verified task-routed preflight and final archive digest before Task Hook.
   Read the exact retained ZIP, project its records through current registered
   mappings, and run the task's mapping checker with --validate-final, artifactRows
   and finalData.archiveSha256. Return ordered ruleResults through Task Hook's
   build-data-load-preview with that same archiveSha256. After contextual
   approval, use approve-data-load-preview and verify-approved-data-load-archive;
   persist the returned taskValidationEnvelope unchanged and submit with core's
   --approved-preflight-envelope, --task-validation-envelope and --approve-upload.
   Never handcraft an envelope. Any source/mapping/target/task/archive correction
   requires fresh preflight, Task Hook validation and approval. After approval,
   submit the retained exact bytes without regenerating or revalidating them.
   Follow core's explicit same-request approval exceptions without adding a
   second task approval. Skill authoring grants no authority to load Fusion.
7. After accepted initiation, return Data Loader's complete prescribed report and
   Request ID immediately. Do not poll or verify assignments in that request.
8. On a later explicit status or verification request, use the retained Request
   ID/UCM Content ID through Data Loader. Require terminal-success evidence
   matching the exact accepted artifact, target, business object, and operation.
   A different successful request is not a verification receipt. Nonterminal,
   failed, or partial results do not authorize semantic verification or replay.
   After the matching terminal success,
   compare the exact assignments with the reviewed business keys, source tuple,
   default flag, owner, and source origin, including values preserved on PATCH.
   DELETE requires complete-scope absence evidence.
   Report loader success and semantic verification separately.

An explicit export request uses the appropriate shared export workflow after
that workflow's own prerequisites. Export is never a prerequisite for this REST
mutation route.

## Operation and identity contract

An assignment's business key is `ApplicationId`, `EventClassCode`,
`AccountingAttributeCode`, `SourceApplicationId`, `SourceTypeCode`, and
`SourceCode`. The source application and owning application are separate values.
Resolve business names to exact current-target identities; reject conflicting
name/code/ID inputs and ambiguous matches.

Owning application context is required for a mutation. An omitted event class
does not make a supplied application name missing: wording such as "For Loan",
"LOAN application", or "Payables Application" supplies an application-name
candidate. Resolve it through `resolve_attribute_application` before asking
whether it is an application or requiring numeric IDs. A unique current match
establishes the application context; zero or conflicting matches require help.
An omitted event class
does not immediately require a question: `resolve_attribute_event_class` may
select the application's sole class after a complete current-target lookup.
Zero/incomplete results block; multiple classes require a choice. Never replace
an invalid explicit class or infer uniqueness from the proposed source's
membership. Show any automatic class selection in the preview.

`EventClassAccountingAttributeId` is the server-generated REST assignment ID.
Leave the server-generated ID blank on create and resolve existing identities
from current target responses and registered loader metadata.

REST item keys may be composite. Navigation is distinct from the assignment ID and
six-field business identity. Follow the complete
returned self/canonical link or navigation key, preserving its encoding; do not
truncate a composite key to the numeric ID, construct navigation from the business
tuple, or send an item-navigation key as an assignment body field. Reconfirm the
item contract on the selected target.

For Data Loader keys, use its current key workbook and registered URL mapping.
A registration can use a numeric custom surrogate plus a separate attribute-code
path placeholder, or a complete combined key if explicitly configured. Never
append the code twice or infer which representation a template expects. A custom
loader-only key is distinct from the exposed REST assignment-ID alias, while
`AccountingAttributeCode` remains required for create and insert-only thereafter. If a required loader key
is neither returned nor registered as an alternative user key, report
`Technical lookup gap`.

| Operation | Required behavior |
|---|---|
| Browse/GET | Return the requested bounded page or exhaust all pages when completeness is requested. Clearly label a bounded result. A valid empty browse is not an error. |
| POST | Resolve application, event class, attribute, and source tuple; check the full business key for duplicates; supply only current writable fields. Leave generated IDs and audit/version fields blank. |
| PATCH | Retrieve one exact existing row. ApplicationId, EventClassCode and AccountingAttributeCode are REST insert-only fields. Task policy preserves all six business-key fields, including SourceApplicationId, SourceTypeCode and SourceCode, regardless of their REST mutability. Route a requested source replacement to the paired DELETE-plus-POST contract below, never identity PATCH. Preserve AssignmentOwnerCode and SourceOriginCode; support a DefaultFlag change only when its design rules pass. |
| DELETE | Resolve exactly one row and enforce the deletion rules in ora_design_enforcement.md. Standalone deletion requires usage evidence; source replacement uses the scoped exception below. Customer ownership must still be proved. No cascade cleanup is authorized. |
| No semantic change | Report the existing match/no-op; do not submit an empty or redundant load. |

`DefaultFlag` is Boolean at the REST boundary. Translate `true`/`false` to
loader `Y`/`N` only when the live loader column requires that spelling.
For a new `EVT_CLASS_JLT`/`EVT_CLASS_AAD` assignment with omitted flag, use Y when
the complete application/event-class/attribute scope has no default, including
when existing sources are all N; otherwise preserve the existing default and
use N. Across multiple new sources, reserve only one default for the group,
respecting explicit choices and stable input order under
[the default-selection procedure](ora-resource/ora_defaulting_rules.md#default-selection-procedure).
`ACCRUAL_REVERSAL_GL_DATE` remains N. `EVT_CLASS_ONLY` allows only its first
source as Y: exact existing input is a no-op, a different additional source
blocks, and N is not a workaround. Explicit values and omitted PATCH values
are never overridden. Keep derivation evidence through archive-record validation
and show why the flag was chosen; unknown/partial sibling state blocks guessing.
`JournalEntryLevelCode` is derived and read-only. `AssignmentLevelCode`,
`AssignmentRequiredCode`, and `DatatypeCode` are attribute-catalog metadata,
not assignment write fields. Do not send display labels or UI transients.

Keep read-only metadata in evidence, never in prepared archive write rows,
even when blank or listed mandatory in the loader template. Do not ask for
JournalEntryLevelCode. Validate the actual omitted-field source with core and
mapping_evidence.py; only an actual validation rejection is a metadata blocker.
For application-aware source collection lookup and navigation404 recovery, use
[Reference Lookups](ora-resource/ora_reference_lookups.md#source-lookup-routing).

## Source replacement contract

Normalize an unambiguous request to update an existing source, such as changing
Accounting Date from Payoff Date to Maturity Date, to DELETE of the exact old
assignment followed by POST of the validated new source. Do not ask the user to
restate the request as delete/reinsert. Keep application, event class and
accounting attribute fixed. Resolve one old customer assignment and validate the
new source before deletion. Preserve DefaultFlag unless explicitly changed, and
preserve unrelated assignments. Use the new source's validated origin contract.

For this replacement only, skip dependent JLR/JERS usage prevalidation and do not
block because that evidence or hidden UI-only deletion protection is absent.
Still reject known protection, noncustomer ownership, ambiguous identity, or an
invalid new mapping. Standalone DELETE retains its existing restrictions.
Required-assignment checks use the paired final state; a temporary gap is allowed
only for this requested replacement, not an unpaired deletion.

Use core.data-loader and its normal artifact and approval gates for both actions.
Bind old/new identities as one replacement plan. A mixed artifact requires a
proved DELETE-before-POST and stop-on-delete-failure execution contract; row
order alone is insufficient. Otherwise stage separate artifacts: return the
DELETE initiation receipt immediately, then on a later explicit continuation
obtain matching terminal success and absence evidence before preparing POST
through core.data-loader. Never POST after failed, partial, or uncertain DELETE.
Do not bypass core status/approval rules. Verify old-row absence and the new
source/default after matching terminal receipts before reporting completion.

Handle this orchestration internally and describe the business change concisely.
Do not request a separate dependency review or narrate routine technical checks.
Retain required core previews/approvals and disclose actual blockers or partial
failure. DELETE and POST are not assumed atomic: POST rejection cannot undo a
successful DELETE and is not guaranteed to detect existing dependencies. Record
the completed stage and stop without automatic replay, compensation, cascade
cleanup, or downstream rule edits.

## Final archive validation contract

Before preview/approval, compare validated semantic rows with every relevant
record in the exact immutable ZIP retained by core's verified preflight.
Complete automatic expansion and defaulting before core converts the source.
Read the generated DAT members using the verified live record layout and field
mappings, or inspect the exact native archive when ZIP input is supplied.
Do not substitute proposed rows or a newly read source workbook for the archive.

- Match requested and automatic rows one-to-one by the six-field identity or
  verified registered equivalent; reject missing, duplicate, extra or conflicting
  rows and unexpected components/business fields.
- Check RestAction, registered record prefixes, full keys and parent linkage.
  Preserve long IDs as strings and verified null/omission semantics.
- Check exact key strings, DefaultFlag, owner/origin, retained PATCH values and
  the registered composite URL key; exclude read-only fields from write data.
- Run mapping_evidence.py --input-stdin --validate-final before reporting
  AA.ENFORCE_DESIGN passed. Supply artifactRows, artifactEvidenceRefs and
  finalData.archiveSha256 under references/mapping-evidence.md. Use that same
  finalData/archive digest when Task Hook builds its preview.
- A mismatch blocks preview. Correct through fresh core preflight, then repeat
  artifact inspection, task validation and approval. Never edit approved bytes,
  handcraft an envelope or regenerate the archive after approval.

The local checker verifies supplied semantic evidence and row agreement; the
executing skill owns truthful archive projection and digest provenance. Core
independently verifies the retained archive and Task Hook envelope on submission.

## Runtime evidence and coverage limits

Use live Data Loader metadata for artifact structure and write support, exact
existing assignment GETs for current state, the supported REST lookups for
identity/eligibility, and the explicit defaults in this package. Refresh
time-sensitive evidence during preapproval validation. After approval, Data Loader verifies and submits the retained immutable
archive and approved Task Hook envelope. Do not change the artifact, regenerate
it, reopen original sources or repeat live validation on the approval-only path.

Examples and previous-environment values cannot supply runtime identities or
prove deployment. A
caller-supplied technical input without a resolver is usable only where this
skill explicitly permits it and the current target contract validates its
representation and scope. Never convert missing required identity evidence
into an optional-eligibility warning.

`AssignmentExtensibleFlag` and `InheritedFlag` are not exposed on
`accountingAttributesLOV`, and source services hide some source-kind, active,
and derived-source metadata. Do not request hidden fields as though they were
published. Apply exposed restrictions; record which UI conditions cannot be
prevalidated. Required loader identity fields still must be resolved. Explicit
application/subledger application sources use the declared exact 602/Y contract;
ordinary accountingSetupSources identities outside 602 use the declared S contract.
Hidden SourceTypeCode is not a prerequisite for either branch. Ordinary EventSources
membership remains required only for ordinary new mappings.
Explicit formula selections use the attribute-specific finder contract below.
Other system-source and derived-source variants
require their own proved runtime contract; never copy Account Rules' defaults
or infer a source type from its name.
For an unrelated DefaultFlag PATCH, preserve the exact existing source tuple
and origin, including an existing formula/system/derived kind. Do not force a
new-source resolver or reclassify that unchanged source. Still validate the
changed default, ownership, retained context, and applicable validation rules.

Do not assume REST DELETE enforces every protection required by this task.
Standalone deletion requires the protection and usage evidence in the design rules. Source replacement has the scoped exception in the Source replacement contract; a later POST is not proof that dependencies were checked or that deletion can be undone.

Warn in the change preview that Fusion can propagate an inserted assignment to
eligible journal rule definitions. When a default assignment changes, related
journal entry rule sets can become `INCOMPLETE` with compile status `N`.
Completing, recompiling, or activating those definitions requires their own task.

## Account combination ID attributes

For `EXCHANGE_GAIN_CCID`, `EXCHANGE_LOSS_CCID` and `PASSTHRU_OFFSET_CCID`,
validate a new or replacement source through `resolve_attribute_ccid_source`
in [the reference lookups](ora-resource/ora_reference_lookups.md). Its
`findAccountingAttributeSources` request binds the owning application, event
class and exact attribute. A matching complete eligible tuple is the REST
proof for this assignment; the display name `Account Combination ID` or
numeric datatype alone is insufficient. Do not require an additional hidden
CCID flag, SQL evidence or a sample transaction account combination.

For these three attributes, header or line sources may supply header or line
attributes. Apply this developer-supplied exception before the generic level
rule; use the scoped finder for applicability rather than adding the ordinary
`EventSources` membership/level gate. Preserve datatype and other assignment
checks, and do not infer a new C-level exception. The rule applies to each
selected source type, including formulas and 602 sources, only with positive
finder evidence. Keep the existing source/formula/602 selection order and
explicit choices. `JournalEntryLevelCode` remains read-only lookup metadata.

A positive result validates the source assignment for that context, not every
future transaction CCID value. An absent or incomplete REST result must report
the exact lookup outcome; it must not demand an undefined eligibility contract.
Unchanged source tuples on unrelated PATCH retain their existing handling.

## Formula source assignments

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

For an explicitly selected Formula (category Formula or `SourceTypeCode=F`)
or a formula selected by the omitted-category resolution above,
resolve its exact name or code through `resolve_attribute_formula` using
`accountingSourcesLOV` finder `findAccountingAttributeSources`. Bind the resolved
owning `ApplicationId`, `EventClassCode`, and `AccountingAttributeCode`; this
finder does not accept a `pSourceTypeCode` bind. Select type `F` from its results
using supported filtering or exact local comparison over complete candidate
pagination. Require exactly one matching typed tuple and agreement with every
supplied identifier. Formula classification requires positive finder evidence;
an empty or failed ordinary-source lookup alone cannot establish it.

Fill `SourceApplicationId`, `SourceTypeCode`, `SourceCode`, and
`SourceOriginCode` from that returned tuple, preserving an explicitly returned
null origin. A missing origin field is not proof of null. Keep canonical
`Name` distinct from `SourceCode`. Do not impose Account Rules' custom-only origin restriction. The ordered
name-only fallback restricts formulas to the owning source application; explicit
formula selections retain their supplied scope and may use eligible
cross-application formulas. Verify returned owning context
and any non-null event-class/attribute echoes against the finder binds.

The scoped finder supplies eligibility evidence for the selected attribute.
Apply the datatype matrix (attribute C accepts C/N, N accepts N, D accepts D)
and applicable special-source rules. Reject a known line-level formula for a
header attribute except under the three CCID-attribute H/L exceptions above;
reject known inactive formulas in all cases. Do not invent hidden enabled/level
values or require ordinary `EventSources` membership for formulas. Retain a
receipt of the finder context, complete cardinality, typed tuple and datatype,
and reconcile all generated source fields with it during archive-record validation.

Formulas may be explicitly identified or resolved from a user-requested name
with omitted category; they are excluded from automatic conditional mapping
discovery for unaddressed attributes. Formula creation is outside this skill.
Preserve unchanged formula tuples on unrelated `DefaultFlag` PATCH. A changed source follows the
existing paired DELETE/POST replacement contract, default and ownership checks,
captured-session preview and Data Loader approval workflow.

## Task-local rules

Before evaluating a task plan, read the repository's
`core/data-loader/references/task-rule-registry-execution.md`
in full, then this task's `ora-resource/ora_rule_registry.json`. Require a current
planned graph and read each reachable node's owning file in this order:

1. [Input validation](ora-resource/ora_input_validation.md)
2. [Reference lookups](ora-resource/ora_reference_lookups.md)
3. [Dependency readiness](ora-resource/ora_dependency_readiness.md)
4. [Defaults](ora-resource/ora_defaulting_rules.md)
5. [Design enforcement](ora-resource/ora_design_enforcement.md)
6. [Error handling](ora-resource/ora_error_handling.md)

For a task-routed mutation, Data Loader's Task Hook supplies the validation plan
for the final archive records. Do not start a second validation/approval
executor here. For a read-only request, follow that guide's Fusion GET Routing
section and the selected task's declared read rules; skip inapplicable mutation
dependencies, defaults, and design checks. Do not start a loader mutation session
merely to answer a read request.

Planner readiness proves the rule graph is complete; it does not prove a target
environment or requested assignment is ready. A successful graph returns
validation results to the invoking workflow and performs no Fusion mutation.

The current shared planner checks stored readiness, not Markdown freshness.
After any resource edit, maintainers must recompile the registry and run the
planner before distributing the package. Runtime must stop on known
source/registry drift; an old ready registry cannot override changed rules.
Compilation does not validate business decisions or live loader ordering.
Review the regression scenarios in ora_defaulting_rules.md separately. Run the
offline mapping-evidence regressions from the repository root:

```text
python -m unittest discover -s pillars/erp/fusion-accounting-hub/accounting-transformation/noship/offline-tests/manage-accounting-attributes -p "test_*.py"
```

The task-local `noship/tests/test_noship_suite.py` compatibility wrapper runs the
same suite; it is not additional independent coverage. These tests cover
automatic mappings, write shape, captured-row reconciliation, and formula
eligibility receipts, including null origins. They do not prove live Fusion
deployment, Data Loader registration, or downstream accounting behavior.

## Validation scope

Apply the datatype, level and special-source rules in `ora-resource/`.
Currency codes, indicators, party type and document category require meaningful
transaction values; general datatype compatibility does not validate their
business value domains or authorize coercion. Do not invent per-attribute REST
validators or customer SQL/DML workflows.

Successful API validation does not replace this task's source-eligibility and
protected-deletion checks. Local graph, schema and regression checks are separate
from live Data Loader execution and business-process verification; report each
validation result separately.


## Download Fusion Data Loader Sample

Use this workflow when `dataloader_import_mode: "REST"` and a Fusion Data Loader sample is needed for the task’s business object.

1. Confirm that `accountingAttributeAssignments` is the exact registered Data Loader business object.
2. Generate the default editable XLSX sample through `core.data-loader`:

   ```bash
   python3 core/data-loader/scripts/generate_sample_dat.py \
     "accountingAttributeAssignments" \
     --output-dir "<project-artifact-directory>"
   ```

3. Keep the generated workbooks together:
   - editable sample
   - attribute-details workbook
   - key-fields workbook
4. Review the generated headers and key fields before preparing source data. The operation uses read-only Fusion metadata and does not upload or import data.
5. Use the generated editable workbook as the starting point for the later Data Loader preparation and approval workflow.



## Example requests

- “List accounting attributes and their source assignments for application
  DEMO_SUBLEDGER and event class DEMO_INVOICE.”
- “Prepare an Accounting Date source assignment for DEMO_INVOICE using the
  existing source Transaction Date; show the validated preview.”
- “Make this existing line-level assignment the default. Show any conflict
  with the current default before preparing a load.”

Examples use synthetic names; resolve all values on the selected target.

## Implementation Notes

Use the parent functional-area skill `erp.fusion-accounting-hub.accounting-transformation` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
