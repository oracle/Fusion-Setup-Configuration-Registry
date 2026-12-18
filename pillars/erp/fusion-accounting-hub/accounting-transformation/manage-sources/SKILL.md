---
skill_id: "erp.fusion-accounting-hub.accounting-transformation.manage-sources"
name: "Manage Sources Setup Task Guidance"
description: "Resolve, prepare, create, update, delete, and verify subledger sources and event-class assignments using the registered REST Data Loader business object."
layer: "pillar"
pillar: "ERP"
offering: "Fusion Accounting Hub"
functional_area: "Accounting Transformation"
functional_area_code: "ORA_FIN_ACCOUNT_TRANSFORM"
task_code: "XLA_MANAGE_SOURCES"
task_name: "Manage Sources"
parent_skill_id: "erp.fusion-accounting-hub.accounting-transformation"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "REST"
businessObject: "accountingSetupSources"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "import"
execution_mode: "hybrid"
owner_team: "ERP fusion accounting hub pillar team"
version: "0.1.8"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "requested_operation"
  - "source_and_event_class_definitions"
  - "target_fusion_environment"
  - "execution_approval"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "data_loader_artifact_or_preview"
  - "operation_result"
  - "verification_result"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
uses_core:
  - "core.data-loader"
  - "core.auth.fusion-oauth-authentication"
  - "core.fusion-api.rest-api-client"
  - "core.fusion-api.apps-common.value-sets"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/fusion-accounting-hub/accounting-transformation/manage-sources/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/fusion-accounting-hub/accounting-transformation/manage-sources/current/"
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
  - "Reads Fusion sources, applications, event classes, and loader metadata through shared core clients."
  - "Source-create requests also prepare missing Default Amount and Default Currency sources and Line assignments across the selected application's event classes."
  - "Prepares local artifacts; approved mutations are submitted only through core.data-loader."
required_privileges:
  - "Read access to the selected subledger application, sources, and event classes."
  - "Access to accountingSetupSources in Data Loader and source-maintenance privileges for the requested operation."
---

# Manage Sources Setup Task Guidance

## Purpose

Manage subledger sources and their event-class assignments. Follow the same
execution boundary as Manage Account Rules and Manage Accounting Attributes:
read-only resolution, current loader metadata, captured-source validation,
approval, submission, and later verification. Their business-field rules are not
source-creation defaults.

## Setup Task Skill Contract

- task_code: `XLA_MANAGE_SOURCES`
- task_name: `Manage Sources`
- parent_skill_id: `erp.fusion-accounting-hub.accounting-transformation`
- pillar: `ERP`
- offering: `Fusion Accounting Hub`
- functional_area: `Accounting Transformation`
- functional_area_code: `ORA_FIN_ACCOUNT_TRANSFORM`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `REST`
- businessObject: `accountingSetupSources`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Route source creation, updates, deletion and event-source assignment here, not
Create and Assign Sources. An existing-source assignment must not recreate its parent. A standalone assignment already satisfied at the requested level is a no-op;
a conflicting existing assignment level blocks. An ordinary create with a supplied
identity that already exists reports the duplicate without updating or assigning
it. Matching fixed automatic defaults use their declared reconciliation policy. Read-only search and retrieval use the declared shared
REST client without loader samples or mutation approval. Source files, samples,
mutation preparation, submission, and status use core.data-loader.

Resolve the environment from `core/auth/fusionEnv.properties` through
`core.auth.fusion-oauth-authentication`, or use the explicitly selected properties
override. Use `core.fusion-api.rest-api-client` for the declared read-only lookups
and send `REST-Framework-Version: 9` on every Fusion REST request. Complete the
selected core service's identity, privilege, and live-contract checks before
external calls; never infer the target environment from sample values.

## Preflight and redaction

Before any external call or mutation preparation, confirm the project, active matching Run Book, target environment, privileges, supported operation, input shape, live schema and parent/child mapping. Resolve task rules before the core preview. Failure handling delegates bounded status checks, authentication refresh and recovery to core; never retry an uncertain write. Persist only permitted redacted run summaries and diagnostics. Never print or persist credentials, token-cache contents or Authorization headers. Exclude protected archive/payload and preview/approval contents from reports; core retains required artifacts only in its authorized project paths under its file-based lifecycle.

## Delete Sources and event-class assignments

1. Resolve the configured environment, eligible application and exact existing parent Source. For assignment deletion, resolve the requested EventClassCode to exactly one of that Source's EventSources rows. Report an absent or ambiguous target before preparation.
2. Validate the current registered DELETE operation and required loader keys. Prepare only the requested parent or assignment DELETE rows. Every EventSources DELETE row includes the canonical parent SourceCode, including when other identification keys are present. Parent deletion does not add separate child DELETE rows or other configuration changes.
3. Fusion determines whether usage, references or dependencies permit deletion. Do not perform an in-use/usage precheck or require proof of non-use or a usage-check waiver. Validate identity, mapping and task context, then obtain the core Data Loader official preview and contextual approval before execution.
4. Submit once through the approved live core workflow and return the accepted request identifiers immediately. On a later explicit status or verification request, use that same receipt and the mandatory status/error services. Report Fusion's actual rejection, partial result or timeout with redacted diagnostics; do not retry or change dependent configuration automatically.
5. Confirm deletion only after terminal load success and complete scoped readback. For a parent, verify its absence and the absence of its associated assignments through supported complete collections. For an assignment, verify that exact row is absent and its parent and unselected assignments remain unchanged. A failed read is not absence, and accepted initiation alone is not deletion success.

## Source Identity

For creation, resolve both required identity fields before preview: SourceCode must match `[A-Z][A-Z0-9_]{0,29}` (1-30 characters); SourceName must be nonblank and at most 80 characters. Names have no model first-character or uppercase-code restriction; preserve lowercase letters, spaces, digits and other characters allowed by current metadata. Derive missing fields under ora-resource/ora_defaulting_rules.md, preserve supplied values and validate both supplied and derived values.

## Visibility

Each new source defaults VisibleFlag to true unless the request specifies a value or visible/hidden intent for that source. Explicit hidden intent means false; preserve compatible explicit flags and reject conflicting intent. Omitted visibility on an update preserves the stored value. Use the current loader Boolean/Y/N mapping and the validation/defaulting resources.

## Dimension Flag

Omit DimensionFlag unless explicitly requested. When requested, always write it at Sources level. When omitted, preserve the existing value; do not default, clear or send null. Validate the supported source-level loader mapping and follow normal preview and approval. Before enablement, resolve source identity and datatype, then apply the eligibility checks in ora-resource/ora_input_validation.md: Character/C or Number/N only, a proven application prerequisite, and complete absence of prohibited amount-attribute assignments. The application prerequisite is either the enabled ORA_ERP_CONTROLLED_CONFIG / XLA_37929646 feature or an already persisted dimension-enabled source in the same application; one proven branch is sufficient. For the feature branch, read the exact genericLookups lookupCodes record and require EnabledFlag Y plus inclusive StartDateActive/EndDateActive eligibility; explicit null dates are unbounded. Use the named read-only resolvers in ora-resource/ora_reference_lookups.md and block before preview on unresolved eligibility. Explicit disabling does not invoke enablement-only checks.

## SplitTransactionFlag placement

Determine placement from the complete number of event classes associated with the source-owning application, not from the source's assignment count. Use resolve_accounting_event_class and resolve_source_split_assignments. An application with one event class places the requested SplitTransactionFlag (Split / Enable Group / Enable Group By) on Sources. An application with multiple event classes places it on the specific selected EventSources assignment, even when the source has only one assignment. Multiple selected assignments require explicit scope. Resolve current or validated proposed assignments for those classes, preserve omitted flags and unselected assignments, and block zero/incomplete application classes, unresolved assignment scope or unsupported mapping before preview.

## SplitTransactionFlag enablement

Enable SplitTransactionFlag only for Line-level event-class assignments (LevelCode L). For an application with one event class, verify the relevant assignment is Line before enabling the Sources flag. For an application with multiple event classes, verify every selected assignment is Line before enabling its EventSources flag. Use the current assignment level for existing assignments and the validated proposed level for new assignments. Header (H), missing, ambiguous or unreadable levels block enablement before preview. Do not change an assignment level to satisfy this request.

Before enablement, also retrieve GroupSourceDataOnImportFlag for every affected event class through accountingHubApplications using ora_reference_lookups.md. Allow enablement only when that flag is enabled. Disabled, missing, ambiguous or unreadable values block enablement; do not change the event-class flag automatically. Omitted or explicitly disabled SplitTransactionFlag does not request enablement.

## Segment and lookup associations

For a segment/flexfield source, use [dependency readiness](ora-resource/ora_dependency_readiness.md) and the declared [reference lookups](ora-resource/ora_reference_lookups.md). Complete Accounting Flexfield segment-label and XLA qualifier reads in the same configured environment; resolve one code/name pair and populate `SegmentLabelCode` with its display name. Segment sources use Character/C when omitted. `FlexfieldApplicationName` is optional and must be `General Ledger` when supplied. No FSM export is required.

Date sources (`DatatypeCode: D`) cannot be configured with a lookup type or value set. Reject a non-null `LookupType`, `ValueSetCode`, or `FlexValueSet` association on a new Date source or an update to an existing Date source. When update datatype is omitted, use the existing source datatype. Stop before preview; do not drop the requested association or change the datatype automatically. An omitted association or native JSON `LookupType: null` on create does not select an association. Character/C and Number/N remain subject to the normal association checks.

For lookup sources, accept a type code or meaning and an optional lookup application. Resolve exact type-level matches first, otherwise request selection of containing candidates; validate the chosen parent's complete `lookupCodes` child. Require at least one matching, enabled value whose active dates include the search date under Lookup Value Availability in ora-resource/ora_reference_lookups.md. Map its `Meaning` to source `LookupType` and its `ViewApplicationId` through the supported application table to `ViewApplicationName`. Do not require `ViewApplicationName` as a returned genericLookups attribute or use a type code as a Meaning-only filter. These references authorize reads only; mutations retain the core loader preview/approval gate.

For value-set sources, resolve the supplied `FlexValueSet` or `ValueSetCode` through `resolve_source_value_set` in the reference lookups, using the read-only contract of `core.fusion-api.apps-common.value-sets`. Populate only the returned canonical `ValueSetCode`; do not infer a lookup association or modify the value-set definition or values.

## Automatic defaults during source creation


For a source-create request in a resolved application, augment the user's
source list with the two definitions in `ora_defaulting_rules.md`: Default
Amount and Default Currency. Reconcile their Line assignments against every
current event class in that application, even when the user selected fewer
classes for their other sources. Apply this before deciding that the request
is a no-op and before preparing the Data Loader source.

Create only missing definitions and assignments; reuse matching existing
sources and deduplicate matching input rows. The defaulting, lookup, and design
resources own the exact merge and conflict rules. Do not ask whether to add
these defaults or announce routine additions separately. Include the resulting
rows in the captured Data Loader records, Task Hook preview, approval, audit, and
later verification. A real conflict still requires the normal diagnostic.

This policy applies to conversational and file-based source-create requests,
including create requests whose explicitly requested sources already exist.
It does not run for browsing, standalone assignment/update/delete, sample-only,
export, or later status/verification requests. Explicit user exclusions take
precedence. It does not add any other default sources or change Accounting
Attributes assignments.

## Setup Task Metadata

- Task name: `Manage Sources`
- Task code: `XLA_MANAGE_SOURCES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `REST`
- Business Object: `accountingSetupSources`

## Export, REST Data Loader Import, and Validation Workflow

CSV export/import support is catalog capability metadata, not the selected route.
Use core.data-loader with accountingSetupSources for mutations. Do not run FSM
export/import or export-validation prerequisites for a REST create. Shared export
and validation skills apply only to an explicitly requested export workflow.

Before preparation, load the task-local `ora-resource/ora_input_validation.md`, `ora_dependency_readiness.md`, `ora_reference_lookups.md`, `ora_defaulting_rules.md`, `ora_design_enforcement.md`, and `ora_error_handling.md`. Execute their compiled task rules through the core Data Loader task hook. These resources own validation and lookup decisions; this skill defines the requested creation shape and handoff. Keep the existing Data Loader or Run Book approval workflow authoritative.

Use this task metadata when invoking those skills:

- Offering: `Fusion Accounting Hub`
- Functional area / Setup Object: `Accounting Transformation`
- Setup task name: `Manage Sources`
- Setup task code: `XLA_MANAGE_SOURCES`

## New Source with Nested EventSources

For a confirmed new source, the semantic preview has one parent definition and
its assignments under the case-sensitive `EventSources` array. Represent this
logical unit as linked parent and child sections in one Data Loader artifact;
do not split it into separately submitted parent/child jobs. This describes the
intended configuration, not a captured backend HTTP request. Existing-source
assignment must not recreate the parent.

The following synthetic example preserves the structure supplied by the user. It is a semantic REST-body preview, not a JSON file accepted by the Data Loader uploader and not a claim of release-independent API support:

```json
{
  "ApplicationId": 300100000000001,
  "DatatypeCode": "D",
  "LookupType": null,
  "SourceName": "SAMPLE_DATE_1",
  "SourceCode": "SAMPLE_DATE_1",
  "VisibleFlag": "Y",
  "EventSources": [
    {
      "LevelCode": "L",
      "ApplicationId": 300100000000001,
      "EventClassCode": "SAMPLE_EVENT"
    }
  ]
}
```

- Resolve the actual application and event class; never reuse example identifiers. Accept `ApplicationId` and `EventClassCode` directly as inputs, then validate them against the same environment's lookups.
- Preserve supplied names and codes, including underscores in a name. Use `DatatypeCode: "C"` for Character, Text or Alphanumeric, `"N"` for Number, and `"D"` for Date; the example's `D` is not a default for other requests. Map Line to `LevelCode: "L"` and Header to `"H"`.
- Retain native JSON `LookupType: null` when supplied for a new source without a lookup. It is not the string `"null"`, an empty string, or a request to resolve a lookup. Do not add `ViewApplicationName` merely because the null property is present. Non-null lookup selections resolve their code or meaning and owning lookup application before populating the validated pair.
- Keep every child's `ApplicationId` equal to its parent and validate each `EventClassCode` for that application. Include one child per selected event class. For the two automatic defaults, select all application event classes under `ora_defaulting_rules.md`. For other sources, derive an omitted event class only when exactly one is available; otherwise ask for the intended selection.
- Include only supported requested optional business fields and documented defaults. Omit `DimensionFlag` from POST/PATCH payloads and mapped Data Loader submissions unless the user explicitly requests an enabled or disabled value. When requested, write it at Sources level using the supported mapping in `ora_defaulting_rules.md`. When omitted, leave any required template cell blank under the omission mapping and preserve the existing flag; never default it to `N` or `Y` or send an explicit null. Do not add grouping, lookup-context, or flexfield fields solely because a generated workbook has columns for them.
- Do not fabricate `SourceId` or `EventSourceSurrogateId` on create. `RestAction` is loader control metadata, not a business field in this JSON. In this new-source semantic example, do not add `SourceName` or `SourceCode` to the child merely to reproduce loader columns; populate registered loader identification fields during handoff.

### REST Data Loader Handoff

1. Reconcile source existence, explicit create/update/assignment intent and automatic
   defaults before preparing input. Generate the current editable XLSX and metadata
   workbooks through core.data-loader. Require registered parent/child hierarchy,
   supported operations and exact parent keys; an existing-source assignment must
   not recreate its parent. No backend HTTP trace or atomicity claim is required.
2. Populate requested business values and documented defaults. For existing
   EventSources assignment PATCH/DELETE rows, include the canonical SourceCode
   under the [assignment identification check](ora-resource/ora_input_validation.md#field-validation).
   Each child retains ApplicationId, EventClassCode, LevelCode when required for
   creation, explicitly requested supported flags and metadata-required parent
   keys/control fields. Preserve exact long IDs and
   omitted versus explicitly null intent. An explicit null needs a supported
   loader representation; never invent a sentinel or infer null from a blank cell.
3. Follow core.data-loader's installed file-based preflight contract. Resolve
   mapping and prepare/persist the final immutable ZIP and preflight envelope.
   Require taskRouted=true, mappingComplete=true and the matching archive digest
   before Task Hook. Invoke its data-load route with the exact task context,
   task name and positive sequence; evaluate rules against that prepared ZIP.
4. Reconcile every prepared parent/child action, tuple, value, count and key with
   the validated request. Return ordered ruleResults through Task Hook's
   build-data-load-preview with finalData.archiveSha256. Display core's official
   preview verbatim and obtain its normal contextual approval.
5. After approval, use Task Hook's approve-data-load-preview and
   verify-approved-data-load-archive. Persist its returned taskValidationEnvelope
   unchanged and submit the same retained archive through the approved preflight.
   No direct Task Validator call, handcrafted envelope or task-local submission.
   Any source, mapping, target, task-context or archive correction requires fresh
   core preflight, Task Hook validation and approval.
6. Return core's accepted-initiation report immediately. On a later explicit
   status/verification request, use the same receipt and require terminal success,
   zero load errors and fresh complete EventSources readback. Preserve partial
   and uncertain outcomes; never automatically replay or compensate.

Use the following interfaces from core/data-loader, at their declared lifecycle
stages; do not execute the submission until its approval requirements pass:

```text
python -B scripts/upload_and_initiate.py <source.xlsx> --task-routed --preflight-envelope-output <internal-preflight.json>
python -B task-hook/scripts/task_hook.py data-load --task-context <task-context.json> --task-name "Manage Sources" --sequence <positive-sequence>
python -B scripts/upload_and_initiate.py --approved-preflight-envelope <internal-preflight.json> --task-validation-envelope <verified-task-envelope.json> --approve-upload
```

The intermediate Task Hook build/approve/verify commands and their exact JSON
contracts are defined in core/data-loader/task-hook/SKILL.md. Retain the same
explicit environment/run configuration on preflight and submission. Core owns
private artifact persistence, Run Book/digest checks and post-submission cleanup.

Core Data Loader is the sole mutation route. Raw nested JSON is a semantic
example, not an upload format or permission for direct REST/UI fallback. Keep
business fields distinct from linkage/control columns when explaining mappings.

### Authoring Regression Scenarios

- A Date source with an underscore name and explicit `LookupType: null` retains that null and does not request a view application.
- New sources with unspecified visibility use true; explicit hidden/false uses false, conflicting flag/intent blocks, and omitted update visibility preserves stored values.
- Dimension enablement requires C/N, either proven application-prerequisite branch and complete nonblocking accounting-attribute evidence. A positive branch is sufficient even when the alternative is unavailable. Another application or merely proposed same-request enablement does not qualify. Date sources and exact-source LEDGER_AMOUNT or ENTERED_CURRENCY_AMOUNT assignments block before preview; disabling skips these enable-only checks. Verify the approved Sources-level flag after processing.
- A Text line source uses `C` and `L` without copying the Date example's datatype. Omit `DimensionFlag` unless explicitly requested. When requested, write it at Sources level using the supported loader mapping; otherwise preserve the existing value.
- A single-class application routes Split to Sources after its relevant assignment is verified Line. A multi-class application routes Split to selected EventSources even when the source has only one assignment.
- Split enablement in a multi-class application writes only the selected Line EventSources. A selected Header or unresolved assignment blocks the request; unselected assignments stay unchanged. New assignments use their validated proposed level. Explicit disablement does not require Line eligibility.
- A Line assignment whose event-class GroupSourceDataOnImportFlag is disabled or unresolved still blocks Split enablement.
- A Date source with a non-null lookup type or value-set association blocks preparation, including either `ValueSetCode` or `FlexValueSet` and updates that omit datatype but resolve to an existing Date source. Preserve Date sources without these associations and the native-null create case above; do not silently discard an invalid association.
- A non-null lookup without its view-application pair, a child application mismatch, a duplicate event class, or an invalid level blocks preparation.
- Outside the two automatic defaults, an omitted event class resolves automatically only for one available class; multiple available classes need a selection.
- An already-satisfied existing assignment causes no create; a different existing level blocks rather than being silently overwritten.
- A load with zero loaded rows or missing event associations cannot be reported as successful creation, regardless of upload acceptance.
- Creating a custom source in an application with two event classes and neither
  default source prepares both default definitions with two Line children each,
  while preserving the custom source's own selected event classes.
- A matching default already in the input merges once; an existing default with
  partial Line coverage adds only its missing children and never recreates its
  parent. A repeated request with complete coverage produces no default writes.
- If the user explicitly requests both Default Amount and Default Currency by
  name and neither exists, fill their fixed codes and prepare exactly two new
  parents total, each with one Line child per application event class. Automatic
  inclusion must not double this to four parents or duplicate child rows.
- An already-satisfied custom source does not short-circuit missing defaults.
  Wrong datatype, conflicting identity, or an existing Header assignment blocks
  the combined request; failed or incomplete pagination never proves absence.
- Browse, sample-only, standalone assignment/update/delete, and status requests
  do not add defaults. Explicit exclusions are honored. Routine additions need
  no separate prompt, but archive-record validation and preview include them.


## Download Fusion Data Loader Sample

Use this workflow when `dataloader_import_mode: "REST"` and a Fusion Data Loader sample is needed for the taskâ€™s business object.

1. Confirm that `accountingSetupSources` is the exact registered Data Loader business object.
2. Generate the default editable XLSX sample through `core.data-loader`:

   ```bash
   python3 core/data-loader/scripts/generate_sample_dat.py \
     "accountingSetupSources" \
     --output-dir "<project-artifact-directory>"
   ```

3. Keep the generated workbooks together:
   - editable sample
   - attribute-details workbook
   - key-fields workbook
4. Review the generated headers and key fields before preparing source data. The operation uses read-only Fusion metadata and does not upload or import data.
5. Use the generated editable workbook as the starting point for the later Data Loader preparation and approval workflow.

## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`
- `requested_operation`
- `source_and_event_class_definitions`
- `target_fusion_environment`
- `execution_approval`

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `data_loader_artifact_or_preview`
- `operation_result`
- `verification_result`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the parent functional-area skill `erp.fusion-accounting-hub.accounting-transformation` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Task rule execution

Consume the published `ora-resource/ora_rule_registry.json` and follow
`core/data-loader/references/task-rule-registry-execution.md` for runtime rule
evaluation. Stop on missing, incomplete, or known stale registry metadata and
request a corrected task package from its maintainers before continuing.
Preserve existing branch IDs and conflict/no-op behavior. Planner readiness
proves graph integrity, not Fusion readiness or completed task validation.

Additional regression scenarios:
- Valid registered hierarchy, parent keys, and matching prepared archive records reach normal
  approval without a backend-JSON waiver.
- Broken links, wrong application/source keys, unsupported fields, extra children,
  and changed approved configuration remain blockers.
- Omitted lookup/grouping fields do not trigger questions; explicit null retains
  its separate serialization requirement.
- Retain the exact immutable archive, core preflight and Task Hook preview/approval/verified envelope under core policy; bind submission to those artifacts and never handcraft or modify them.
- Validation-ready rules can reach ASRC.READY before approval; that terminal
  hands off to the core preview/approval workflow and never authorizes a write.
