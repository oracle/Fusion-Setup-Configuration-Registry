---
skill_id: "erp.project-financial-management.project-costing-base.manage-project-standard-cost-collection-flexfield"
name: "Manage Project Standard Cost Collection Flexfield Setup Task Guidance"
description: "Validates and plans Project Costing Details context-sensitive flexfield changes, exports current task configuration and delegates approved FSM configuration and targeted API deployment to shared services."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Costing Base"
functional_area_code: "ORA_PJC_PROJ_COSTING_BASE_FA"
task_code: "PJC_PROJECT_STANDARD_COST_COLLECTION_DESCRIPTIVE_FLEXFIELD"
task_name: "Manage Project Standard Cost Collection Flexfield"
parent_skill_id: "erp.project-financial-management.project-costing-base"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "hybrid"
owner_team: "ERP project financial management pillar team"

version: "0.3.8"
inputs:
  - "target_environment_and_requested_operation"
  - "exact_fixed_parent_and_transaction_context"
  - "explicit_field_presence_and_requested_changes"
  - "current_native_template_and_verified_baseline"
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
outputs:
  - "stage_specific_configuration_and_deployment_receipts"
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "core.fusion-api.rest-api-client"
  - "core.fusion-api.apps-common.descriptive-flexfields"
  - "core.fusion-api.apps-common.value-sets"
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
  - "core.runbook"
uses_core:
  - "core.fusion-api.rest-api-client"
  - "core.fusion-api.apps-common.descriptive-flexfields"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-costing-base/manage-project-standard-cost-collection-flexfield/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-costing-base/manage-project-standard-cost-collection-flexfield/current/"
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
  - "Delegates approved status updates for verified routed variation rows to the Run Book skill."
  - "Creates plans and exports; an approved FSM import writes context-sensitive configuration and may trigger broader automatic deployment."
  - "A separately approved common DFF API call deploys only the confirmed application/code pair; additional transaction writes need their own declared adapter."
required_privileges:
  - "For selected writes, effective FSM setup-import and DFF deployment privileges verified by the owning service."
  - "Authorized setup-task read/export access for the selected target; runtime privilege checks are owned by shared services."
---

# Manage Project Standard Cost Collection Flexfield

Reviewers: Project Costing functional SME and flexfield platform owner.

## Purpose and Supported Scope

Inspect Project Costing Details, fixed ApplicationId 10036 and DescriptiveFlexfieldCode PROJECTS_STD_COST_COLLECTION. Validate requested changes to existing transaction contexts and context-sensitive segment presentation, validation and defaults. Additional fields must use available user-defined attributes; preserve seeded project, task and expenditure attributes. Add the corresponding segment to PJC_All when it must appear in Project Costing.

Use the shared Data Loader FSM route for configuration and the shared targeted DFF API for deployment/status. Browser/UI writes are not selected. The updated common API targeting contract applies to this exact application/code; FSM automatic redeployment uncertainty remains separate under Segment Creation and Targeted Deployment below. No blanket write hold applies to supported preparation or approved nonproduction test stages.

Root registration/storage creation, EFF page/category design, transaction data loading, deletion through omitted CSV rows, and sandbox publishing are outside this skill. New global segments and new root registrations are outside this task. Preserve the existing discriminator. Coordinate overlap with Manage Project Costing Descriptive Flexfields using exact parent/context/segment keys so the same change is owned once.

## Run Book completion for routed variations

Check the current request and task handoff for the originating variation before preparing the execution preview. A direct parent request follows the regular parent workflow and preview. A variation row already in a Run Book is eligible only if the current request and handoff include its catalog task code.

- `ORA_GMS_PROJECT_STANDARD_COST_COLLECTION_DESC_FLEXFIELD`
- `PJC_PROJECT_STANDARD_COST_COLLECTION_DESC_FLEXFIELD_EXPENSES`
- `PJC_PROJECT_STANDARD_COST_COLLECTION_DESC_FLEXFIELD_FOR_INV`
- `PJC_PROJECT_STANDARD_COST_COLLECTION_DESC_FLEXFIELD_PAY`
- `PJC_PROJECT_STD_CST_COLLECTION_DESC_FLEXFIELD_PO`

1. Keep the parent and each requested variation in the plan. Before presenting the parent execution for approval, use the selected Fusion profile and Run Book to resolve their assigned rows by catalog task code. Record the Run Book ID, the parent and variation `ParentWorkerJourneyId` and `WorkerJourneyTaskId` values, and the exact requested change for each variation in the project execution context. If a row is missing or ambiguous, report its unresolved tracking and leave it pending.
2. Add the exact variation row and proposed **Completed at 100% after successful readback** update to the same preview as the parent execution. Present the setup and Run Book updates for approval together. An explicit end-to-end auto-approval for the current request covers the exact conditional Run Book updates disclosed in this preview. An approval scoped to import covers that import alone.
3. After the approved parent execution reaches terminal success, independently verify the saved setup for each requested variation through this skill's supported readback. Resume this step from the saved execution context when verification happens in a later turn. Reread the recorded parent and variation rows in the same Run Book.
4. When the parent is Completed and the exact approved variation is verified and still Not Started, call the [existing Run Book task update](../../../../../core/runbook/SKILL.md#update-the-current-task) with that variation's allocation and task IDs and the payload `{"status":"completed","taskPercentage":100}`. Skip a row already Completed. Leave rows with missing evidence, unexpected status, or a missing approval pending and explain the reason. For an uncertain write, read the row and follow the Run Book recovery procedure before any further action.
5. Refresh the live Run Book after reconciliation and show its actual statuses. Keep the preview, readback, update result and final Run Book read with the execution evidence.

## Read Order

1. This manifest's Task Rule Execution Contract.
2. This task manifest and ora-resource/ora_rule_registry.json.
3. The current exact-task registry graph validated under the Task Rule Execution Contract. For a selected FSM import, consume Data Loader Task Hook's exact-task plan; targeted API/read branches retain their existing owning workflow without a Data Loader prerequisite.
4. ora_input_validation.md, ora_reference_lookups.md, ora_defaulting_rules.md, ora_dependency_readiness.md, ora_design_enforcement.md and ora_error_handling.md in ora-resource/.
5. core/runbook/SKILL.md and shared/setup-export/task-level-export/SKILL.md before their selected read-only operation.


## Task Rule Execution Contract

Before the start node, validate exact task/environment identity, supported
operation and inputs, current registry readiness ready without override, graph
start/terminal nodes, every reachable node/source anchor/resolver, prerequisites
and transition targets against the task's current Markdown. Reject missing,
stale, ambiguous or inconsistent facts; do not repair a graph at runtime or
invent an outcome, resolver or external route.

Start at start_node and follow only transitions for the actual declared
outcome. All comma-separated prerequisites must pass together (AND); they are
not alternatives. Evaluate applies_when before the node and retain any skipped
check with its reason. Apply these action semantics:

| Action | Required behavior |
|---|---|
| validate_input | Check operation-required fields, scope, presence/null intent and supported prepared representation. |
| resolve_dependency | Confirm each applicable prerequisite from its declared current evidence; missing or unsafe evidence follows the declared failure path. |
| reference_lookup | Use only the selected workflow's declared read-only source; apply its exact match/paging/mapping rules and retain provenance. |
| apply_default | Apply a documented default only when its condition holds and the user has not supplied a competing value; preserve existing state as required. |
| design_enforcement | Enforce the task's protection, compatibility and operation restrictions against resolved input/state. |
| error_handler | Classify and retain the failure, partial successes and safe next action; never turn missing evidence into a successful lookup. |
| execution_gate | Check the source-defined preparation handoff; it does not replace the owning executor's later exact-action approval. |
| evaluate_result | Compare the actual evidence with the source-defined expected result and preservation requirements. |
| terminal | Stop at the declared validation outcome; never infer import/deployment success from a ready plan or passed rule path. |

Retain each reached node ID, source file/heading, evidence provenance,
input/default/change facts, declared outcome, failure and skipped-check reason.
Require the selected plan's node/source/resolver facts to match the current
registry and Markdown. Return ordered per-resource ruleResults with source,
status, issues and changes to the owning workflow. Preserve blockers and
original external identities for reconciliation. A generic execution guide
does not expand this task's allowed lookups, waiver policy or write routes;
missing readiness is not waived here.

For a selected FSM import only, Data Loader owns captured-source validation,
Task Hook handoff, preview, single approval and one-attempt submission under
its published session contract. Other declared API/read/export operations keep
their existing owning workflow and approval gates. Never use a validation
terminal as approval, switch transport after failure or automatically retry an
uncertain write. Retain sanitized diagnostics and resume/reconcile the original
request through its selected route; business completion needs independent
readback of requested and preserved state.

For pre-import FSM Task Hook validation, select the preparation phase defined
in Error Handling's Preparation and Completion Gates. Apply the [final archive flag check](ora-resource/ora_input_validation.md#final-archive-flag-validation) to the exact Core-prepared ZIP and bind the result to its SHA-256 before preview. After the applicable
input, baseline, default, dependency and design checks pass, SCCF.TEST_GATE
returns prepared to SCCF.DONE_PREPARED. This terminal means eligibility for the
owning Data Loader preview only: approval, upload, import, deployment and final
readback remain pending. Never claim their future checks passed to reach a
preview. Data Loader's own approval, disclosed FSM-impact acceptance and
one-attempt submission follow that handoff. After successful import, continue
the same operation at SCCF.TEST_GATE for the separately approved targeted API
stage, retaining and rechecking the prior validation/identity/artifact binding.
Use the documented successful-import configured-target handoff instead of
requiring a still-Edited export. SCCF.TEST_VERIFY and SCCF.DONE_TEST require
actual completed-stage receipts and independent readback; they are not part of
pre-import Task Hook validation. Resume never authorizes another import.

## Native ZIP Inspection Within This Skill

This task carries its native inspection procedure here. It requires no added core script or core documentation change. Use the calling agent's ordinary read-only file tools and Python standard-library zipfile, csv and XML parsing capabilities on the declared completed export. Do not install a parser, create a persistent runtime helper, call Fusion from inspection or write back to the source ZIP. The unchanged Data Loader remains the final immutable-archive validation/execution owner.

1. Bind the completed export receipt's exact task, target, mode, ProcessId and SHA-256 to the downloaded ZIP. Verify CRC/integrity and the thirteen native CSV members declared in this task's Native Package Contract, plus ASM_SETUP_CSV_METADATA.xml. Reject absolute/traversing/symlink/encrypted members, duplicate member basenames, unsupported XML DTD/entity declarations or an unreasonable expanded size before reading. Read bytes in place without extraction; do not accept a filename alone as task identity.
2. Read ASM metadata and require exactly the calling task's ObjectShortName. Read CSV using UTF-8 (allow BOM), comma separation and standard double-quote escaping. Require nonempty unique headers and row widths matching the header. Preserve the source's literal blanks and whitespace. Never treat audit actor/date fields as requested business changes; retain original bytes privately.
3. Select exactly one parent in FND_APP_DESCRIPTIVE_FLEXFIELD.csv using ApplicationId plus DescriptiveFlexfieldCode. Filter every child with its FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId and FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode parent columns. Compare decimal application identities canonically; do not collapse codes or context keys by case. A missing parent means not exported, not unregistered; ambiguity or conflicting duplicate native keys blocks the plan.
4. Keep native branches separate: contexts in ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.csv, discriminator in ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT_SEGMENT.csv, globals in ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_GLOBAL_SEGMENT.csv and ordinary segments in ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_SEGMENT.csv. Ordinary segments join their ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.ContextCode to the exact selected context. Global Data Elements and Context Data Element are reserved branches, not normal context rows. Preserve validators, labels and other exported child members under their own keys. Unresolved child links need reconciliation, not guessed creation.
5. For each selected segment, retain exact branch/context/SegmentCode, ColumnName, ValueSetCode and all requested/preserved settings. Duplicate segment keys or column allocations within their applicable scope block; the same ordinary slot in different contexts is not automatically a duplicate. Never count the context discriminator as a customer field. For Standard Cost Collection, existing disabled USER_DEF_ATTRIBUTE placeholders are update candidates only after unused business state is verified; an assigned placeholder is not a free column for a second insertion.
6. Return a private current-state record with source archive hash/task/target/process binding, selected parent and branch-keyed child values, counts, column/value-set assignments and unresolved links. Record configuration_submitted=false. For an existing user-defined row update, invoke resolve_standard_cost_collection_existing_slot: its constrained operation needs positive current row/allocation evidence, not an inventory of unexported storage or protected rows. Do not manufacture ProtectedFlag, claim complete registration coverage, or infer absence from omitted protected rows. A new row, storage reassignment or registration change still needs separate registered-availability evidence. Verify value-set compatibility through its owning lookup and compare the same business projection against an independent post-operation export.

## Workflow and Execution Gates

### Preflight

Before any external operation, confirm the target environment, exact task/parent/context identity, current catalog export/import flags, effective privileges and the selected shared/core route. Validate supplied fields, their presence/null intent, exact native members and parent keys, destination paths, current baseline freshness and operation-scoped eligibility through the declared resolver. Existing-row updates must not be held for a full hidden registration/protection inventory that their operation does not change; this does not certify hidden rows or waive Fusion's effective protection and authorization checks. New allocation and registration branches retain their separate evidence gate. For FSM, bind the final archive SHA-256 and positive Task Hook sequence to its current approval, including concrete nonproduction impact acceptance or established production scope. For API-only deployment, verify configured state and bind its independent approval to the exact endpoint and immutable payload; no new import is required. Changed target, fields or artifact invalidates approval. Do not upload merely to validate a local package.

Missing or ambiguous prerequisites stop only their dependent branch. Retain redacted diagnostics under the declared project workspace with status, stage, failure class, environment, operation, task identity, artifact references and returned external identifiers. Classify input/catalog, authentication, privilege, transport, Fusion process, timeout, artifact and approval failures through the owning service; retrieve process logs on failure. Retry reads only within that service's bounded policy, and never replay an uncertain write without reconciliation and new approval. A failed/incomplete import prevents deployment of its unverified state. Local planning readiness does not imply approval or live success.

1. Use router/implementation-router/SKILL.md to select the project and active task-bound Run Book. Persist task evidence, decisions, validation and token-usage artifacts according to the manifest.
2. Normalize explicit target, operation, branch, exact keys and supplied/omitted/null values. Load and evaluate the compiled task graph; its local planning readiness is not approval or live configuration readiness.
3. Use shared.setup-export.task-level-export for fresh task template/data exports through the Run Book. Retain current metadata, target/task/process binding and integrity. Resolve the baseline and existing-row eligibility through their declared lookups; do not treat excluded/protected rows as missing. FSM moves only deployed or sandbox-deployed flexfields. A save can leave this parent Edited and produce a completed header-only export; diagnose this prerequisite rather than claiming unsupported FSM or absent registration. Do not deploy unknown configuration merely to obtain a baseline. Any needed deployment must independently meet the owning workflow's configured-state and exact-action gates before a fresh export.
4. Apply branch-specific field validation, required groups, defaults, conditional dependencies and design rules. Native CSV and UI defaults/events are independent contracts. Value sets/columns/parameters/labels must be verified where requested; unavailable evidence blocks only the dependent branch.
5. Return read-only findings without claiming mutation. For segment creation, prepare the exact native package and preview using Segment Creation and Targeted Deployment; hold only a genuinely missing prerequisite or execution approval. No UI fallback is selected.
6. Delegate an approved nonproduction FSM test to core.data-loader under its Task Hook flow, including the concrete disclosed FSM impact acceptance. Independently delegate API deployment of verified configured state to core.fusion-api.apps-common.descriptive-flexfields under its own exact target/payload approval. API-only deployment needs no import or FSM risk acceptance.
7. Reconcile uncertain submissions with the same identifier and current business state. Never replay automatically. Configuration success requires exact field/preserved-state comparison plus persisted status/date/error for every affected flexfield; import completion alone is insufficient.

## Segment Creation and Targeted Deployment

The shared DFF deployment API targets its exact application/code pair under the user-confirmed contract carried forward from the updated Project Costing DFF skill. Record api_target_scope_source=user_confirmation. This is contract evidence, not a live result for this task. Keep FSM import-triggered automatic redeployment separate: a one-parent archive does not constrain that automatic affected set.

1. Resolve current exact parent 10036 / PROJECTS_STD_COST_COLLECTION and the requested existing context through the declared export and native inspection. For the minimal case, use PJC_All and one optional character Comment field. Run resolve_standard_cost_collection_existing_slot before choosing an existing USER_DEF_ATTRIBUTE row. Configuring/enabling its verified unused placeholder is an update of an already allocated column, not new storage allocation. Preserve its SegmentCode, SegmentIdentifier, ColumnName, context and sequence. A disabled customized business field is not free. A genuinely absent registered slot uses the create branch only after separate availability/protection and uniqueness verification; missing rows remain unknown, not available. Reject new global segments and reserved/seeded project storage.
2. For an eligible existing slot, retain its exact current allocation and resolve its existing value set through Manage Project Costing Value Sets and the declared common read route. The operation-scoped resolver does not claim ProtectedFlag=N or full registration/exclusion coverage; it authorizes no registration change, hidden-row change or new column allocation. Fusion and Data Loader retain their own effective protection/privilege validation. For a genuinely new row or storage reassignment, require a separately verified available registered user-defined column and compatible FORMAT/VARCHAR2/TEXT value set; do not extend existing-row evidence to that branch.
3. For the existing optional text slot, propose supplied business Name/Prompt (Comment in this example), EnabledFlag Y and the independently derived ShortPrompt under [Business Request Mapping](ora-resource/ora_defaulting_rules.md#business-request-mapping). Verify RequiredFlag N, ReadOnlyFlag N, BIEnabledFlag N, TEXT_BOX, positive width, compatible value set and no default/derivation; preserve those settings, keys and order by omitting their columns. If they differ, expose the difference rather than reset it. For a genuine new row, explicitly propose optional/editable/non-BI text settings and a free positive sequence only after its separate eligibility gate. These are case-specific intentions, not CSV omission defaults. Preserve parent, discriminator, other user fields, seeded segments and all other contexts. A source-context field needing Project Costing visibility includes its PJC_All counterpart; PJC_All-only setup needs no second copy.
4. Filter every native member to the fixed parent before building one immutable native archive, preserving exact headers and ASM metadata. The package contains intended parent/context linkage and only requested segment changes; omit untouched non-key columns and audit values. Use fresh exact task metadata and a positive Run Book sequence. Local inspection/schema/checksum preparation performs no upload.
5. Present the complete target, before/after fields, preservation plan, resolved references, archive checksum and the unresolved FSM automatic deployment impact. For a controlled nonproduction test, obtain explicit acceptance of that impact for this concrete archive through the existing Task Hook flow, alongside its normal checksum approval. If scope is independently verified, approve that established scope instead. Do not ask for risk acceptance as part of an API-only deployment. Missing execution approval stops at the prepared preview, not before preparation. Authoring permission and this example do not authorize a live write.
6. Delegate import once to core.data-loader FSM CSV Import. Retain its returned identifier/logs and poll that same process to terminal success for the exact approved artifact/target. Do not deploy after an incomplete, failed or uncertain import; reconcile it without replay. A terminal successful import bound to that validated artifact supplies the configured-target handoff for step7, not field-parity proof. Do not require an export of still-Edited metadata before its permitted target deployment: that ordering can produce a header-only package and a circular gate.
7. Delegate targeted deployment to `core.fusion-api.apps-common.descriptive-flexfields` with application_id=10036, flexfield_code=PROJECTS_STD_COST_COLLECTION and force_deployment="false". Follow that owner's DFF Deployment Workflow and REST Deployment and Status reference, using its existing fusion_rest_client.py route and default Fusion scope. The owner must independently preview the exact endpoint and immutable payload and obtain approval immediately before its single submission; request bounded status polling under that workflow. Record job, validation and error diagnostics; require DEPLOYED and no reported failure. A missing-job status lookup after accepted DEPLOYING is UNKNOWN, not proof of job failure; reconcile the original operation through the owning workflow without another submission. This pillar does not add a deployment helper or cookie/session transport support. If the existing core route cannot reconcile the accepted job, report that shared-service limitation and stop the dependent completion check; do not substitute another transport. For an API-only request without the import handoff, independently verified already-configured state remains required; no new package/import or FSM uncertainty acceptance is needed. Never deploy unknown/failed configuration to guess its content.
8. Once deployment reaches an export-eligible terminal state, acquire a fresh exact-task data export and compare requested/derived fields and the complete preserved business projection. Report configuration/import, target API deployment, final saved-state parity, unresolved FSM automatic impact and transaction verification independently. Import or deployment alone proves no field parity. If transaction persistence is requested, use only a separately declared API adapter; a missing adapter blocks that additional stage without inventing UI writes. No overall runtime or production success is implied.

Checksum-only requests stop before upload/import/deploy. Targeted API deployment is available under its normal approval flow; a complete system inventory is not its prerequisite. For production FSM work, establish the full affected scope and approval rather than reuse the controlled test exception.

## Existing Transaction Contexts

| Context code | Displayed context | Scope |
|---|---|---|
| AP_Distribution_Sets | AP: Distribution Sets | Existing context; Enabled = Y in the product definition. Preserve current target settings unless a change is explicitly requested. |
| AP_Invoice_Distribution | AP: Invoice Distribution | Existing context; Enabled = Y in the product definition. Preserve current target settings unless a change is explicitly requested. |
| AP_Invoice_Line | AP: Invoice Line | Existing context; Enabled = Y in the product definition. Preserve current target settings unless a change is explicitly requested. |
| EXM_Expense_Report | EXM: Expense Report | Existing context; Enabled = Y in the product definition. Preserve current target settings unless a change is explicitly requested. |
| EXM_Expense_Report_Line | EXM: Expense Report Line | Existing context; Enabled = Y in the product definition. Preserve current target settings unless a change is explicitly requested. |
| INV_Misc_Transactions | INV: Misc. Transactions | Existing context; Enabled = Y in the product definition. Preserve current target settings unless a change is explicitly requested. |
| OM_Sales_Order | SCM: General | Existing context; Enabled = Y in the product definition. Preserve current target settings unless a change is explicitly requested. |
| PJC_All | PJC: All | Existing context; Enabled = Y in the product definition. Preserve current target settings unless a change is explicitly requested. |
| PJC_Expenditure_Batch | PJC: Expenditure Batch | Existing context; Enabled = Y in the product definition. Preserve current target settings unless a change is explicitly requested. |
| POR_Requisition | POR: Requisition | Existing context; Enabled = Y in the product definition. Preserve current target settings unless a change is explicitly requested. |
| POR_User_Preferences | POR: User Preferences | Existing context; Enabled = Y in the product definition. Preserve current target settings unless a change is explicitly requested. |
| PO_Purchase_Order | PO: Order Header | Existing context; Enabled = Y in the product definition. Preserve current target settings unless a change is explicitly requested. |
| PO_Purchase_Order_Line | PO: Order Line | Existing context; Enabled = Y in the product definition. Preserve current target settings unless a change is explicitly requested. |
| PO_Purchase_Order_Schedule | PO: Order Schedule | Existing context; Enabled = Y in the product definition. Preserve current target settings unless a change is explicitly requested. |

## Input Intent

| Field Group | Meaning | Required When | Synthetic Example |
|---|---|---|---|
| ApplicationId; DescriptiveFlexfieldCode | Fixed task identity; integer and case-sensitive code. | Every operation | 10036; PROJECTS_STD_COST_COLLECTION |
| ContextCode | Exact existing transaction context selected by the requester. | Context or segment change | POR_Requisition |
| SegmentCode; SegmentIdentifier; ColumnName | Stable segment code, service-friendly identifier and available storage attribute. | Creating a context-sensitive segment | REVIEW_CATEGORY; reviewCategory; available user-defined character attribute |
| Name; Prompt; ShortPrompt | Business name and labels supplied by the requester. | New segment; when changing labels | Review Category |
| Description; TerminologyHelpText; InFieldHelpText | Optional translated descriptive and help text. For a named segment, business “Instruction Help Text” maps to segment InFieldHelpText; see Input Validation's Business Help-Text Mapping. | Only when requested | Category used by the project review team |
| SequenceNumber | Numeric display order; dependencies must precede dependent segments. | New or reordered segment | 120 |
| ValueSetCode | Existing value set with compatible storage and allowed values. | Segment validation | REVIEW_CATEGORY_VALUES |
| EnabledFlag; RequiredFlag; ReadOnlyFlag; BIEnabledFlag | Explicit Y or N settings. Preserve target values for unchanged fields. | Requested behavior change | Y; N; N; N |
| DisplayType; DisplayWidth; DisplayHeight | Display compatible with storage and value set; positive dimensions when applicable. | New or changed display | TEXT_BOX; 30; omitted height for single-line entry |
| DefaultType; DefaultValue; DefaultValueNumber; DefaultValueDate; DefaultValueTimestamp | Default kind and its matching representation. CONSTANT, PARAMETER, SQL and GROOVY_EXPRESSION are framework values; select only a validated task-compatible branch. | A default is requested | CONSTANT; REVIEW |
| DerivationValue | Existing enabled parameter used to derive a value. | Derivation requested | An exact parameter available for the selected segment |
| CheckboxCheckedValue; CheckboxUncheckedValue; RangeType; ShowValueDescription | Display-specific settings requiring compatibility checks. | Only applicable display or range branch | Explicit values from the selected value set |
| Operation; target environment; requested changes | Create supported additional segment or update exact existing segment; current values needed for comparison. | Every planned change | Update Prompt only in POR_Requisition |

## Runtime Channels

| Channel | Import support | Export support | Role and supported scope | FSCR route and limitations |
|---|---|---|---|---|
| FSM | Insert/update under the controlled nonproduction contract; full impact approval for production | Supported | Native task configuration package | Delegate to core.data-loader; disclose FSM automatic deployment uncertainty in its concrete preview. |
| CSV | Supported within FSM; header omission preserves, blank requests null | Supported within FSM; native headers acquired | CSV is the format of this FSM package, not a second loader. | Use the combined FSM + CSV contract below. |
| ESS | Not applicable as a standalone task import | Not applicable as a standalone task export | Supporting processing belongs to the FSM process. | Do not invent a separately submitted task job from a supporting request identifier. |
| REST | No standalone setup-definition CRUD; targeted deployment supported | Deployment status supported; configuration via FSM export | Common DFF API deploys already-configured metadata | Use exact 10036 / PROJECTS_STD_COST_COLLECTION under normal preview/approval; keep FSM impact separate. |
| FBDI | Not applicable | Not applicable | Project-cost transaction loading does not configure this flexfield metadata. | Use the FSM configuration route. |
| HDL | Not applicable | Not applicable | No HDL object contract is established for this Project Costing setup task. | Use the FSM configuration route. |

## Channel Contract Details

| Contract field | Task-specific definition |
|---|---|
| Channel, direction and operations | FSM + CSV supports insert/update of supplied task records and configuration export. Template export was completed; no create/update execution was tested. There is no native delete or end-date instruction on this task route; absent rows are not removed. |
| Template or operation contract | The inspected native template contains 13 CSV files and ASM_SETUP_CSV_METADATA.xml. Its metadata version is not independent proof of the Fusion product release. Obtain the current target template; preserve exact filenames, headers and parent key columns. Template-only export contains no customer configuration rows. |
| Structure and field mapping | Root identity: ApplicationId = 10036 and DescriptiveFlexfieldCode = PROJECTS_STD_COST_COLLECTION. Context children add ContextCode; segment children add SegmentCode. The full acquired member/header inventory follows. Shared extensible-flexfield members do not authorize extensible features for this DFF. |
| Execution and verification | The owning FSM route handles approved package submission, process identity, status, logs and download. Export status was COMPLETED. Future imports require independent exact-field and deployment readback. Partial or unknown results require reconciliation before any retry. |
| Examples and validation status | The examples below use native CSV member headers with synthetic values. They are illustrative, not populated exports or accepted loads. Parser-only local verification confirms empty/quoted-empty, whitespace, literal null, quoted comma and doubled-quote behavior; task import and deployment were not run. |

| Contract field | Task-specific definition |
|---|---|
| Export process | Delegate template and populated exports to shared.setup-export.task-level-export for this exact TaskCode. Follow that owner's process creation, polling and FileContent download contract; retain ProcessId and validate task ownership, ZIP integrity and metadata. This pillar does not submit export processes directly. |
| Import process | core.data-loader owns FSM upload/import and polling for this exact task/sequence and immutable archive. No direct setupTaskCSVImports call or duplicate approval adapter. Retain the same process/logs, never resubmit for timeout. |
| Process outcomes | COMPLETED is a processing result, not field/deployment verification. Inspect COMPLETED_WARNINGS and COMPLETED_ERRORS, preserve logs, and reconcile unknown outcomes against the same process and target. Read back approved labels/order because conflict handling can adjust values. |
| CSV dialect | Use exact acquired headers, comma separation and CSV double-quote escaping; double an embedded quote. Parent keys are present in every applicable row. An omitted ordinary non-key header preserves existing data; an included empty or quoted-empty cell requests null. Whitespace and literal null remain text. Absent rows do not delete data. |
| Prerequisites | Current task eligibility, effective privileges, exact existing context, verified user-defined column, compatible value set and dependency order. For production FSM establish full automatic deployment scope; a controlled nonproduction import needs concrete disclosed-impact acceptance. Targeted API-only deployment does not inherit this uncertainty. |

| Item | Specification |
|---|---|
| Output artifact | Locally prepared immutable task-scoped native ZIP and checksum; configuration_submitted=false until the owning Data Loader submits under current approval. |
| Branch specific structure | Use only task-applicable context-sensitive segment branches. Retain parent linkage and distinguish a new additional segment from update of an existing segment. |
| Execution route | core.data-loader FSM configuration, followed by independently approved core.fusion-api.apps-common.descriptive-flexfields targeted API deployment/status and fresh export readback; no UI writes. |
| Repeat execution | Compare application + flexfield + context + segment identity and requested values; reuse matching state instead of resubmission. |

## Native Package Contract

Use the current target native template, UTF-8 comma-separated CSV, double-quote escaping and doubled quotes. Empty/quoted-empty cells send null; spaces, #NULL and the text null remain literal values. Omitted columns preserve existing attributes; omitted rows do not delete. Require exact parent-qualified keys, unique headers and valid row widths; no arbitrary aliases. Keep ASM_SETUP_CSV_METADATA.xml and task/native filenames, deliberate member selection and all required parent rows. Audit fields are not requester inputs. The thirteen-member common template does not make its EFF categories/pages/usages valid standard-DFF writes.

| Native Member | Exact Template Headers |
|---|---|
| FND_APP_DESCRIPTIVE_FLEXFIELD.csv | DescriptiveFlexfieldCode, ApplicationId, Name, Description, Delimiter, CreationDate, CreatedBy, LastUpdateDate, LastUpdatedBy, LastUpdateLogin |
| ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.csv | FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode, FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId, ContextCode, ContextIdentifier, Name, Description, InstructionHelpText, EnabledFlag, MultirowFlag, AdvancedQueryFlag, TranslatableFlag, CreationDate, CreatedBy, LastUpdateDate, LastUpdatedBy, LastUpdateLogin |
| ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT_SEGMENT.csv | FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode, FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId, ContextCode, SegmentCode, SegmentIdentifier, ColumnName, Name, Description, Prompt, ShortPrompt, TerminologyHelpText, InFieldHelpText, DisplayType, DisplayWidth, RequiredFlag, DefaultType, DefaultValue, DerivationValue, ReadOnlyFlag, BIEnabledFlag, BIEqualizationTag, CreationDate, CreatedBy, LastUpdateDate, LastUpdatedBy, LastUpdateLogin, ValueSetCode |
| ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_GLOBAL_SEGMENT.csv | FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode, FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId, ContextCode, SegmentCode, SegmentIdentifier, ColumnName, Name, Description, Prompt, ShortPrompt, TerminologyHelpText, InFieldHelpText, SequenceNumber, EnabledFlag, DisplayType, DisplayWidth, DisplayHeight, CheckboxCheckedValue, CheckboxUncheckedValue, RequiredFlag, RangeType, DefaultType, DefaultValue, DefaultValueNumber, DefaultValueDate, DefaultValueTimestamp, DerivationValue, ReadOnlyFlag, BIEnabledFlag, BIEqualizationTag, CreationDate, CreatedBy, LastUpdateDate, LastUpdatedBy, LastUpdateLogin, ValueSetCode, UomClassCode |
| ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_GLOBAL_SEGMENT_VALIDATOR.csv | FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode, FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId, ContextCode, ValidatorCode, ValidatorExpression, ErrorMessage, Description, CreatedBy, CreationDate, LastUpdateDate, LastUpdateLogin, LastUpdatedBy |
| ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_SEGMENT_LABEL.csv | FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode, FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId, SegmentLabelCode, Name, Description, BIObjectName, CreationDate, CreatedBy, LastUpdateDate, LastUpdatedBy, LastUpdateLogin |
| ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_USAGE.csv | FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode, FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId, FlexfieldUsageCode |
| ORA_APPLICATION_DESCRIPTIVE_FLEXFIELD_CONTEXT_VALIDATOR.csv | FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode, FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId, ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.ContextCode, ValidatorCode, ValidatorExpression, ErrorMessage, Description, CreatedBy, CreationDate, LastUpdateDate, LastUpdateLogin, LastUpdatedBy |
| ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT_CATEGORY.csv | FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode, FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId, ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.ContextCode, CategoryCode, CreationDate, CreatedBy, LastUpdateDate, LastUpdatedBy, LastUpdateLogin |
| ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT_USAGE.csv | FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode, FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId, ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.ContextCode, FlexfieldUsageCode, ViewPrivilegeName, EditPrivilegeName, CreationDate, CreatedBy, LastUpdateDate, LastUpdatedBy, LastUpdateLogin |
| ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_PAGE.csv | FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode, FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId, ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_USAGE.FlexfieldUsageCode, CategoryCode, PageCode, ProtectedFlag, SequenceNumber, Name, Description, InstructionHelpText, CreationDate, CreatedBy, LastUpdateDate, LastUpdatedBy, LastUpdateLogin |
| ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_SEGMENT.csv | FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode, FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId, ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.ContextCode, SegmentCode, SegmentIdentifier, ColumnName, Name, Description, Prompt, ShortPrompt, TerminologyHelpText, InFieldHelpText, SequenceNumber, EnabledFlag, DisplayType, DisplayWidth, DisplayHeight, CheckboxCheckedValue, CheckboxUncheckedValue, RequiredFlag, RangeType, DefaultType, DefaultValue, DefaultValueNumber, DefaultValueDate, DefaultValueTimestamp, DerivationValue, ReadOnlyFlag, BIEnabledFlag, BIEqualizationTag, IndexedFlag, MultirowUniqueKeyFlag, ShowValueDescription, CreationDate, CreatedBy, LastUpdateDate, LastUpdatedBy, LastUpdateLogin, ValueSetCode, UomClassCode |
| ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_PAGE_TASK_FLOW.csv | FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode, FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId, ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_USAGE.FlexfieldUsageCode, ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_PAGE.CategoryCode, ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_PAGE.PageCode, ContextCode, ContextCategoryCode, SequenceNumber, CreationDate, CreatedBy, LastUpdateDate, LastUpdatedBy, LastUpdateLogin |

## Field Mapping

| Output field | Source field or default value | Transformation |
|---|---|---|
| ApplicationId | 10036 | Fixed exact integer; no display-name substitution. |
| DescriptiveFlexfieldCode | PROJECTS_STD_COST_COLLECTION | Fixed exact code. |
| ContextCode | Requested existing transaction context | Copy exact code into each applicable parent-link column. |
| SegmentCode; SegmentIdentifier; ColumnName | Approved stable identity and verified available attribute | Copy exact approved values; do not assume UI name defaults run during import. |
| Name; Prompt; ShortPrompt; help and description fields | Explicit approved text | CSV-escape quotes and delimiters. Read back exact text after import because conflict resolution can change labels. This CSV contract has no per-language selector; multilingual translation is not included. |
| ValueSetCode; flags; display; default fields | Validated explicit values from the approved plan | Omit unchanged non-key columns; include empty cells only for an intended clear of a nullable writable field. Service validation and default synchronization still apply. |
| Audit columns | Product-managed audit data | The native loader skips direct assignment of history columns. Omit manual audit values; the product manages creation/update audit data. Repeated exported users or timestamps are not input defaults. |

## Synthetic Native Examples

These examples demonstrate field intent and width only; target references and native schema need current verification. They neither prove load acceptance nor authorize a write. The explicit nullable-clearing example supplies its empty cell deliberately.

```csv
DescriptiveFlexfieldCode,ApplicationId,Name,Description,Delimiter,CreationDate,CreatedBy,LastUpdateDate,LastUpdatedBy,LastUpdateLogin
```

```csv
FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode,FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId,ContextCode,ContextIdentifier,Name,Description,InstructionHelpText,EnabledFlag,MultirowFlag,AdvancedQueryFlag,TranslatableFlag,CreationDate,CreatedBy,LastUpdateDate,LastUpdatedBy,LastUpdateLogin
```

```csv
FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode,FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId,ContextCode,SegmentCode,SegmentIdentifier,ColumnName,Name,Description,Prompt,ShortPrompt,TerminologyHelpText,InFieldHelpText,DisplayType,DisplayWidth,RequiredFlag,DefaultType,DefaultValue,DerivationValue,ReadOnlyFlag,BIEnabledFlag,BIEqualizationTag,CreationDate,CreatedBy,LastUpdateDate,LastUpdatedBy,LastUpdateLogin,ValueSetCode
```

```csv
FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode,FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId,ContextCode,SegmentCode,SegmentIdentifier,ColumnName,Name,Description,Prompt,ShortPrompt,TerminologyHelpText,InFieldHelpText,SequenceNumber,EnabledFlag,DisplayType,DisplayWidth,DisplayHeight,CheckboxCheckedValue,CheckboxUncheckedValue,RequiredFlag,RangeType,DefaultType,DefaultValue,DefaultValueNumber,DefaultValueDate,DefaultValueTimestamp,DerivationValue,ReadOnlyFlag,BIEnabledFlag,BIEqualizationTag,CreationDate,CreatedBy,LastUpdateDate,LastUpdatedBy,LastUpdateLogin,ValueSetCode,UomClassCode
```

```csv
FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode,FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId,ContextCode,ValidatorCode,ValidatorExpression,ErrorMessage,Description,CreatedBy,CreationDate,LastUpdateDate,LastUpdateLogin,LastUpdatedBy
```

```csv
FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode,FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId,SegmentLabelCode,Name,Description,BIObjectName,CreationDate,CreatedBy,LastUpdateDate,LastUpdatedBy,LastUpdateLogin
```

```csv
FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode,FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId,FlexfieldUsageCode
```

```csv
FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode,FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId,ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.ContextCode,ValidatorCode,ValidatorExpression,ErrorMessage,Description,CreatedBy,CreationDate,LastUpdateDate,LastUpdateLogin,LastUpdatedBy
```

```csv
FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode,FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId,ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.ContextCode,CategoryCode,CreationDate,CreatedBy,LastUpdateDate,LastUpdatedBy,LastUpdateLogin
```

```csv
FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode,FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId,ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.ContextCode,FlexfieldUsageCode,ViewPrivilegeName,EditPrivilegeName,CreationDate,CreatedBy,LastUpdateDate,LastUpdatedBy,LastUpdateLogin
```

```csv
FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode,FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId,ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_USAGE.FlexfieldUsageCode,CategoryCode,PageCode,ProtectedFlag,SequenceNumber,Name,Description,InstructionHelpText,CreationDate,CreatedBy,LastUpdateDate,LastUpdatedBy,LastUpdateLogin
```

```csv
FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode,FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId,ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.ContextCode,SegmentCode,SegmentIdentifier,ColumnName,Name,Description,Prompt,ShortPrompt,TerminologyHelpText,InFieldHelpText,SequenceNumber,EnabledFlag,DisplayType,DisplayWidth,DisplayHeight,CheckboxCheckedValue,CheckboxUncheckedValue,RequiredFlag,RangeType,DefaultType,DefaultValue,DefaultValueNumber,DefaultValueDate,DefaultValueTimestamp,DerivationValue,ReadOnlyFlag,BIEnabledFlag,BIEqualizationTag,IndexedFlag,MultirowUniqueKeyFlag,ShowValueDescription,CreationDate,CreatedBy,LastUpdateDate,LastUpdatedBy,LastUpdateLogin,ValueSetCode,UomClassCode
```

```csv
FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode,FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId,ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_USAGE.FlexfieldUsageCode,ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_PAGE.CategoryCode,ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_PAGE.PageCode,ContextCode,ContextCategoryCode,SequenceNumber,CreationDate,CreatedBy,LastUpdateDate,LastUpdatedBy,LastUpdateLogin
```

Native member: ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_SEGMENT.csv

```csv
FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode,FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId,ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.ContextCode,SegmentCode,SegmentIdentifier,ColumnName,Name,Prompt,ShortPrompt,SequenceNumber,EnabledFlag,RequiredFlag,ReadOnlyFlag,BIEnabledFlag,DisplayType,DisplayWidth,ValueSetCode
PROJECTS_STD_COST_COLLECTION,10036,POR_Requisition,REVIEW_CATEGORY,reviewCategory,USER_DEF_ATTRIBUTE1,Review Category,Review Category,Review Category,120,Y,N,N,N,LOV,30,REVIEW_CATEGORY_VALUES
```

Native member: FND_APP_DESCRIPTIVE_FLEXFIELD.csv

```csv
DescriptiveFlexfieldCode,ApplicationId
PROJECTS_STD_COST_COLLECTION,10036
```

Native member: ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.csv

```csv
FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode,FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId,ContextCode
PROJECTS_STD_COST_COLLECTION,10036,POR_Requisition
```

Native member: ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_SEGMENT.csv

```csv
FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode,FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId,ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.ContextCode,SegmentCode,Prompt
PROJECTS_STD_COST_COLLECTION,10036,POR_Requisition,REVIEW_CATEGORY,Review Category
```

Native member: ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_SEGMENT.csv

```csv
FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode,FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId,ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.ContextCode,SegmentCode,Description
PROJECTS_STD_COST_COLLECTION,10036,POR_Requisition,REVIEW_CATEGORY,
```

## Failure, Timeout and Recovery Policy

Classify input/catalog, auth/authz, transport/environment, Fusion process, timeout, artifact persistence and approval failures through the owning shared service. Use its bounded polling contract; report the same process, last state and next read on timeout. Selected external operations include declared exports plus separately approved FSM import and targeted API deployment. No blind import/deployment replay is allowed. Partial parent-group persistence, sandbox copy commits, conflict warnings and deployment errors require exact reconciliation as specified in the resources. Preserve redacted diagnostics and shared safe artifact references; never put tokens, private source or raw customer fixtures in this skill.

## Simple Sandbox Happy Path

Add one optional context-sensitive Comment field in the existing PJC_All context of Project Costing Details by configuring and enabling an unused existing USER_DEF_ATTRIBUTE slot. Preserve its keys, column, identifier, order and compatible text value set. If no eligible placeholder remains, report the actual prerequisite rather than insert a duplicate. Prepare one exact native archive and use the staged FSM/API contract above. Acceptance for this setup-task happy path is exact segment/preservation readback plus target API DEPLOYED. Report unresolved FSM automatic impact separately. Transaction-value persistence is an additional explicitly requested test, not evidence supplied by this setup path.

## Business Test Specifications

Unit preparation is maintained in [32 business cases](../../noship/tests/project-costing-base/manage-project-standard-cost-collection-flexfield-unit-cases.md). The [offline regression suite](../../noship/tests/test_standard_cost_collection_flexfield.py) checks compilation/planning gates and synthetic native-package isolation only. Prepared scenarios and offline tests do not prove Fusion import, deployment or transaction behavior. A live run must retain its own exact-target approval, readback and restoration evidence.

These are scenarios to verify during subsequent implementation testing, not executed tests or a passed live happy path.

| Scenario | Given and when | Expected result |
|---|---|---|
| Exact task identity | Application 10036 and PROJECTS_STD_COST_COLLECTION are selected. | Accept the identity; reject any different application or flexfield. |
| Context isolation | The same SegmentCode occurs in POR_Requisition and PJC_All; only requisition Prompt is requested. | Plan only the requisition change and verify the PJC_All segment remains unchanged. |
| Naming defaults for a new UI segment | A new segment has null naming fields and Name is entered. | Default only null related fields; preserve an explicitly entered SegmentCode. |
| Prompt overwrites short prompt in UI | ShortPrompt is Old and Prompt is changed to New. | ShortPrompt becomes New; show that change in the review. |
| Value set reset in UI | A segment with a constant default switches to another value set. | Clear prior default type/value and select display from the new value-set validation and data type. |
| Storage type reset in UI | Storage type changes and no compatible unused column exists. | Clear value set, unit-of-measure class and ColumnName; block save until valid required choices exist. |
| Constant default validation | CONSTANT is requested with no value or an invalid value. | Reject the missing/invalid constant; accept a compatible allowed value. |
| Dependency order | Task depends on expenditure-item date but date occurs later. | Reject the dependency order; accept after the controlling segment precedes Task. |
| Reference outcomes | Exact value set lookup returns zero, one compatible, two ambiguous or a failed request. | Hold zero/ambiguous/error results with distinct reasons; proceed only on verified compatible identity. |
| Display width boundary | Width is 0, a positive value within precision, or beyond precision 3. | Reject 0 and out-of-range precision; accept the valid positive width. |
| Additional segment visibility | A user-defined field is configured only in a transaction context. | Do not promise Project Costing visibility until its corresponding PJC_All configuration is verified. |
| CSV omitted, blank and literal null | Existing optional Description has a value; omit its header, leave its included cell empty, or supply literal null. | Omission preserves the field; an empty or quoted-empty cell requests null; literal null is text. A required-field clear is rejected by validation. |
| Delete referenced segment | Another enabled segment references the requested removal. | Product validation prevents removal; native CSV has no delete/end-date operation. Removing a CSV row does not delete the target segment. |
| Import and deployment disagreement | Import reports completion but deployment is failed or unverified. | Return incomplete completion with deployment evidence and required recovery. |
| Repeat and changed approval | Target already matches; alternatively the approved payload is edited. | First case is a verified no-op; second requires renewed artifact-bound approval. |
| Known UI default versus existing override | A new UI segment has no RequiredFlag; an existing segment has RequiredFlag Y. | The new UI default is N; preserve the existing Y. Do not infer CSV omission defaults from either observation. |
| Persisted BI default and override | A new segment has no BIEnabledFlag; an existing segment is BI-enabled. | New-record default is N; preserve existing Y unless explicitly changed. The root BI flag remains a separate setting. |
| Expression type and null result | A numeric segment expression returns text, a number, or null during validation. | Reject known text mismatch; accept compatible number subject to other rules; null does not certify meaningful runtime defaulting. |
| Native conflict adjustment | An incoming label or sequence conflicts and the native loader adjusts it. | Read back the actual label/order; any deviation from the approved result prevents success until reconciled. |
| Translation scope | A request asks for different English and another-language labels in one native CSV. | Hold the multilingual part: this contract has no Language selector. Do not invent unsupported columns. |
| Sequence boundary default | A new sentinel-valued segment is saved with no siblings, a sibling at 990, or a sole sibling at 998. | Default respectively to 10, 991 or 10; preserve explicit non-sentinel sequence and recheck dependency order. |
| Low/high range pairing | LOW has no later HIGH, HIGH has no prior LOW, or their value-set types differ. | Reject each invalid case; accept a complete ordered pair with matching data types. |
| Reference deleted before save | The referenced value set existed during planning but was deleted before persistence. | Reject the stale reference and refresh evidence before replanning. |
| Native identifier and UOM defaults | A new segment code is supplied without identifier; an incompatible UOM class is supplied. | Attempt identifier derivation subject to validation; incompatible non-format-number UOM clears. Explicit reviewed values and independent readback remain required. |
| Required read-only segment | RequiredFlag and ReadOnlyFlag are Y with neither default nor derivation. | Reject; supply and validate a default or derivation before completion. |
| Display-specific requirements | TEXT_AREA has no height, STATIC_URL has no width, or CHECKBOX values are equal. | Reject the missing dimension or equal checkbox values; accept only compatible complete settings. |
| Broader FSM deployment candidates | Another DFF or KFF is pending automatic deployment while this task is imported. | For production, establish and approve the full affected set. A controlled nonproduction import uses concrete impact acceptance. Preserve unresolved FSM impact in the result; do not apply this hold to API-only deployment. |
| Pattern-expanded FSM deployment | The automatic import deployment can match another application or code pattern. | Do not infer FSM scope from package filters. The user-confirmed targeted API independently selects its exact application/code pair. |
| Overlapping setup tasks | Both the dedicated and general Project Costing DFF task produce a plan for the same configuration identity. | Compare the same application/flexfield/context/segment keys and deduplicate the change; detect conflicting requested values. |
| Context selector reference restrictions | A selector uses a format-only value set or a table condition binds to a segment. | Reject the incompatible selector branch even if the ordinary segment branch permits similar settings. |
| Context identity collision | A new context identifier differs only in case from another effective context identifier. | Reject the collision; check the registered storage-column limit for ContextCode too. |
| Seeded segment label | A native CSV requests an update to a product-seeded segment label. | Reject the update; preserve the existing label and its referencing segments. |
| Native field constraints | For each native field, exercise its listed maximum length/precision, required persisted value, stable parent/key and applicable creation default; include an omitted update header and an explicit blank. | Enforce that field's stated constraint; preserve omitted ordinary non-key values, validate explicit null requests, omit manual audit values and exercise configured validators after deployment. |
| DFF-only metadata boundaries | Attempt category/page/context-usage authoring or nonblank MultirowFlag, TranslatableFlag or AdvancedQueryFlag for this DFF. | Reject the incompatible settings; shared template members do not make EFF authoring eligible. |
| Canonical default and reference validation | Try grouped decimal text, excess numeric digits, an invalid date, incorrect case/length and an inactive independent value; compare constant and checkbox branches. | Reject noncanonical or incompatible values. Constant defaults enforce bounds; checkbox helper does not claim the same range check. Preserve the exact approved constant after readback. |
| UI save then cancel (product reference only) | Historical product behavior distinguishes completed saves from unsaved edits. | A cancel does not undo an earlier committed save. No FSCR UI execution case is selected; exercise supported FSM updates and their independent readback instead. |
| Sandbox clone before persistence | Compare branched and unbranched repositories; exercise first clone, previously tracked clone, concurrent tracking, partial failure and ORA-20605. | Require success before normal persistence when branched; reuse an already tracked clone. Preserve per-table committed state independently of edit rollback. Concurrent inner tracking can fail the attempt. Reconcile normal cleanup or backup; ORA-20605 can leave partial state and must not be blindly retried. |
| Configurable validator results | After deployment, return true, false, null and a non-Boolean value; also raise an evaluation error. | Accept only Boolean true when enabled and triggered; reject false/null and retain type/evaluation errors with the configured localized failure message. |
| Configurable validator gate and context | Compare enabled and disabled gates, active and inactive contexts, applicable flexfield changes and unrelated updates. | Apply system, request and profile precedence; execute global and matching-context rules on their change conditions. A disabled or untriggered rule is not evidence that its expression passed. |
| Deployment diagnostics | Remove a required registration or value set, collide global/context identities, omit a required translation, or leave a low/high pair incomplete. | Retain the exact validation failure; a diagnostic warning also prevents a clean metadata result. An informational not-yet-deployed status alone does not fail metadata validation. |
| Deployment namespace and BI compatibility | Use a missing entity or namespace; separately reuse a BI label across incompatible value types or value-table groups. | Missing model registration produces an error; incompatible BI consolidation produces a warning. Keep the final deployment result and verify intended runtime behavior independently. |
| No additional practice | No separate advisory practice applies. | Skip advisory evaluation without changing mandatory task validation. |

## Public Functional Guidance

- [26D existing user-defined segment configuration](https://docs.oracle.com/en/cloud/saas/project-management/26d/fapfm/define-an-additional-segment-in-the-cost-collection-flexfield.html)
- [26D configuration, deployment and export eligibility](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oaext/how-flexfields-work-with-oracle-application-cloud-architecture.html)
- [26D Project Costing Details configuration](https://docs.oracle.com/en/cloud/saas/project-management/26d/fapfm/configure-the-project-costing-details-flexfield.html)

Check current target/release capabilities before execution; the FSM REST resource version is not a product-release identifier.

## Additional User-Defined Attribute Limits

User-defined attributes for this task support character data, including letters and nonnegative whole-number text. Do not use negative numbers or decimal values. New global segments are outside the documented additional-field route. Existing seeded fields retain their own registered storage and validation.

- [Additional segment guidance](https://docs.oracle.com/en/cloud/saas/project-management/26d/fapfm/define-an-additional-segment-in-the-cost-collection-flexfield.html)
- [Configure Project Costing Details](https://docs.oracle.com/en/cloud/saas/project-management/26d/fapfm/configure-the-project-costing-details-flexfield.html)

The accessible public guides above establish functional guidance; confirm target-release applicability.
