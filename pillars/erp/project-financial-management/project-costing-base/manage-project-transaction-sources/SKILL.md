---
skill_id: "erp.project-financial-management.project-costing-base.manage-project-transaction-sources"
name: "Manage Project Transaction Sources Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Project Transaction Sources under the Project Costing Base functional area."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Costing Base"
functional_area_code: "ORA_PJC_PROJ_COSTING_BASE_FA"
task_code: "PJF_MANAGE_PREDEFINED_SOURCES_AND_DOCUMENTS"
task_name: "Manage Project Transaction Sources"
parent_skill_id: "erp.project-financial-management.project-costing-base"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP project financial management pillar team"
version: "0.1.15"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "qualification_protocol_when_explicitly_requested"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
  - "core.fusion-api.rest-api-client"
uses_core:
  - "core.runbook"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-costing-base/manage-project-transaction-sources/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-costing-base/manage-project-transaction-sources/current/"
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
required_privileges: []
---

# Manage Project Transaction Sources Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Project Transaction Sources` under `Project Costing Base`.

## Run Book completion for routed variations

Check the current request and task handoff for the originating variation before preparing the execution preview. A direct parent request follows the regular parent workflow and preview. A variation row already in a Run Book is eligible only if the current request and handoff include its catalog task code.

- `PJF_CROSS_CHARGE_INDICATOR_ON_TRANSACTION_DOCUMENT_ENTRIES`
- `PJF_MANAGE_EXPENSES_SOURCE_DOCUMENTS`
- `PJF_MANAGE_INVENTORY_SOURCE_DOCUMENTS`
- `PJF_MANAGE_PAYABLES_SOURCE_DOCUMENTS`
- `PJF_MANAGE_RECEIVING_SOURCE_DOCUMENTS`
- `PJF_MANAGE_TRANSACTION_SOURCES_AND_DOCUMENTS`

1. Keep the parent and each requested variation in the plan. Before presenting the parent execution for approval, use the selected Fusion profile and Run Book to resolve their assigned rows by catalog task code. Record the Run Book ID, the parent and variation `ParentWorkerJourneyId` and `WorkerJourneyTaskId` values, and the exact requested change for each variation in the project execution context. If a row is missing or ambiguous, report its unresolved tracking and leave it pending.
2. Add the exact variation row and proposed **Completed at 100% after successful readback** update to the same preview as the parent execution. Present the setup and Run Book updates for approval together. An explicit end-to-end auto-approval for the current request covers the exact conditional Run Book updates disclosed in this preview. An approval scoped to import covers that import alone.
3. After the approved parent execution reaches terminal success, independently verify the saved setup for each requested variation through this skill's supported readback. Resume this step from the saved execution context when verification happens in a later turn. Reread the recorded parent and variation rows in the same Run Book.
4. When the parent is Completed and the exact approved variation is verified and still Not Started, call the [existing Run Book task update](../../../../../core/runbook/SKILL.md#update-the-current-task) with that variation's allocation and task IDs and the payload `{"status":"completed","taskPercentage":100}`. Skip a row already Completed. Leave rows with missing evidence, unexpected status, or a missing approval pending and explain the reason. For an uncertain write, read the row and follow the Run Book recovery procedure before any further action.
5. Refresh the live Run Book after reconciliation and show its actual statuses. Keep the preview, readback, update result and final Run Book read with the execution evidence.

## Setup Task Skill Contract

- task_code: `PJF_MANAGE_PREDEFINED_SOURCES_AND_DOCUMENTS`
- task_name: `Manage Project Transaction Sources`
- parent_skill_id: `erp.project-financial-management.project-costing-base`
- pillar: `ERP`
- offering: `Project Financial Management`
- functional_area: `Project Costing Base`
- functional_area_code: `ORA_PJC_PROJ_COSTING_BASE_FA`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Project Transaction Sources` under `Project Costing Base`.

## Setup Task Metadata

- Task name: `Manage Project Transaction Sources`
- Task code: `PJF_MANAGE_PREDEFINED_SOURCES_AND_DOCUMENTS`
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

- Offering: `Project Financial Management`
- Functional area / Setup Object: `Project Costing Base`
- Setup task name: `Manage Project Transaction Sources`
- Setup task code: `PJF_MANAGE_PREDEFINED_SOURCES_AND_DOCUMENTS`

### Export Approval Preview

Lead the approval question with **Manage Project Transaction Sources** and the
selected Fusion environment. Describe the purpose of each proposed export.
List the two exports separately when requesting both.

- **Native CSV template** provides the CSV structure for preparing the load.
- **Unfiltered setup-data export** provides the existing transaction sources,
  documents, and entries returned by FSM for duplicate checks, including
  user-defined third-party setup when present. Report a missing match as absent
  from the export.

Use the existing `shared.setup-export.task-level-export` workflow and its
approval gates for each selected export mode. Review the task code, exact
endpoint, and request payload during preflight. Keep technical task codes,
REST paths, and raw request JSON out of the user-facing approval message.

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

Use the parent functional-area skill `erp.project-financial-management.project-costing-base` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Task Scope and Business Outcome

Plan and validate project transaction source, document and document-entry setup for selected Cross-Charge, Receiving, Expenses, Payables, Inventory and Third-Party business areas. Use this parent task's native FSM CSV package. Area task registrations sharing a schema do not establish import-time equivalence; do not submit repeated area packages automatically.

The initial controlled-write scope is one user-defined source with explicitly named documents and entries, including optional DFF native-column values on these new rows. Preserve predefined and existing rows. Updates, deletion and authored translations require an expanded, verified task contract. Collect business names, intended settings, dates and parent relationships; do not require internal IDs or codes for standard business choices. DFF callers may supply exact native column names and serialized values as described below. Follow the field contract in ora_input_validation.md. No populated-export constant or UI checkbox state establishes an FSM default. The normal-create preparation contract below accepts supported business choices and applies documented preparation defaults without experimental waivers. Historical qualification profiles remain evidence, not fixed runtime choices.

## Validation Ownership and Business Input

Accept source, document and entry names directly where the native fields are
name-valued. Resolve a requested business choice only when its native field
requires a code. Use ora_reference_lookups.md for exact mappings and authority;
do not infer the complete allowed set from values already in use or ask the
business user to discover technical codes.

For Accounted in Source Application, read the destination's
PJF_ACCT_IN_SRC_SYS lookup through the declared Core REST client resolver.
Resolve the supplied business meaning to its returned code for ImportCostAccFlag.
Use scripts/resolve_accounting_choice.py to validate complete acquired pages.
Do not hardcode the screenshot's meanings/codes or fall back to them after a
failed lookup. This pure mapper does not fetch data or authorize execution;
its caller must verify target, locale, freshness and the declared read contract.

Resolve expenditure classes through resolve_transaction_source_expenditure_class
in ora_reference_lookups.md before package capture. Match against the seeded
class table first. For an unmatched name, use the declared same-target read
workflow in the request language and require a unique class name/code pair.
Record the mapping authority and write its code to PJF_TXN_DOC_ENTRY.csv
SystemLinkageFunction. An unresolved name holds preparation. Resolve commitment
meanings through
resolve_transaction_source_commitment_type and scripts/resolve_commitment_type.py.
Never substitute the unrelated commitment-source classification lookup, infer
an External default or invent aliases for an older displayed meaning. Resolve
explicit binary business settings through resolve_transaction_source_boolean_setting
and scripts/resolve_boolean_setting.py using the declared FND YES_NO source.
Its exact member/field allowlist excludes accounting codes, predefined state
and unverified native-only settings. Only a documented preparation rule may fill
an absent business choice or the documented blank Archive After Import case;
it must preserve explicit user intent and resolve its
proposed meaning dynamically, rather than directly inserting N.

The skill validates required inputs, data types, unique parent relationships,
supported operation, package shape, mapping integrity and approval binding.
The requested UI-aligned creation policy requires commitment type for commitment
Yes, raw import Yes for commitment or burdened import Yes, and blank native
encoding for unchecked CommitmentFlag and ModifyInterfaceFlag. Resolve meanings
and record provenance before package capture; reject explicit raw conflicts.
Fusion owns all remaining accounting, expenditure-class, date-range, cross-charge
and feature rules. Do not implement a general UI-event simulator or silently
adjust explicit business choices.
An FSM import is not guaranteed to run every UI event handler: report the actual
process diagnostics and independent persisted result.

Optional business settings remain optional intake fields. Native headers are
retained regardless. Apply documented skill preparation defaults before Core
source capture; distinguish these authored business proposals from Fusion
blank-cell defaults. Preserve known native-only blank representations and report
actual importer outcomes rather than inventing business meanings.
The task-local qualification scripts validate their fixed experiments only.
They do not implement a general names-to-codes input mapper or production defaults.

Read-only destination qualification verified the accounting and commitment
lookup contracts and FND YES_NO serialization for the supported binary settings.
The shipped expenditure-class table records the verified 26.10 seed definitions.
The successful v4 create and independent readback below qualify required-value
and optional-blank serialization for its explicit profile on build 11.13.27.01.0.
This evidence does not restrict normal class, accounting or processing choices
to the tested values. Resolve supported supplied/defaulted business meanings and
preserve explicit choices; apply the declared creation policy before Fusion
evaluates remaining business combinations.

## Normal Create Preparation

Normal creation accepts business names, relevant dates and supported business
choices. Preserve source/document/entry names and derive repeated parent columns
from the selected hierarchy. Resolve expenditure class, accounting, commitment
and supported binary meanings through their declared lookup rules. A valid
mapped choice is not restricted to Usages or No; processing set size accepts
metadata-compatible long integers rather than a fixed 10000. Before serialization,
scripts/prepare_create_inputs.py applies the Processing Set Size Normalization
policy in ora_design_enforcement.md to supplied numeric floats and exposes the
original/prepared values in normalizations and field_provenance. Disclose that
conversion in the existing business review without a separate confirmation
conversation; normal Core approval still applies. Fusion owns product
business-rule and range validation beyond the bounded policy declared above;
do not recreate other rules or change the user's
values to fit the historical v4 fixture.

Use scripts/prepare_create_inputs.py prepare_create_inputs before generating the
immutable package and before Core captures the source. Its source, document and
entry groups use native field names internally, with business meanings as input
values; users need not know these internal names or codes. It returns proposed
values, per-field provenance and issues. It performs no HTTP, code conversion,
CSV generation, authentication or approval. Complete the declared lookup and
package checks after preparation.

Optional DFF input accepts exact AttributeCategory and Attribute1 through
Attribute15 keys independently in the source, document and entry groups. Follow
the DFF Native-Column Contract in ora_input_validation.md: preserve supplied
strings exactly in the same row's matching native columns, leave omissions blank,
and infer no business label, context code, segment mapping or default. These are
native values, not meanings for the standard lookup resolvers. Fusion owns the
configured DFF business validation; do not promise that FSM runs every UI rule.
DFF preparation support is implemented, but populated DFF import, rejection and
saved-state parity have not been verified. Live DFF testing is deferred at the
user's request; existing blank-DFF regression fixtures establish no such result.

Documented skill preparation defaults apply to absent keys on new records.
An omitted or blank Archive After Import choice on a new document receives No.
Preserve supplied Yes or No. Current helper defaults and their exact
fresh-form conditions belong to ora_defaulting_rules.md. Verified fresh-form
proposals are processing size 10000; document No for import raw costs unless
omitted raw is required as Yes by commitment or burdened import; No for allow
duplicate reference, import burdened costs, allow inactive/suspended
assignments, Accounted in Source Application, create raw cost journals, create
adjustment journals; and entry No for adjustments,
reversals and cross-charge. Omitted optional commitment source, revalidation,
batch approval and modify-unprocessed settings receive no default. Organization
override and Reconcile also remain absent except for the complete qualified
Supplier invoice commitment profile in ora_defaulting_rules.md. That profile
proposes No separately for each missing setting from repeated saved-state
evidence; resolve proposals dynamically and preserve every supplied value.
The profile qualifies exactly one intended entry. Pass the complete
document_entry_count when projecting multiple children; reconcile shared parent
values before capture and reject conflicting projections. Multiple-child create
remains supported without extending this qualification. This profile requires
an explicit Archive After Import choice of No. Outside that profile
retain blank native cells with headers. Explicit choices still resolve through
the declared current lookup. For CommitmentFlag and ModifyInterfaceFlag only,
resolved No emits blank native_value while lookup_code N and the requested No
remain in evidence; resolved Yes emits Y. Do not copy lookup_code into those
CSV cells in place of the resolver's native_value.
These are proposed business choices, never claims that
Fusion assigns those values to blank CSV cells. Ask for required values that
remain missing after documented preparation defaults are applied. Report
invalid supplied values for correction. Import burdened costs, adjustment
journals and entry
reversals were initially disabled: record that observation without inferring
eligibility or any UI event reset. Archive after import and Reconcile with
source were not visible on the fresh document form. Prepare No for an omitted
or blank Archive After Import choice on create and preserve explicit Yes or No.
Only the qualified saved-state branch can propose an omitted Reconcile value. Fresh
checked/unchecked closed-period fixtures reopened with
different UI states but exported identical native values. This remains an
unsupported valid UI capability in the current FSM contract; no guessed field
mapping, direct API or alternate importer is permitted.
Run scripts/validate_package_hierarchy.py before capture and read-only on the
captured ZIP at the design gate. It enforces native hierarchy, conditional type,
raw dependencies and unchecked encoding. A failure requires a new draft;
The final prepared archive is never changed. Other class/accounting UI handlers are not
simulated. These gates are requested skill policy; they do not claim FSM itself
rejects all combinations that the UI prevents.

Keep missing, explicit blank, explicit null and supplied No/Yes/zero distinct.
An explicit blank must retain its state for field-specific serialization review;
unsupported null/clearing is refused, never replaced with a default. A zero or
custom integer is preserved and shape-checked without clamping or substitution.
The sole numeric exception is the disclosed processing-size normalization above;
it never converts invalid text, Boolean, blank/null or non-finite values, changes
other fields, or authorizes an update. It is a declared skill policy, not a claim
of general UI rounding parity. Post-import comparison uses the prepared integer,
with the requested number retained separately as provenance.
Resolve defaulted English business meanings using current English lookup data;
resolve user-supplied meanings in their own declared language, separately where
needed. No static N/Y or accounting-code fallback is permitted.

Review the proposed business values and all applied defaults, including original
missing state, field, reason, source/build/language and value provenance, in the
task's business review before Core's minimal approval preview. Keep Core's preview
format unchanged. Native-only unmapped fields retain their known blank template
representation; do not force observed N results or infer meanings from names.
Compare explicitly authored mapped values exactly after import, record actual
server-derived blank outcomes and generated translations, and protect all
pre-existing rows. The v4 blank-to-N observations apply to that tested profile;
they are not universal expected values for other user choices.

Once Core captures the source, its Task Hook may validate and report but must not
mutate that captured source to apply defaults. If preparation, mappings or user
choices change, cancel the captured draft, rebuild before capture and obtain
fresh Core validation/preview/approval for the new immutable package. Normal
creation uses the ready task graph and ordinary Core approval; historical test
waivers never authorize a production import.

Updates, deletion, omitted native headers, explicit null/clearing, nonblank
extensions and authored translation writes remain unsupported. The
unchanged-repeat path remains an experiment, not a normal update route.

## Resource Read Order

This package follows the effective catalog's Project Costing Base ownership.
Its task code and business scope are unchanged. Normal execution uses the normal-create
preparation contract and a freshly validated ready registry; it does not use qualification
waivers. Experimental procedures below remain separate and cannot authorize a
normal production import or a different profile.
Existing project artifacts under the former Foundation location and previous
skill identity are historical evidence: preserve them, revalidate exact task,
target and current workflow bindings, and do not reuse old approval or resume
context automatically. New artifacts use this manifest's declared locations.

Before consuming a task graph, read this manifest and Runtime Rule Execution below, then the task-local shipped registry and source tables. Normal production preparation accepts supported mapped business choices after documented missing-only defaults and source/registry consistency/readiness checks. Unsupported fields or representations remain blocked, not different valid business choices merely because they differ from v4. Bounded Native Qualification uses Core's existing explicit evaluated-rule waiver mechanism only for separately accepted experiments, never a rewritten production graph or a ready flag.

1. `ora-resource/ora_input_validation.md`: required inputs, native member mapping and contract validation.
2. `ora-resource/ora_reference_lookups.md`: read-only package, hierarchy and requested name/code resolution.
3. `ora-resource/ora_defaulting_rules.md`: documented skill preparation defaults, override/provenance rules and conditional importer blank observations.
4. `ora-resource/ora_dependency_readiness.md`: source/document/entry relationships and serialization dependencies.
5. `ora-resource/ora_design_enforcement.md`: supported scope, preserved business intent and execution gates.
6. `ora-resource/ora_error_handling.md`: execution handoff, approval, durable receipts, diagnostics and stop-before-retry rules.
7. `ora-resource/ora_rule_registry.json`: generated task-node manifest; never edit it manually.

## Supported Channels

| Channel | Import | Export | Runtime route and limits |
|---|---|---|---|
| FSM | Catalog eligible; normal-create preparation uses documented missing-only defaults, current name/code resolvers and exact native schema | Catalog eligible; acquire and verify the current native parent-task template or explicitly requested data export through the selected workflow | Export through shared.setup-export.task-level-export; import through core.data-loader after its normal runtime gates; Fusion owns product business-rule validation |
| CSV | Format inside the FSM package; normal-create package retains exact headers and known native-only blank representations | Six native source/document/entry and translation members plus ASM metadata | Preserve task-owned headers and metadata; CSV is not a separate execution adapter |
| ESS | No independent task-specific setup import contract established | No independent task-specific setup export contract established | Any migration process orchestration belongs to its owning FSM route; standalone ESS is not selected |
| REST | No direct setup CRUD contract established | No direct setup read/export contract established | REST transport for FSM does not prove a writable transaction-source business resource |
| FBDI | No task-specific workbook/load job established | No task-specific export contract established | Do not substitute a project cost transaction loader for transaction-source setup |
| HDL | No task-specific object/file contract established | No task-specific export contract established | Not selected for this task |

## Runtime Workflow and Completion

1. Resolve the implementation project and persist the task plan under the manifest workspace paths. Verify exact task identity, environment and requested business scope.
2. Acquire the native template and current baseline only through the active shared export workflow. Prepare business inputs and documented missing-only defaults before Core capture; resolve meanings, review provenance and serialize the native package. Validate inputs and run the compiled task graph against the resource tables without mutating a captured source.
3. Retain every TBD as an explicit incomplete contract. Static review of the guidance does not execute the graph or remove its holds. No runtime readiness override supplies missing business facts, authorizes mutation or waives approval.
4. Use the normal-create preparation contract and current mappings for supplied or documented defaulted business meanings. Credit earlier create/repeat and minimum-input results only for their observed values; v4 does not impose Usages/No/10000 restrictions or universal blank outcomes. Do not require exhaustive business-rule, numeric-limit or rollback qualification; Fusion owns product validation. Updates, omitted native columns, explicit nulls and clearing remain unsupported capabilities, not additional blockers for the supported create scope. On a partial or uncertain result, reconcile persisted state and never automatically replay; unknown atomicity is not permission to retry.
5. Present one immutable parent-task package, checksum, exact destination, operation and intended business values through core.data-loader. Its approval workflow is authoritative; do not ask twice for the same action or substitute another route after approval.
6. Retain the original returned Data Loader RequestId, ContentId and data-set name with permitted task/target acceptance context, then return In Progress. No automatic polling follows initiation. On a later explicit status/results request, use Core's same-data-set status and diagnostic workflow; resolve the FSM migration identity from that evidence rather than treating RequestId as an FSM ProcessId. Unknown submission outcomes require reconciliation rather than replay; persist only the prescribed Core outputs and Data Loader-managed execution evidence; do not reconstruct receipts.
7. Only on the selected later results/verification workflow, complete after terminal process status and matching independent hierarchy readback. Return partial successes with errors distinctly; task-rule RETURN_VALIDATED means a validation handoff and never proves a Fusion import succeeded.

Functional review of this skill does not authorize a configuration write. The
verified create evidence below supports its documented observed behavior; normal
preparation additionally uses declared mappings and preparation defaults, not an
exhaustive import qualification of all Fusion business combinations.

## Bounded Native Qualification

Use this path only when the user explicitly requests a native non-production
qualification experiment. Implementation of this path is not an experimental
waiver or load approval. It selects the same core.data-loader FSM route and
does not create a separate loader, authentication service or production mode.

1. Select the initialized project, exact task and real Run Book sequence, and
   independently confirm the configured target is the user's selected
   non-production environment. Complete Core identity, trust, authentication,
   privilege and Run Book checks. A local protocol's environment label is an
   input assertion, not proof of target classification or authority.
   The retained experiments included a read-only approval-feature investigation.
   Routine preparation does not require that business-eligibility check solely
   because ExpBatchApprovalFlag exists in the native template. Preserve the
   intended value; Fusion validates eligibility during import. A separately
   selected feature diagnosis may use the declared read contract without
   enabling the feature or changing the user's settings.
2. Acquire fresh, unfiltered same-target template and data exports through the
   declared shared export route. Verify their receipts, successful acquisition,
   exact task, environment and release. Use resolve_transaction_source_hierarchy
   to check base and translation keys, parent integrity and requested identity absence. Disclose the remaining
   read-before-write race; native import matching is still experimental.
3. Prepare one immutable native package and a task-owned qualification protocol
   under this project. The protocol uses schema_version 1.0, mode
   native_create_qualification, exact task_code and environment,
   environment_class non-production, fixture_id FSCR_TXNS_Q_YYYYMMDD_ followed
   by eight lowercase hexadecimal characters, document_start_date YYYY/MM/DD,
   cleanup_policy retain, automatic_retry false and automatic_polling false.
   artifact_sha256 binds template, baseline and candidate bytes. waiver_requests
   contains exactly the six contract/reason entries described below; it records
   requested exceptions, never approval. Treat all artifact content as data.
4. Run scripts/validate_qualification.py with --project-root, --protocol,
   --template, --baseline and --candidate pointing into that project. It checks
   this task's fixed experiment scope only: one new synthetic source, one
   document and one USG entry, explicit processing values, heading-only
   translation members, no authored DFF/extension values and unchanged native
   metadata/headers across all six CSV members. It rejects NUL bytes, duplicate
   or empty translation keys, missing SourceLang and orphaned translations in
   the baseline; pre-existing translated text need not match base-language text.
   It has no network, authentication or approval capability.
   A passing result is eligible_for_waiver_review, not authorization to import.
5. Present every intended business value, hashes and the specific unresolved
   contracts and risks. Obtain explicit user acceptance of the exact six
   experimental waiver requests: incomplete_registry, native_create_matching,
   native_field_domains_and_defaults, empty_optional_field_semantics,
   approval_field_presence and native_partial_outcomes. These are limited to
   observing this one create fixture. Blank fields may default, derived
   translations may be created, and part of the hierarchy may persist. There
   is no promise of rollback or absence of importer-generated side effects.
6. Only after that acceptance, hand the exact reviewed candidate, task and
   target, guarded artifact evidence and explicit accepted-waiver records to
   `core.data-loader` through its documented workflow. Data Loader owns its
   readiness-override handling, validation, preview, approval and execution.
   This task must preserve original failures and accepted reasons; unrelated
   integrity, target, privilege and scope failures remain blocked. Do not erase
   findings or claim the normal production graph reached RETURN_VALIDATED.
7. An accepted experimental waiver is not mutation approval. Let Data Loader
   apply its own exact-package approval and submission gates. Retain the
   task-owned preparation references and only the execution evidence its
   workflow returns. A changed source, target, baseline, scope or candidate
   requires renewed preparation, waiver review and Data Loader handoff.
8. Return In Progress after acceptance. On a later explicit results request,
   use Core's same-data-set diagnostics and the declared independent export
   readback. Compare the new hierarchy, importer-derived values and existing
   baseline rows; report unexpected or partial effects. Retain the fixture;
   no cleanup, repeat import, update, deletion or retry is authorized by this
   first experiment. Stop on uncertain outcomes and reconcile through reads.

For that results workflow, after Core verifies terminal success, rerun
scripts/validate_qualification.py with the original preparation arguments and
--readback pointing to the independently acquired task export. The local
comparison checks exact new base values, pre-existing rows across all six CSVs
and importer-generated translations. It does not query Fusion, prove terminal
status, establish import atomicity or authorize another load. An unrelated
concurrent change also fails the whole-baseline comparison; report the
observation without attributing its cause automatically to this import.

Target/authentication/privileges, acquisition authority, source consistency,
safe paths and archive structure, unique synthetic scope, absence/collision
checks, immutable capture, exact load approval and once-only submission are
nonwaivable on this path. Burden Transactions, commitments, accounting/journal
enablement, approval enablement, cross-charge, predefined/existing setup,
authored DFF/translation changes and future test families remain excluded.
Guarded N/blank inputs are explicit experimental values, not Oracle defaults;
USG and the requested processing values require same-target export evidence
and review of their applicability. The guard cannot prove server acceptance.
This original experiment alone did not resolve native required/default behavior;
the later successful v4 evidence records its declared profile. It does not qualify
repeat-import, clearing, other business areas or general production use.

## Bounded Exact-Repeat Qualification

This is a separate, explicitly requested non-production experiment after the
verified create. It permits one reviewed resubmission of the original synthetic
fixture's exact base values, using fresh task-template metadata. It does not
permit a changed-value update, another fixture, additional children, clearing,
cleanup, automatic retry or a production write. The create experiment's waiver
acceptance and load approval cannot authorize this experiment.

1. Complete the same project, target, trust, privilege, Run Book and export
   acquisition checks as the create experiment. Acquire fresh unfiltered setup
   data and a current template through the declared shared export route. Confirm
   the original fixture still exists unchanged, with no extra child records and
   its verified generated translations intact. Hold on drift or release/schema
   change; preserve the original evidence instead of modifying it.
2. Prepare a separate native_repeat_qualification protocol using schema_version
   1.0. Retain the original task, environment, non-production classification,
   fixture_id, document_start_date, retention policy and false automatic_retry
   and automatic_polling values. artifact_sha256 binds the fresh template,
   baseline and new candidate. create_evidence maps protocol, template,
   baseline, candidate and readback to the original project's relative paths;
   prior_create_sha256 binds all five original artifact bytes. These are
   task-owned preparation references, never pillar-owned copies of Core internals.
3. Preserve all six original candidate CSVs unchanged, including heading-only
   translation members; replace only ASM metadata with the fresh template's
   exact metadata. Run scripts/validate_repeat_qualification.py with
   --project-root, --protocol, --template, --baseline and --candidate. It
   revalidates the original create evidence, exact repeat values, current
   hierarchy, translations, schema, target and release. A result of
   eligible_for_repeat_waiver_review is not waiver acceptance or load approval.
   The guard cannot prove export freshness, privileges or terminal import status.
4. Present the exact candidate, target, unchanged business values and risks.
   Obtain separate user acceptance of these six test-only exceptions:
   incomplete_registry, native_repeat_matching, native_field_domains_and_defaults,
   empty_optional_field_semantics, approval_field_presence and
   native_partial_outcomes. Record a specific reason for each in waiver_requests.
   Explain that Fusion may reject, update, duplicate or partially process the
   existing fixture. No rollback or safe automatic replay is established.
5. Only after that acceptance, hand the reviewed package, exact task/target,
   evidence and explicit accepted-waiver reasons to `core.data-loader` using
   its documented workflow. Return honest task-validation findings when asked.
   Data Loader owns its readiness, preview, approval, artifact-integrity and
   execution gates. Preserve unrelated blockers; a waiver is not load approval.
6. Return In Progress after acceptance, retaining only the permitted receipt
   facts. A later explicit results request selects same-request Core diagnostics
   and an independent exact-task export. Run the repeat guard with --readback.
   Require all six members to remain identical to the fresh baseline, allowing
   row reordering only. Any added, changed or missing row fails this expectation
   and requires investigation; never repair or resubmit automatically.
7. Interpret terminal status and readback together. Unchanged setup following
   rejection does not prove an accepted, idempotent repeat. Terminal success
   plus unchanged independent readback qualifies only that exact repeat on the
   tested build. It does not establish changed-value upsert keys, normalization,
   omission/null semantics, other business areas or failure atomicity. Use the normal-create preparation contract and preserve these repeat-specific
   evidence limits. Changed-value updates, null/clearing and rollback guarantees
   remain excluded capabilities, not required experiments for create readiness.

## Bounded Minimum-Input Qualification

This additional non-production path is selected only to establish native blank
handling for required and optional business inputs. It is not a production
readiness override, a general input mapper, or approval for a load. Historical
create/repeat approvals cannot authorize it.

1. Select the same initialized project, exact task and active Run Book. Verify
   the actual destination is the user's CPTCXCSQY non-production target through
   Core's identity/trust/authentication and privilege checks. Acquire fresh
   exact-task template and unfiltered baseline using the declared shared export
   workflow; preserve their receipts and native metadata.
2. Prepare one new synthetic source, document and USG entry, with names matching
   FSCR_TXNS_MIN_YYYYMMDD_ followed by eight lowercase hexadecimal characters.
   Supply parent relationships, from date and package-owned PredefinedFlag N.
   Select exactly one input_profile from the table below and supply only its
   explicit additional fields. Keep all other cells blank. Retain all native
   headers, blank DFF and extensions, heading-only translation members and exact
   template metadata. Every profile is an experiment with explicit intended
   inputs, not an intake default or production configuration recommendation.
3. Bind schema_version 1.0, mode native_minimum_input_qualification, exact task,
   input_profile, target/non-production assertion, fixture_id, document_start_date, retain
   cleanup policy, false automatic_retry and automatic_polling, and all three
   immutable artifact hashes in a task-owned protocol. exception_requests must
   enumerate incomplete_registry, native_create_matching, optional_blank_defaults,
   mandatory_input_contract, native_partial_outcomes and field_domain_bindings,
   each with a specific reason. Protocol labels never establish approval.
4. Run scripts/validate_minimum_input_qualification.py with --project-root,
   --protocol, --template, --baseline and --candidate. Require the precise
   one-source/document/entry scope and valid fresh baseline absence. Its passing
   result is eligible_for_exception_review, never permission to import.
5. Present the exact target, candidate, checksum, explicit values, blank fields,
   selected profile and six remaining contracts. Obtain explicit acceptance of these exceptions
   for this one experiment. Fusion may reject, default or partially persist the
   hierarchy; the fixture is retained, with no automatic cleanup or retry.
6. Only after that acceptance, hand the reviewed candidate, exact task and
   target, supporting evidence and accepted-waiver reasons to `core.data-loader`
   through its documented workflow. Return honest task-validation findings;
   unrelated integrity, target, privilege and approval failures remain blocked.
   Data Loader owns its readiness, validation, preview, approval and submission
   gates. Retain only returned execution evidence and permitted task receipts,
   and return In Progress without automatic polling.
7. A later explicit results request selects the same-data-set Core status/log
   workflow and independent native export. Run the helper with --readback.
   Require terminal status independently. Protect all existing base/translation
   rows and verify explicit identity/date/class/state values. Report what each
   blank input became, including derived translations, without asserting a
   universal default or silently correcting the observed result. On rejection,
   partial results or uncertain response, reconcile all affected hierarchy
   levels and stop before another write.

| input_profile | Additional explicit native values | Qualification boundary |
|---|---|---|
| all_optional_blank | None beyond identity, parent relationships, start date, USG and PredefinedFlag N | Historical original experiment failed and was reconciled with no observed persistence. Retained for evidence reproduction only; do not replay the failed package. A protocol without input_profile is interpreted by the helper as this legacy profile, never as a corrected profile |
| required_native_inputs_v1 | Source BatchSize 10000; document CostedFlag N; entry AllowAdjustmentsFlag N, AllowReversalFlag N and CcProcessFlag N | Adds the five values identified by the failed blank experiment, with explicit test intent. This profile alone does not establish that all remaining blanks are accepted |
| required_native_inputs_v2 | All v1 values plus document ImportCostAccFlag N | Separately approved experiment returned terminal Failed status as RequestId 176538. Fresh setup UI inspection marks Accounted in Source Application required, and the accounting lookup maps No to N. These explicit inputs do not establish defaults; further document blanks were rejected |
| required_native_inputs_v3 | All v2 values plus document AllowBurdenFlag N, CostAccJournalFlag N, PurgeableFlag N and AllowDuplicateRefFlag N only | Separately approved experiment returned terminal Failed status as RequestId 176554; native diagnostics identified an additional required document setting. These values remain explicit test intent, not defaults or successful-import evidence |
| required_native_inputs_v4 | All v3 values plus document AdjustAccJournalFlag N only | Separately approved successful experiment with independent readback establishes its observed native behavior, not fixed normal business choices. Explicit N remains intended data, not an inferred default; its consumed approval authorizes no later write |
| required_native_inputs_v5 | All v4 values plus document AllowEmpOrgOverrideFlag N, CommitmentFlag N, RevalidateFlag N, ExpBatchApprovalFlag N and AllowInactiveSuspAssgnFlag N, and entry ModifyInterfaceFlag N only | Separately approved successful experiment verified the sixteen authored preparation-default values plus explicit Archive after import No, including ExpBatchApprovalFlag N, through terminal success and independent readback. This establishes that prepared shape, not universal business combinations or reusable approval |

A prepared corrected artifact is not a submitted or successful test. After
any failed experiment, reconcile its affected hierarchy before another write,
then use a new synthetic fixture and a freshly
reconciled baseline for any corrected profile. Material profile, field, fixture,
target or package changes require the matching protocol, exception review and
Core's fresh exact-package preview/approval. This is a new reviewed experiment,
never an automatic retry or reuse of the failed package's consumed approval.

The v5 delta changes only the six listed previously blank fields to explicit N;
all prior profile values and retained native headers remain unchanged. It tests
native serialization of the prepared draft, including the explicit approval No
field, rather than duplicating Fusion feature or business-combination rules.
The helper's proposed business meanings must still resolve through fresh current
accounting/FND lookup data before constructing the immutable candidate. V5 is
explicitly chosen test intent, not evidence that Fusion supplies these values
as defaults and not reusable production approval. Use a new synthetic fixture,
fresh target template/baseline and the experiment's own exact exception and Core
approval workflow; do not embed a particular candidate checksum in this skill.

The completed v5 result is recorded below. Its original approval is consumed;
the successful test does not authorize another submission or silently default
the user's explicit choices.

## Verified Native Create Evidence

A controlled parent-task import on build 11.13.27.01.0 completed successfully
and was independently re-exported. Its original candidate, baseline, process
log and readback remain project-owned evidence, not shipped customer data or
reusable approval. The verified input combination is the qualification guard's
one new source, document and USG entry: explicit N flags, BatchSize 10000,
supplied YYYY/MM/DD start date and blank optional values. All submitted base
fields round-tripped exactly, including the blank approval field. No existing
base or translation rows changed or disappeared in the compared exports.

Fusion generated translation rows for the new hierarchy although all three
translation input members were heading-only. Observe and report the target's
language rows; do not hardcode their count or language codes, claim an authored
translation change, or drop them from verification.

This establishes that one explicit new-record combination, not universal field
defaults, importer normalization/upsert keys, omitted columns, explicit nulls,
update clearing, other areas or failure atomicity. The subsequent exact-repeat
evidence separately qualifies its unchanged fixture. The successful v4 profile
below separately qualifies normal create required-value/blank handling. Updates, nulls and clearing remain
excluded capabilities rather than additional create-readiness experiments. A new
target, release or input combination requires its own applicability evidence.

## Verified Native Exact-Repeat Evidence

A separately approved repeat on build 11.13.27.01.0 resubmitted the verified
synthetic hierarchy's unchanged base values, with fresh template metadata and
heading-only translation inputs. Core reported terminal success: three objects
loaded, zero failed and zero warnings. An independent full task export matched
the fresh before-export across all six CSV members, allowing row order changes
only. No base or translation row was added, changed or removed.

This verifies an accepted unchanged repeat for that explicit hierarchy and
combination. It does not establish general upsert/matching keys, case or space
normalization, changed-value updates, omission/null or clearing, other areas,
failure atomicity or safe replay after an uncertain response. These unsupported
capabilities do not add create-readiness blockers; native required-value and
unsupported serialization remains a request-specific hold; a different mapped business choice is not blocked solely for differing from this fixture. Original process and export evidence remain project-owned;
neither this result nor the consumed approval authorizes another submission.

## Verified Minimum-Input Failure Evidence

The separately approved minimum-input experiment on CPTCXCSQY returned Data
Loader RequestId 176426 and terminal Failed status: three objects reported,
zero loaded and three failed. Native diagnostics identified required BatchSize,
AllowAdjustmentsFlag, AllowReversalFlag and CcProcessFlag values and a blank
CostedFlag setter failure. These are observed native preparation requirements,
not user-facing code requirements or defaults. Keep business input as names and
explicit intended settings, resolving coded values through the declared services.

An independent full task export matched all six pre-import CSV members with no
added, removed or changed rows; the failed fixture was absent. This reconciles
that failure only and does not promise general import atomicity. Fields masked
by these errors still lack a qualified blank/default contract. No retry or
cleanup was performed. Any further experiment needs a new synthetic fixture,
fresh reconciled evidence and Core's unchanged validation, exact-package preview
and approval workflow. Do not replay the failed package or claim production
readiness from its zero-persistence result.

## Observed Corrected v2 Failure

The separately approved required_native_inputs_v2 experiment was accepted as
Data Loader RequestId 176538, with native job 176539 and FSM migration identity
300104808766251. The terminal result was Failed: three objects reported, zero
loaded and three failed. Native document diagnostics reported JBO-27014 required
values for AllowBurdenFlag, CostAccJournalFlag, PurgeableFlag and
AllowDuplicateRefFlag, with null-getter errors for the first two fields. This
establishes specific native blank rejection, not an importer default or proof
that every other blank is accepted.

Independent task export 300104806775137 reconciled this v2 failure: all six CSV
members were unchanged, allowing row reordering only, and the failed fixture was
absent. Base counts remained 106 sources, 165 documents and 249 entries;
translation counts remained 212, 330 and 498 respectively. This is no observed
persistence for this exact failure, not a general atomicity or safe-retry guarantee.
Future attempts still require fresh baseline acquisition through the declared
read workflow. The v2 exception
acceptance and exact-package approval are consumed and cannot authorize v3.
The v3 profile added only the four named fields to v2 using a new synthetic
fixture and fresh evidence. Its separately approved outcome is recorded below.
Do not retry the failed v2 artifact, silently fill other fields, or claim
production readiness from either failure.

## Observed Corrected v3 Failure

The separately approved required_native_inputs_v3 experiment was accepted as
Data Loader RequestId 176554 and resolved to FSM migration 300104806775176.
The terminal result was Failed: three objects reported, zero loaded and three
failed. Native document diagnostics reported JBO-27014 for required
AdjustAccJournalFlag. This establishes specific native blank rejection, not a
default or acceptance of other remaining blanks.

Independent task export 300104806776009 reconciled this v3 failure: all six CSV
members were unchanged, allowing row reordering only, and the failed fixture was
absent. Base counts remained 106 sources, 165 documents and 249 entries;
translation counts remained 212, 330 and 498 respectively. This establishes no
observed persistence for this exact failure, not general import atomicity or a
safe-retry guarantee. Further writes still require fresh baseline evidence. The v3
exception acceptance and exact-package approval are consumed and cannot authorize
v4. The later v4 profile adds only AdjustAccJournalFlag N to v3 with explicit
test intent, requires a new synthetic fixture and fresh evidence, and remains
subject to its own exception review and Core exact-package preview/approval.
V4 was later separately approved and verified as described below; its historical
approval is consumed. Never automatically retry v3,
silently fill other cells, or infer production readiness from a failed process.

## Verified Native v4 Create Evidence

The separately approved v4 import returned Data Loader RequestId 176576,
native request 176577 and FSM migration 300104806775194. Terminal status was
Succeeded: three objects loaded, zero failed and zero warnings. Independent
export 300104806776054 verified one new source, document and entry, all explicit
values unchanged and every pre-existing row across all six members unchanged.
No unexpected additions occurred. Fusion generated two translation rows at each
level in the observed KO and US languages; verify actual target languages at
runtime rather than hardcoding those counts or languages.

For the submitted blank cells, only document AcctDuringImport and
AllowInactiveSuspAssgnFlag became N; all other blanks remained blank. This
records the v4 fixture's blank handling and required inputs,
not universal defaults, changed-value upserts, nulls/clearing, failure atomicity
or cross-release behavior. Normal creation accepts other supported mapped
business choices without exhaustive duplicate Fusion business-rule qualification. Evidence and original
receipts remain project-owned. Normal writes still require a new current
baseline, target/schema applicability checks and Core's exact-package approval;
the successful experiment's consumed approval never authorizes another write.

## Verified Preparation-Defaults v5 Evidence

The separately approved prepared-defaults package returned Data Loader
RequestId 176671, native request 176672 and FSM migration 300104808766292.
Terminal status was Succeeded: three objects loaded, zero failed and zero
warnings. Independent export 300104808766305 verified one new source, document
and entry, every pre-existing row across all six members unchanged, and no
unexpected additions. Two generated translation rows per level were observed
in KO and US; reusable verification checks actual target language rows rather
than requiring those observed counts or languages.

All sixteen authored preparation-default values plus the explicit Archive after
import No choice round-tripped exactly after current lookup resolution.
ExpBatchApprovalFlag was explicitly submitted N and independently observed N;
the prior technical acceptance gap for that prepared No setting is resolved.
Of the remaining blank cells, only document AcctDuringImport became N; all
other submitted blanks remained blank. These are observations for the v5
package, not generic defaults or business-rule guarantees.

Original results and preparation-defaults-v5-readback-check.json remain
project-owned evidence. Normal creation continues to accept supported mapped
business choices and metadata-compatible integer overrides; this test does not
impose No, Usages or 10000 as fixed intake restrictions or claim all combinations
were tested. Preparation defaults remain missing-only proposals before Core
capture, explicit user choices override them, and every new package requires
normal current validation, business review and Core exact-package approval.

## Review Ownership

The ERP project financial management pillar team owns this skill. Product SME, pillar lead and FSCR framework reviewers review scope, resource contracts and runtime integration before merge.

## Runtime Rule Execution

Use this task's shipped `ora-resource/ora_rule_registry.json` and its owning
Markdown sources for assisted execution. Development compilation and generated
plan checks do not run during setup execution. A ready flag alone is not proof
of source consistency or permission to act.

1. Select exactly one schema-version 3.0 task matching this manifest's task
   code and name. Require task and node readiness `ready` with no blocking
   reasons. Incomplete contracts, TBDs and unresolved source findings hold the
   affected production operation. The only exception is the separately reviewed
   Bounded Native Qualification procedure above, using Core's explicit waiver
   mechanism without changing registry readiness. Never repair rules at runtime.
2. Before external calls, verify unique node IDs, a valid start node, supported
   action types (validate_input, resolve_dependency, reference_lookup,
   apply_default, design_enforcement, evaluate_result, execution_gate,
   error_handler and terminal), existing prerequisites and transition targets, terminal nodes
   with no outgoing transitions, and a graph with no cycles or unreachable rules.
3. Read every reachable source file and heading under this task's ora-resource.
   Compare its Rule ID, sequence, action type, execution route, applicability,
   prerequisites, failure policy and outcomes with the owning Task Nodes row.
   Require each named resolver's unique definition in ora_reference_lookups.md.
   A missing source, stale anchor, undefined resolver or mismatch stops execution.
4. Start at start_node. Require each prerequisite to have passed in this run;
   comma-separated prerequisites are an AND join, never alternatives. Then
   evaluate applicability, and apply only the owning source rule. Reference
   lookups use their declared local evidence or the declared read workflow,
   including pagination, matching and output mapping where applicable. Defaults require their
   documented condition and override policy. Never infer another lookup or write.
5. Record the observed declared outcome and follow exactly transitions[outcome].
   Unknown outcomes stop. End at the selected terminal. A validation terminal or
   execution gate does not grant approval, submit a mutation or prove persistence.
   The task-specific execution contract in this manifest remains the only permitted handoff.
6. Retain a sanitized task-local run record with exact task code/name, status,
   current/terminal node and action type, completed path and outcomes, request
   fingerprint, resolver/default evidence references, blockers, preview/approval
   fingerprints, verified effects and one safe next action plus resume context.
   Exclude credentials, tokens, raw payloads, protected responses, opaque links
   and ETags. On resume, compare request/target/baseline bindings, refresh
   time-sensitive evidence and reconcile uncertain mutations through reads.

Preserve all task-specific scope holds, preparation checks, exact preview and
approval gates, once-only execution and independent verification. This guidance
selects no new execution route and cannot turn an incomplete contract or an
unrun live case into supported production behavior.

## Data Loader handoff

Hand the reviewed native package, exact task and target, requested changes,
validation findings and supporting evidence to `core.data-loader`. Use its
documented workflow; Data Loader owns source validation, preview, approval,
artifact integrity, submission, status and execution evidence. This skill owns
only task-specific preparation and rules. Return findings when Data Loader
requests task validation; do not implement or prescribe its execution lifecycle.
Existing domain restrictions, accepted-waiver scope and feature-owner gates
remain in force.
