---
skill_id: "scm.procurement.suppliers.manage-simplified-collaboration-messaging-configuration"
name: "Manage Simplified Collaboration Messaging Configuration Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Simplified Collaboration Messaging Configuration under the Suppliers functional area."
layer: "pillar"
pillar: "SCM"
offering: "Procurement"
functional_area: "Suppliers"
functional_area_code: "ORA_EGP_SUPPLIERS"
task_code: "ORA_CMK_MNGE_SIMPLIFIED_COLLAB_MSG_CONFIG"
task_name: "Manage Simplified Collaboration Messaging Configuration"
parent_skill_id: "scm.procurement.suppliers"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "SCM procurement pillar team"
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
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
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
    default_location: "project/{project_id}/artifacts/pillars/scm/procurement/suppliers/manage-simplified-collaboration-messaging-configuration/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/scm/procurement/suppliers/manage-simplified-collaboration-messaging-configuration/current/"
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
  - "Declared CMK setup operations may change messaging configuration after their owning approval gate."
required_privileges:
  - "Privileges for the selected CMK operation, environment and setup scope."
---

# Manage Simplified Collaboration Messaging Configuration Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Simplified Collaboration Messaging Configuration` under `Suppliers`.

## Progress and Continuation Guidance

Read Customer Progress and Continuation Disclosure in
[ora_error_handling.md](ora-resource/ora_error_handling.md#customer-progress-and-continuation-disclosure)
for permitted CMK handoffs. Explain the current component and remaining
business-document scope before delegating, without adding an approval gate.
Use [Shared Workflow Contracts](#shared-workflow-contracts) for Loader reports
and requested status. This guidance adds no export, import, polling, retry,
batching or cross-task execution route.

## Supported Execution Route

This task supports FSM task-CSV export/import only. REST is limited to the
read-only GET lookups explicitly declared by this skill. No business-resource
REST POST, PATCH, PUT, DELETE, batch, action export or direct UI setup is a
supported creation/update route. Availability in describe does not authorize
another route. The existing shared FSM export and Core Data Loader services
own their own technical transport calls; those services are the authorized
FSM route, not direct CMK business REST operations.

Normalize a customer business requirement, resolve current readable references,
obtain the exact-task template and setup baseline through the shared exporter,
prepare the qualified native CSV/ZIP representation, and use Core Data Loader
plus Task Hook validation and approval. Verify the actual FSM result and every
intended saved field through a fresh exact-task export. Never count a prior
REST result as FSM acceptance evidence. A missing safe native representation
is a specific preparation blocker, not permission to switch routes.

For a composition that needs a package, look in the active project for a
completed header-only template before requesting a new template export. Reuse
it when its target, task, release, schema, provenance and source hash qualify
under the [composition input contract](ora-resource/ora_input_validation.md#configuration-task-composition).
Keep the separate before- and after-import data evidence for verification.
A completed same-project baseline may be reused when its target, scope, schema
and freshness satisfy the composition rules.


## First-Time Customer/Account Messaging Properties

For a new association with existing customer/account/provider references, use
reference_profile native_customer_account_first_create_fsm and operation
qualify_first_customer_account_property_fsm, or select that profile on the
property component of qualify_configuration_task_composition_fsm. Follow
[First Customer Account Property Inputs](ora-resource/ora_input_validation.md#first-customer-account-property-inputs),
[independent references and native field bindings](ora-resource/ora_reference_lookups.md#first-customer-account-property-reference-profile)
and [the first-create design gate](ora-resource/ora_design_enforcement.md#first-customer-account-property-design).
A prior messaging association is not required. A complete native baseline
supplies collision evidence; current public master reads supply identities.
A separately approved genuine header-only template is still required before
preparation, followed by normal Core Data Loader and Task Hook approval.
Verification is verify_first_customer_account_property_fsm or post_import_verify
with the same profile and actual approved result plus full before/after exports.
This is authored construction support; native acceptance and saved-state
verification remain NOT_RUN until their own actual project evidence exists.
The represented-account profile and other supplied BU/site/provider restrictions
remain intact. No private property endpoint, dummy row or alternate write is used.

## Supported Operation Matrix

For a business request containing multiple supported records in this task,
use qualify_configuration_task_composition_fsm as the default package workflow.
Retain the complete requested scope in one ZIP without adding example rows or
splitting components into separate imports. For one new account, its physical
ship-to assignment and an explicitly Enabled outbound PO rule on the same
supplier site and Procurement BU, select native_supplier_po_enabled_composition_fsm
under the composition operation. If the business requirements also request
one new supplier partner property for the same supplier site, BU and saved
provider that owns the Active outbound PO connection, include it in the same
configuration ZIP. Derive this four-row scope from the requirements without
asking for CSV or task names. Use the qualified primary File Export method or,
when the requirements explicitly route the PO through Email, the exact saved
Email method and recipient verified by the Active Email provider profile.
When the requirements specify only a new supplier association and preserving
existing routing, use the supplier property create path and preserve all
routing rows. An Email delivery method alone does not request a new route. Follow the
[bounded input and package contract](ora-resource/ora_input_validation.md#configuration-task-composition),
including post-import callback verification and exact saved-state comparison
of every requested row and prior property. Once the supplier, site and
Procurement BU are resolved in the active Run Book, run the read-only payment
check at business intake, even if the new provider is still pending. Surface
an ineligible site before requesting Configuration exports or building the
ZIP. Keep the fresh payment read immediately before the immutable import
preview.
For one new customer-account messaging association and one explicitly Enabled
outbound invoice rule on the same existing account, select
native_customer_invoice_enabled_composition_fsm under the composition operation.
Select it directly from the BRD’s account-scoped association and Enabled
invoice routing requirements without requiring the implementer to name the task
or request one ZIP, unless the user selected a different supported plan.
Use the [two-row input contract](ora-resource/ora_input_validation.md#configuration-task-composition)
and one approved ZIP, with the exact saved provider and Active outbound invoice
connection as references. Verify both additions and preservation across all
eight datasets after the actual native result.
The explicitly selected Staged Supplier PO profile below retains one accepted complete stage plan and
uses only its declared sequential imports; it is not a failure fallback. An
explicitly selected standalone or bounded operation retains its declared scope; if the request exceeds that
scope, return the conflict for clarification rather than dropping records.
Task boundaries and Core Data Loader's approval lifecycle remain unchanged.

This matrix summarizes existing resource contracts, not live acceptance or new
execution authority. Every profile needs its declared current request, target and references. Import
profiles additionally need field mapping, collision/package checks, active Run
Book preparation and Core Data Loader approval; read-only qualification does
not require an import package or approval. Preparation and graph readiness do not prove
that Fusion saved the intended configuration. Provider, delivery, format,
message-definition and connection scope belongs to the
[provider task matrix](../manage-collaboration-messaging-service-providers/SKILL.md#supported-operation-matrix).

Use this matrix first to select the operation or component profile from the
business request. Field lists summarize the linked owning contracts; they do
not grant arbitrary updates, clears or fields beyond those contracts. Read the
linked input, reference and design rules before preparation.

For rows marked **FSM**, follow [Shared Workflow Contracts](#shared-workflow-contracts)
for the Run Book, exporter and Data Loader handoffs. Existing environment,
feature, privilege, schema, reference and collision checks still apply.
Read-only and acceptance rows retain their separate declared routes. A verifier
names the follow-up contract, not an automatic operation or a claim that the
current run passed.

| Operation / profile | Supported fields / scope | Prerequisites | Exclusions | Preparation / execution route | Verifier |
|---|---|---|---|---|---|
| First customer/account property — qualify_first_customer_account_property_fsm | One new association from independent current customer/account/provider references; fifteen-column field map; valid with zero prior messaging rows. | Current master joins, full native conflict checks, existing Service Provider and qualified codes. | No dummy/context row, private-property API, implicit update, master write or supplied customer BU under this bounded profile. | FSM first-create graph, existing Run Book preparation and Core Data Loader/Task Hook gates. | verify_first_customer_account_property_fsm; actual native success, all fifteen cells and all eight objects preserved. |
| Partner properties — ensure_partner_setup | Supplier/site/BU or customer/customer-wide/account scope; provider; qualified partner identifier/type, DVM, application-partner code and customer BU. [Representation](ora-resource/ora_input_validation.md#partner-representation-contract). | Exact existing master/scope identities; provider stored flag; qualified fifteen-column profile and effective-value rules. | No master/connection creation; updates and renames need their own contract; no guessed IDs or blanket clear semantics. | FSM: Prepare Partner Properties CSV ZIP; reconciliation may return verified reuse. | post_import_verify; actual requested values and preserved existing state. |
| B2B account — create_account_number_fsm | AccountNumber, SupplierNumber, VendorSiteCode and ProcurementBU. [Four-field contract](ora-resource/ora_input_validation.md#native-fsm-account-number-creation). | Existing supplier/site/Procurement BU; exact native schema; complete account collision checks. | No supplier-level account, master creation, ship-to row, maintenance or extra account attributes. | FSM: Prepare Account Number CSV ZIP. | verify_account_number_fsm. |
| Physical ship-to — create_ship_to_assignment_fsm | Existing account and physical location; ShipToLocationId/Code plus supplier/site/BU/account references; customer-location cell empty. [Seven-field contract](ora-resource/ora_input_validation.md#native-fsm-physical-ship-to-assignment-creation). | Saved account; same-parent supplier/site/BU/location references; no existing/conflicting assignment. | No account/master creation, customer-location substitution, update or reassignment. | FSM: Prepare Ship-To Assignment CSV ZIP. | verify_ship_to_assignment_fsm. |
| Account + physical ship-to — create_account_ship_to_combined_fsm | One new four-field account and one seven-field physical assignment, sharing account and supplier/site/BU values. [Combined contract](ora-resource/ora_input_validation.md#combined-account-and-physical-ship-to). | Exact bounded package-local account relationship; current physical-location and no-collision evidence. | No customer-location, master, property, routing, activation or settings additions inside this projection. | FSM: Prepare Combined Account and Ship-To CSV ZIP; retain existing standalone contracts. | verify_account_ship_to_combined_fsm; both additions and all-eight-object preservation. |
| Customer location — create_location_code_fsm | LocationCode, current customer/site references, complete ship-to/bill-to purposes and applicable account-site fields in the thirteen-column schema. [Field contract](ora-resource/ora_input_validation.md#native-fsm-customer-location-code-creation). | native_customer_party for represented ship-to sites; native_customer_bill_to with customer_account_finder for physically bill-to-only sites; complete same-site joins. | No invented IDs, purpose suppression, separate purpose-only codes on a dual-purpose site, multiple codes for one site or unqualified domains. | FSM: Prepare Customer Location Code CSV ZIP. | verify_location_code_fsm; all intended cells and previous rows. |
| Initial settings — configure_initial_settings_fsm | Qualified processing values, delivery-type MaximumMessageSize and document-property string/numeric values on existing identities. [Field/unit contract](ora-resource/ora_input_validation.md#native-fsm-initial-settings-inputs). | Current meanings, units, encodings, bounds and dependencies; exact existing rows; document properties resolved by business label. | No new global/type rows, guessed units, unknown property semantics or changes to unspecified cells. | FSM: Prepare Initial Settings CSV ZIP; same-value settings return a separate no-change result. | verify_initial_settings_fsm; changed cells, retained identities and preserved state. |
| Outbound routing — create_document_routing_fsm | DEFAULT, SUPPLIER_SITE, CUSTOMER or CUSTOMER_ACCOUNT scope qualified per selected document; existing saved document/provider/connection; qualified eight-cell native row and JSON Data. [Routing fields](ora-resource/ora_input_validation.md#native-fsm-document-routing-creation). | Exact current header contexts and generated-key contract; existing relationships; duplicate-scope checks; supplier/site/BU when applicable. Customer/account profiles require the [current scope and identity qualifier](ora-resource/ora_reference_lookups.md#customer-document-assignment-assessment); account scope cannot fall back to customer scope. | Disabled top-level rules, plus one explicitly Enabled Invoice Outbound rule at CUSTOMER_ACCOUNT scope with a saved Active connection. Enabled supplier PO has separate bounded composition and staged profiles. No invented IDs, master creation or transactional PO. | FSM: Prepare Document Routing CSV ZIP; disclose activation for an Enabled invoice rule or the possible communication-method callback for a supplier-site rule. | verify_document_routing_fsm; intended rule, actual coupled effects and prior-state preservation. |
| Request-derived composition — qualify_configuration_task_composition_fsm | Requested row vector, explicit field states, requirement links and parent edges across the eight task BOs. [Composition input](ora-resource/ora_input_validation.md#configuration-task-composition). | All selected component and relationship contracts; verified existing parents or qualified intended parents; reproducible immutable ZIP. | No arbitrary batching, omitted rows, silent splitting or example-count admission rule; unqualified edges retain qualification/exception gates. | FSM: Prepare Configuration Task Composition CSV ZIP; one task package. The bounded Enabled supplier PO profile requires a fresh payment read before preview. | verify_configuration_task_composition_fsm; approved-intent counts, each component and complete preservation, plus CMK callback and unchanged payments for the Enabled supplier PO profile. |
| Staged supplier PO — qualify_configuration_staged_fsm; native_supplier_po_enabled_staged_fsm | Explicit complete stage plan for account, physical mapping and Enabled supplier-site PO routing; optional separately requested create-only association. [Staged contract](#staged-supplier-po-configuration). | Saved account verified before mapping; every predecessor verified; final fresh payment check before routing preview; current Active provider-owned connection and qualified native Enabled representation. | No silent split, property relink, skipped stage or inferred native acceptance; repeated-task live acceptance remains unverified. | FSM: existing Core Run Book preparation, Core Data Loader and Task Hook approval for each immutable stage ZIP. | verify_configuration_stage_fsm; intermediate stage_verified only, whole-plan success only after final saved rule, callback, payments and preservation checks. |
| Read-only supplier property — qualify_existing_supplier_property | Retained exact supplier/site/provider expectation and represented property values. [Read-only input](ora-resource/ora_input_validation.md#read-only-supplier-qualification-inputs). | Same target and declared current feature/identifier/property reads; retained private expectation. | No create/import qualification or whole-task readiness claim. | Declared read-only Core REST qualification plan; no import package. | Current scoped comparison only; qualification terminal. |
| Existing task-data migration — shared task export / task-CSV import | Complete supported members and relationships. [All-object validation](ora-resource/ora_input_validation.md#all-object-package-validation). | Exact task, compatible current native package and complete all-object validation. | No inferred object creation; configuration-package migration remains on its separate project/package workflow. | Shared task exporter then Core Data Loader FSM; preserve supported relationships. | Actual native result plus scoped saved-value and preservation comparison. |

For native export-based import verification, bind the original approved intent and immutable ZIP
hash to the actual terminal native result and available per-object logs. Use
fresh complete same-target before/after exports to compare every intended cell,
identity and relationship, and preserve prior rows and unspecified cells across
all eight task objects. Missing, partial or differing evidence blocks a verified
result; report actual saved effects separately and never infer rollback.

Retained REST-write and operator-setup descriptions in the detailed resources
do not override [Supported Execution Route](#supported-execution-route). Missing
native field coverage remains a blocker. Offering and functional-area selection
remain owned by the existing routing workflow; this task does not change the
selected project context.

**Evidence status:** a declared contract or ready graph is not a live pass.
Apply [Configuration Composition Qualification](ora-resource/ora_design_enforcement.md#configuration-composition-qualification)
for each relationship. Historical results without a compatible, inspectable
evidence bundle cannot establish current support. A governed experimental
attempt remains experimental until its native result and saved state qualify.

The matrix does not qualify arbitrary batching, master creation, every update
or clear variant, or transaction delivery. Every requested location cell and
setting needs a qualified representation; missing coverage returns the exact
field/profile gap rather than silently dropping a requirement.

### Evidence Status

Evidence inventory reviewed on **2026-11-18**. Each column is independent:
**Authored** means a declared contract exists; **Graph** means the current
registry recompiles from its source, is ready, and passed the linked offline
suite. Graph validation does not test every field or emulate Fusion. **Native
import** requires an actual terminal result, while **Saved state** requires the
profile's intended-value, relationship and preservation comparison. A submission,
UI observation or metadata read cannot substitute for either result.

**Not established** means compatible evidence was not located in the retained
sources reviewed here; it does not assert that nobody has ever run the profile.
**Recorded** cites a retained result summary; **Reported** has weaker provenance
specified below. Neither extends acceptance to untested fields, relationships,
releases or models. N/A marks a stage outside that operation's scope.

The tables describe evidence, not new admission gates. Supported construction
contracts still use their current request/target qualification; a historical
customer bundle is not a new runtime prerequisite. Every new execution retains
its own approval, native-result and verification checks. No activation, message
processing, delivery or rollback is established by setup evidence alone.

The [configuration regression tests](noship/tests/) cover the structural rules.
The [provider regression tests](../manage-collaboration-messaging-service-providers/noship/tests/)
also check both composition graphs.

| Profile / tested scope | Authored | Structural | Native import | Saved state | Release / evidence |
|---|---|---|---|---|---|
| Partner-property creation / reconciliation | Yes | Graph | Not established | Not established | No accepted release established |
| B2B account creation | Yes | Graph | Not established | Not established | No accepted release established |
| Physical ship-to assignment | Yes | Graph | Not established | Not established | No accepted release established |
| Combined account + physical ship-to | Yes | Graph; focused relationship tests | Not established from a retained native bundle | Not established | 11.13.26.10.0 construction model; [relationship contract](ora-resource/ora_design_enforcement.md#supported-same-package-account-relationship) |
| Customer location: native_customer_party | Yes | Graph | Not established | Not established | No accepted release established |
| Customer location: native_customer_bill_to | Yes | Graph | Not established | Not established | No accepted release established |
| Initial settings: changed values / no-change result | Yes | Graph | Not established; no-change does not require an import | Not established for either outcome | No accepted release established |
| DEFAULT / SUPPLIER_SITE Disabled outbound routing | Yes | Graph | Not established | Not established; coupled effects unverified | No accepted release established |
| CUSTOMER / CUSTOMER_ACCOUNT Disabled outbound routing and standalone CUSTOMER_ACCOUNT Enabled Invoice Outbound routing | Yes; per-document qualification required | Graph; [scope/field regressions](noship/tests/test_customer_document_routing_contract.py) | Not run for these authored profiles | Not run | 2026-11-19 current-model assessment distinguishes invoice account scope from acknowledgment customer scope; metadata does not prove create acceptance. |
| Combined Enabled supplier PO with new supplier partner property | Yes, qualified File Export or Email | Graph and offline four-row contract checks | Not run for the combined four-row ZIP | Not run for the combined four-row ZIP | Independent supplier property or three-row PO results do not establish combined acceptance |
| Request-derived configuration composition | Yes | Graph | Not established | Not established | No accepted release established for a tested row vector |
| Read-only supplier-property qualification | Yes | Graph | N/A | Not established for the complete scoped comparison | Separate read-only profile |
| Existing task-data migration | Yes | Graph | Not established | Not established | No accepted release established |

Only authored contracts and offline checks are established by the linked sources
for these configuration profiles. Earlier historical acceptance descriptions,
UI demonstrations, existing setup observations and results from a deleted
project do not supply a retained native import and saved-state evidence bundle.
They are not converted into live passes here. The native model named for the
combined account relationship is an applicability constraint, not an observed
accepted release for a test in this inventory.

To record new acceptance, reference the approved intent and immutable ZIP hash,
target and observed release/model/schema, terminal native status and available
per-object logs, and complete same-target before/after comparisons for all eight
objects, including intended links and coupled effects. Keep missing, partial,
failed and not-run stages explicit. Record each standalone, composition and
read-only scope separately; a two-row relationship result does not establish
arbitrary composition or changed-value settings coverage.

## Implementer Messages

Apply **Business Name Presentation** in
[task outcomes](ora-resource/ora_error_handling.md) at every terminal and
permitted handoff. Use business task names in routine explanations and retain
exact technical task identity in the operational record. Preserve every
response field required by the unchanged shared execution guide, including
task code, rule identity and resume context. Present required technical fields
separately when the owning response contract permits; never suppress a
required field or alter a mandatory executor report.

## Setup Task Skill Contract

- task_code: `ORA_CMK_MNGE_SIMPLIFIED_COLLAB_MSG_CONFIG`
- task_name: `Manage Simplified Collaboration Messaging Configuration`
- parent_skill_id: `scm.procurement.suppliers`
- pillar: `SCM`
- offering: `Procurement`
- functional_area: `Suppliers`
- functional_area_code: `ORA_EGP_SUPPLIERS`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Supplied Task Inputs

Reuse clearly mapped requirements and answers from supplied spreadsheets,
CSVs, images, tables, and text, retaining source references without requiring
repetition or reformatting. Distinguish requested changes from current-state
examples; group only missing, unreadable, conflicting, ambiguous, or unsupported
in-scope values into one prompt. Preserve unrequested settings and explicit
Preserve choices; blanks do not mean Clear or false. Supplied snapshots do not
replace fresh lookups. Keep the task's validation, prerequisite checks, execution
route, and approval gates; do not ask twice for the same operation's approval.

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Simplified Collaboration Messaging Configuration` under `Suppliers`.

## Shared Workflow Contracts

Load the owning contract at the handoff below instead of maintaining a CMK
copy of its technical lifecycle. These links select no new operation or route;
complete the CMK feature, field, reference, design and package gates first.

| Responsibility | Owning contract |
|---|---|
| Active Run Book binding and operation preflight | [Core Run Book](../../../../../core/runbook/SKILL.md#preflight); the selected Run Book processing step still owns CMK CSV/ZIP preparation. |
| Task discovery, template/data export, download and export destinations | [Shared task export](../../../../../shared/setup-export/task-level-export/SKILL.md); apply this task's feature gate before the exporter. |
| Immutable validation, Task Hook, import approval, upload and submission | [Core Data Loader execution](../../../../../core/data-loader/SKILL.md#execute-a-data-loading-request) and [Task Hook preview lifecycle](../../../../../core/data-loader/task-hook/SKILL.md#data-loader-preview-lifecycle). |
| Initiation and other Loader reports | [Authoritative CLI output](../../../../../core/data-loader/SKILL.md#authoritative-cli-output). |
| Explicitly requested load status, errors and ProcessLogs | [Core load-status contract](../../../../../core/data-loader/SKILL.md#inspect-data-load-status-or-information); saved-state verification remains the selected CMK verifier. |
| Project state, skill-run and token records | [Project State Manager](../../../../../core/project-mgmt/project-state-manager/SKILL.md#implementation-notes), using this manifest's persistence declarations. |
| Artifact registration and safe project artifact paths | [Artifact Registry Manager](../../../../../core/project-mgmt/artifact-registry-manager/SKILL.md); export destinations remain owned by shared task export. |

## Standard FSM Package Workflow

1. Reuse supplied business requirements and current project evidence. Resolve
   exact references through the selected task's declared lookups and ask one
   consolidated question for remaining material business choices.
2. Retain every requirement in the composition input and classify its intended
   rows under [Configuration Task Composition](ora-resource/ora_input_validation.md#configuration-task-composition).
3. Qualify every component and dependency, then prepare one exact-task package
   through the active Run Book. Validate metadata, row/cell coverage and
   reproducibility before the immutable Core Data Loader handoff.
4. Hand off under [Shared Workflow Contracts](#shared-workflow-contracts).
5. Return [Configuration Composition Results and Recovery](ora-resource/ora_error_handling.md#configuration-composition-results-and-recovery)
   for every requirement. Reconcile saved state before any recovery import.

## CMK Resource Workflow

For a broad messaging goal without selected partner properties, use the
[Suppliers functional-area guidance](../SKILL.md)
with the router-resolved Procurement/Suppliers context. Explain supplier/site
and customer/account messaging properties in business terms and establish
scope without requiring the user to know the BO inventory. Provider,
delivery-method, message-definition and connection requests belong to
[Manage Collaboration Messaging Service Providers](../manage-collaboration-messaging-service-providers/SKILL.md).
Preserve explicit partner-property requests and proceed with Partner Properties
Intake without adding provider or connection creation. The shared roadmap owns
cross-task planning and summaries; this task retains its source, lookup,
mapping and import gates below.

Read the task's ora-resource rules through the compiled registry and the
FusionApps task-node execution guide before evaluation. Task identity and FSM
import mode are generated by pillar-skill-gen; all task-specific input, lookup,
dependency, design and error rules belong to the standard ora-resource files.
Do not create a second contract/configuration file or task-local processor.
Use [Shared Workflow Contracts](#shared-workflow-contracts) for preparation,
export, import and project-record ownership.

For create requests, use a completed exact-task header-only template and add
only the requested new records. Preserve all template members, CSV headers and
metadata; leave unrelated CSVs headers only. Existing setup rows are not part
of a create import. Initial-settings and request-derived composition profiles retain
only their explicitly selected complete existing settings rows under their own
contracts; they never reimport the populated baseline. Separate populated exports may qualify an unresolved
mapping, reference or duplicate check, but are not the import seed. A template
never proves target uniqueness or supplies missing relationship mappings.
Keep the existing validation and immutable Data Loader approval gates. This
is FSCR preparation policy; every selected component still requires its
own native import qualification and saved-state verification.

1. Resolve the project, exact task, operation and requested scope. Use the
   standard composition workflow for multi-record business requests. Explicit
   standalone account or ship-to operations use the dedicated Native FSM
   Account and Ship-To workflow below. For customer or
   supplier messaging properties, use the Partner Properties Intake below.
   Collect only missing business inputs according to ora_input_validation.md.
2. Execute applicable reference_lookup nodes using the declared Core client.
   Offer readable labels from the fresh REST response, validate supplied values
   and preserve exact returned codes. Do not report input completion before
   applicable resolver checks pass or treat values from another field as valid.
3. Check the selected Run Book processing step and source-guided CSV rules.
   Preserve the source export and bind prepared-data review to the final bytes.
   If field representation, keys, relationships or a supported preparation step
   are missing, report the exact gap; do not invent data or an execution route.
4. Apply the existing same-host feature, catalog, privilege and environment
   gates. For create, use the completed header-only task template and add only
   the intended new rows allowed by the selected qualified profile. Export a missing template through the shared route
   with its required approval. If a specific evidence gap needs populated task
   data, use the shared route with --data and export approval; keep that evidence
   separate from the create ZIP. Templates are not populated baselines.
5. Hand the final immutable task ZIP to the owning import contract in
   [Shared Workflow Contracts](#shared-workflow-contracts). The resource graph's
   read-only success means ready for the next declared gate, not import success.
   Never replay an uncertain write or modify approved bytes.

Use the linked project services for permitted sanitized runtime records.
Never copy customer packages, protected row values or credentials into tracked
repository files or project artifacts.

### Business Object Ownership

Provider, delivery-method, collaboration/external message-definition and
inbound/outbound connection requests evidenced by the supplied Service Providers
template belong to ORA_CMK_COLLAB_MESG_SERVICE_PROVIDER. Route them to that task's
resource workflow. This task's completed populated export establishes eight
CSV BOs: ORA_CMK_PARTNER_PROP, ORA_CMK_DECISION_DETAIL, ORA_CMK_SHIP_TO_ASSIGN,
ORA_CMK_ACCOUNT_NUMBER, ORA_CMK_LOC_CODE, ORA_CMK_COLLAB_MSG_PARAM,
ORA_CMK_DELIVERY_METHOD_TYPE and ORA_CMK_COLLAB_MSG_PARAM_DATA. Partner-property
creation belongs to ORA_CMK_PARTNER_PROP; its schema and preparation evidence
requirements are in ora_input_validation.md. Inventory is not evidence that
every BO has a business-input creation contract.
A bare create CMK request requires exact object/task scope. Do not copy another
task's CSV members or metadata under this task code. Apply all-object package
validation to the genuine task template.
configuration-package migration on its separate declared project/package route.

### Partner Properties Intake

Recognize add/create customer or supplier B2B properties, messaging properties,
partner properties, or add a provider to a partner as ORA_CMK_PARTNER_PROP work.
The invoking Run Book may supply a provider already selected for a connection;
retain it for same-target revalidation. This task does not create a connection
or schedule another task. A completed connection alone does not authorize
creating properties for an unspecified partner.

Ask "Who do you want to configure messaging for: a supplier or a customer?"
only when the request does not identify that choice. Use business names and
dependent lookup choices, not internal key questions. For a supplier, select
supplier then site and derive Procurement Business Unit. For a customer, select
customer then customer-wide or specific-account scope; resolve the account
only within that customer. Reuse the provider choice when supplied, otherwise
ask for an existing provider. Offer optional settings together and retain
explicit omissions. Provider Type is derived display context, never a
provider-creation question. A Direct-provider example does not establish automatic Partner ID/ID Type
derivation for every service provider.

Follow the six partner lookup nodes and their selection terminals before
package preparation. A missing final ZIP must not be treated as a missing
partner selection. The full task plan remains required before source export or
preparation.
Run Books own the assisted Prepare Partner Properties CSV ZIP step: export the
exact task, prepare the requested new row after mapping checks, validate the
derived ZIP, then hand it to core.data-loader in FSM mode. Shared export and
Data Loader keep their existing approval lifecycles. Lookup captures authorize
no direct partner-properties POST. Structural readiness does not establish
verified CSV mapping or a successful live import; report each stage separately.
For create, do not add a separate readiness blocker for undocumented internal
FSM importer match keys or insert/update behavior. Validate the requested
business scope and one-row package, then let the supported FSM import job
perform record matching and report its terminal result.

## Setup Task Metadata

- Task name: `Manage Simplified Collaboration Messaging Configuration`
- Task code: `ORA_CMK_MNGE_SIMPLIFIED_COLLAB_MSG_CONFIG`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

Before exporting or importing this task's setup data, verify that
**Simplified B2B Messaging (Gen2)** (technical feature code
`ORA_CMK_B2B_DOCUMENT_SETUP`) is enabled on the exact source or destination
Fusion host selected for the operation. Use the shared Core REST client for
this read-only preflight before an export process is created or an import
approval is presented:

```text
python3 core/fusion-api/rest-api-client/scripts/fusion_rest_client.py \
  --properties <selected-fusionEnv.properties> \
  --method GET \
  --query "q=FeatureCode='ORA_CMK_B2B_DOCUMENT_SETUP'" \
  --query "fields=FeatureCode,FeatureType,EnabledFlag" \
  --query "onlyData=true" \
  /fscmRestApi/resources/11.13.18.05/features
```

Confirm that `restBaseUrl` resolves to the selected host and proceed only when
the response contains exactly one item with `FeatureCode:
ORA_CMK_B2B_DOCUMENT_SETUP`, `FeatureType: FEATURE`, and `EnabledFlag: Y`.
Recheck for each operation and target. Present feature status and blockers
using **Feature State Presentation** in `ora-resource/ora_error_handling.md`.
Use the business feature name in customer messages and retain the technical
code and flags in sanitized diagnostics. Distinguish an unverified feature
from a confirmed disabled feature; apply the blocker only to the selected
operation governed by this gate.
The shared export and import CLIs do not invoke this preflight automatically;
route work through this skill.

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

For a standalone task-CSV import, use a completed exported FSM ZIP for this exact
task, or a prepared ZIP satisfying the task's standard resource rules and declared Run Book processing route.
An implementation-project configuration package and prior package upload apply
only to the separate all-object configuration-package migration. Do not impose
those package steps on the standalone Data Loader route. This task skill does
not execute the separate configuration-package migration; that operation must
be routed and approved through its own project/package workflow.
Use [Shared Workflow Contracts](#shared-workflow-contracts) for the immutable
Data Loader/Task Hook handoff, reports and requested status. Retain this task's
polling bound: ten minutes at intervals of at least thirty seconds. Confirm
the task result and target setup before reporting a completed import; an
accepted upload or ESS success alone is not verification. See
`ora-resource/ora_input_validation.md` and `ora-resource/ora_error_handling.md`
for the route-specific gates.

Use this task metadata when invoking those skills:

- Offering: `Procurement`
- Functional area / Setup Object: `Suppliers`
- Setup task name: `Manage Simplified Collaboration Messaging Configuration`
- Setup task code: `ORA_CMK_MNGE_SIMPLIFIED_COLLAB_MSG_CONFIG`




## Inputs

- implementation_objective
- project_context
- setup_task_scope
- setup_data_artifacts

## Outputs

- setup_task_plan
- setup_data_routing
- validation_checkpoints
- skill_run_record
- token_usage_record

## Implementation Notes

Use the parent functional-area skill `scm.procurement.suppliers` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.


## Fresh Environment Capability Selection

At intake use the task-owned [metadata qualification](ora-resource/ora_reference_lookups.md#current-public-setup-capability-assessment) through the existing Core REST client
for the configured active project and only the current operation's resources:
b2bProviders and suppliersLOV for supplier scope, or b2bCustomersLOV,
b2bCustomerAccountsLOV, finBusinessUnitsLOV and b2bCustomerPartnerProperties
for the applicable customer scope. Returned links must pass the existing
finder/projection and parent-identity checks. No customer supplies runtime URLs.
Select an already qualified public/native FSM reference profile at intake
when its prerequisites match the requested scope. If its required resources
are not published, return the exact reference or capability gap before
preparation. Metadata, authorization and schema failures retain their actual
failure class; they do not select an assisted screen route or guessed endpoint.

## Customer Business-Document Acceptance

An existing supplier/site is an input to messaging configuration, not a CMK
create-supplier requirement. Accept the business objective and resolve current
identities through the selected configuration route. Never require a fresh PO
or Supplier Import package merely to validate messaging setup.

For a customer business document requesting greenfield setup, validate the
required new configuration through native FSM imports and fresh exact-task
exports. Reuse and preservation alone do not prove creation. For separately
requested positive/negative message-processing tests, select the declared
Customer Acceptance workflow in the canonical Service Providers skill at intake,
retaining this task's partner/document configuration scope and current model.
The roadmap owns this cross-task handoff. Its generated sample is a messaging
test, not a newly created transactional PO. Record every synthetic customer
prompt/document and actual result, including passed and blocked cases. Customer
acceptance must not report unavailable privileges or an unexecuted Process
operation as a pass.

## Complete Object Coverage and Customer Readiness

Use All Object Package Validation in ora_input_validation.md for every CSV
member, including objects without a dedicated business-intake profile. Apply
its schema checks at the existing input node before any import approval.
Do not treat a task's catalog flags, empty template or compiled graph as proof
of successful object creation. All-object migration and one-object business
creation have different evidence requirements.

[Oracle's CMK migration guidance](https://docs.oracle.com/en/cloud/saas/readiness/scm/26c/sccv26c/26C-sccv-wn-f46531.htm)
requires both tasks for complete configuration migration. Preserve the complete
supported package and relationships. For a task CSV request, keep the declared
Core Data Loader route and task-specific checks. A configuration-package request
uses only its declared project/package workflow; this skill does not invent a
package adapter or switch routes after failure.

Customer responsibilities are business choices, approved test destinations,
access, and current existing supplier/site or customer/account setup. Resolve
technical keys from supported current evidence. A missing CSV mapping, parser
contract, executor or verification rule is a skill limitation to research and
repair, never a request for the customer to edit resource files, invent IDs or
supply an internal design document. Name and record the precise limitation.

For acceptance, start with the customer's document and record task selection,
input validation, dependencies, prepared artifact and actual execution result.
An optional manual Oracle action is recorded as a customer handoff. Oracle UI
field validation is supporting evidence, not an FSCR end-to-end passing result.

## Routing Connection Reference Preflight

Before asking for operator context for configure_document_messaging, validate an
explicitly named connection against current supported setup evidence. The
invoking Run Book selects the existing shared provider-task populated export
step when this reference is needed. Supply its completed same-target full-scope
private result to the routing-reference node; the node does not orchestrate or
submit another task. A missing connection returns the precise prerequisite
before any routing preview or Save. Existing matches continue to the unchanged
operator-context, design, approval and verification workflow; an existence
check is not routing execution or permission to edit serialized decision rows.

## Staged Supplier PO Configuration

For an explicitly accepted complete plan requiring an account to be saved and
verified before its physical mapping, select qualify_configuration_staged_fsm
with native_supplier_po_enabled_staged_fsm. The task-local sequence is account,
verified saved account, physical_mapping, verified saved mapping, then
Enabled supplier-site outbound PO routing. A separate association stage is
included only when partner-property creation is explicitly requested and its
existing create contract qualifies. Linkage through the provider-owned PO
connection is recorded as routing acceptance; existing partner properties
remain unchanged and are not claimed as relinked.

Read Staged Supplier PO Inputs, References, Design and Outcomes through the
compiled graph. Each stage keeps the full requirement/field-state plan,
predecessor verification, target and Run Book binding. Existing Run Book
preparation and Core Data Loader/Task Hook handle each immutable stage ZIP;
no new executor or direct REST/UI write is introduced. A failed prerequisite
stops every dependent stage. The final routing preview requires a fresh exact
supplier-site read proving both payment flags false and both invoice-summary
fields blank, plus a current Active connection and qualified provider-owned
primary method. Staged requests explicitly choosing Email require the verified
Active Email provider profile, current saved Email method and exact recipient.
The native callback must be verified as CMK-enabled after import.
If the requirements explicitly preserve the site's default ship-to, capture
the exact supplier-site assignment defaults before the first staged import
and verify them after the final routing import. The approval-bound initial
snapshot remains the comparison point across resumes. The site's purchasing
defaults are separate from its B2B account location mapping.

This profile is authored, conditionally qualified construction support for the
current native model; it does not claim native acceptance of Enabled creation
or repeated task imports. Intermediate success is stage_verified; only
verify_configuration_stage_fsm after the final stage can establish complete
requirement coverage, saved-state results and preservation. Existing ordinary
composition and customer/default routing scopes retain their previous gates.

## Native FSM Account and Ship-To Workflow

For greenfield supplier-site B2B account setup, select
`create_account_number_fsm`. The resource graph validates the current request,
resolves the existing supplier/site and Procurement BU, and checks the requested
account number against a complete current task export. Its native profile maps
the four exported business fields; it never asks the customer for generated
account IDs. A duplicate or conflicting parent stops preparation.

For a business request containing a new account and its physical ship-to
assignment, use the standard composition workflow and qualify the account
relationship under its existing component contract. The explicitly selected
create_account_ship_to_combined_fsm operation retains the bounded
[Combined Account and Physical Ship-To](ora-resource/ora_input_validation.md#combined-account-and-physical-ship-to)
contract and its existing Run Book preparation step. Its verification operation
is verify_account_ship_to_combined_fsm. Neither operation qualifies additional
relationships or proves transaction delivery.

For a physical ship-to assignment to an already saved account, select
`create_ship_to_assignment_fsm`. Resolve the existing physical location through
the declared read-only lookup and bind its current identity and code to the
exact supplier/site/BU/account. An existing location assignment at that site
blocks strict creation, including assignment to a different account. Retain a
missing account as a prerequisite and resume after its saved-state verification.

Read Native FSM Account Number Creation and Native FSM Physical Ship-To
Assignment Creation in `ora-resource/ora_input_validation.md` and their owned
reference contracts through the current compiled graph. The preparation
terminals return work to the active Run Book's standard CSV/ZIP processing
steps. They do not approve or submit a load. Pass the immutable prepared ZIP
through Core Data Loader and Task Hook using the selected native operation.

After a requested import result completes successfully, select
`verify_account_number_fsm` or `verify_ship_to_assignment_fsm` with the approved
intent/hash, actual result and fresh full before/after task exports. The
dedicated verifier checks every intended cell, exactly one addition and
preservation of existing rows and other objects. Report the actual FSM outcome
separately from this comparison. Saved setup does not prove document delivery.

## Native FSM Initial Settings

For initial processing settings, delivery-type limits or document properties,
select `configure_initial_settings_fsm`. Read Native FSM Initial Settings
Inputs, its reference resolver and Native Initial Settings Design through the
current graph. Resolve the existing target configuration identities and the
requested business field meanings, units, encodings and constraints. Document
properties are selected under their exact current document by name or meaning;
the four-column export does not itself identify those properties by business
label. Never ask the customer for parameter IDs or select a row by position.

Greenfield initial settings can update existing global rows. Preserve their
IDs and every unspecified field; do not create duplicate parameter or delivery
type records. Evaluate effective dependencies using requested values and
retained current values together. Already matching settings return a separate
verified no-change result. Changed settings return to the Run Book's Prepare
Initial Settings CSV ZIP step, which copies only selected complete rows into
the genuine header-only template and changes only qualified requested cells.
Core Data Loader and Task Hook retain their immutable validation and approval.

For a requested successful completed import result, select
`verify_initial_settings_fsm`. Compare approved changed cells, all preserved
cells and identities, complete row counts and unrelated objects against fresh
full before/after exports. Report same-value settings separately from actual
changes. Saved setup does not prove that a reprocessing schedule ran or that a
message was delivered.

## Existing CMK Customer Location References

For greenfield native CSV creation, select `create_location_code_fsm` and the
matching reference profile before reads. Use
`location_reference_profile native_customer_party` for a represented customer
ship-to site. For a physically bill-to-only site, select
`location_reference_profile native_customer_bill_to` with
`bill_to_reference_profile customer_account_finder`; apply Bill-To-Only Customer
Location Reference Profile and Customer Account Bill-To Reference Qualification
in ora_reference_lookups.md. Read Native FSM Customer Location Code Creation
and its selected reference branch through the current graph.
Resolve the existing customer/site, complete effective ship-to and
bill-to purposes, and any same-site account references before preparation.
Preserve every qualified purpose and all thirteen native fields. Missing or
conflicting purpose/account evidence blocks preparation; it is never resolved
by dropping a bill-to flag or inventing an ID. This standard profile covers
represented customer ship-to sites, including their bill-to purpose. The
bill-to-only profile requires effective BILL_TO and proven absence of SHIP_TO,
with unique same-site account references; it cannot mask a real ship-to
purpose on a dual-purpose site. Separate bill-only and ship-only codes on the
same dual-purpose site, multiple codes for one site and other domains remain
outside these qualified profiles. Do not drop a purpose or relax a collision
rule to satisfy such a request. Declaring either profile does not establish a
successful live import.

After a requested successful completed import result, use
`verify_location_code_fsm` with the current request, immutable approved intent
and full before/after task exports. Verify every cell, exactly one added
location mapping and preservation of previous rows and other objects. The
current template omits the generated location-value key; do not add an older
identity column or claim its unexported numeric value.

The retained `create_location_code` reference description also uses
`native_customer_party` for read qualification. Under this task's FSM-only
setup boundary, select `create_location_code_fsm` for creation. The invoking
Run Book supplies the fresh completed full task export through the shared
export step; the native reference node applies the exact public party/site
joins in `ora_reference_lookups.md`. The customer chooses a business site or
delegates the non-production fixture choice. A missing current join blocks
preparation. This profile does not resolve an unrepresented customer, create
customer/site/address masters or bypass location-code collisions.
