# Payables Document Sequence Dependency Readiness

Lookup mechanics belong to ora_reference_lookups.md. Evaluate dependencies only
when required by the selected operation. These rules do not execute other tasks
or create prerequisite setup. Missing defaults do not add dependencies.

## FSM Task-Code Boundary

This Payables skill owns the explicit guidance for the selected document-sequence
operation across generic, Ledger, Legal and BU scopes. Its reference resource
contains the exact FSM codes, services, native package schemas, matching behavior
and lookup contracts. The three source pillar skills are not runtime dependencies.
Do not load their manifests/resources or require their installation/readiness.

Each selected scope is a distinct FSM task/package, not a different backend mode
invented on AP_MANAGE_PAYABLES_DOCUMENT_SEQUENCES. Use shared.setup-export.task-level-export
for exports and core.data-loader for approved native FSM imports. The actual
project/Run Book task binding and selected archive task/service must both be
validated; never fabricate metadata or suppress Core validation. The resources
specify applicability and checks, while the host/shared/Core workflow owns
processing, approval and execution order. Category setup remains reference data,
not a fourth determinant scope.

For an export-with-dependencies request preserve the established inclusion of
ledger, legal and BU scopes plus category reference unless the user narrows it.
For migration, collect explicit selected records/scopes rather than assuming
that an export-with-dependencies request also approves every imported row.
Payables application filtering and consumer eligibility remain explicit.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Supported operation and export coverage | Establish the current route, required determinant objects and authorized application scope before evaluating setup. |
| 2 | Determinant and policy | Resolve supplied identities and determinants needed by requested assignments; read policy only when required by the selected consumer/operation. Definition-only creation does not itself require a specific determinant identity or policy export. |
| 3 | Category | For requested assignments, verify the category in the same application and enterprise. Without assignments or an explicit category request, category resolution/export is not applicable. |
| 4 | Existing configuration | Obtain qualified current definitions across the required supported collision-search scope; obtain assignments when overlap, assignment or preservation checks require them. Disclose unrestricted enterprise/seed-set assurance separately. |

Identity lookups apply only to references supplied or required for the selected
request. A generic-task-only export does not require a ledger, legal entity or
BU to be invented or selected. Identity resolution does not qualify an export
filter, assignment determinant, enterprise association or setup write.

Application-level, Business Unit, Ledger and Legal Entity assignment creation supports Manual M
and Automatic A methods under the
[native assignment contract](ora_reference_lookups.md#supported-assignment-scopes-and-methods).
For setup-only requests, assess policy dependencies only when an applicable
rule requires them. Missing runtime voucher-number evidence or older guidance
that lists only Ledger/Legal Entity is not a reason to mark BU assignment
creation unsupported. Retain concrete reference, association, conflict and
authorization checks, and report runtime-consumption verification separately.

Application-level assignment creation requires a verified blank-scope parent,
category, enabled method and current assignments. It needs no ledger, legal
entity or BU identity solely to represent its empty determinant. Reuse the
generic Payables package and retain all applicable access and conflict checks.

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| APDS_ROUTE | Selected operation, schema and access | Yes | Every request | Verify | Exact task schema, source-backed transport, target identity and Core executor access | resolve_payables_sequence_contract | Export support is not proof of every write operation | Require exact scope contract and independent target verification; retain unresolved generic write fields | Qualified schema and operation or concrete contract/access blocker |
| APDS_EXPORT_OBJECTS | Determinant-specific export objects | Conditional | Export selection or inventory completeness evaluation | Verify | Current Fusion task-to-business-object metadata | resolve_payables_sequence_export_objects | The generic Payables object does not cover ledger, legal-entity or business-unit sequences | Resolve every determinant scope required by the request and report uncovered scopes before claiming completeness | selected_task_code, expected_business_object_code, relationship coverage and source time |
| APDS_COMMON_TASK | Common application-level FSM task contract | Conditional | All-determinant inventory, collision, migration or readback coverage is requested | Verify | Exact live task/object relationship and the common-task export contract in this skill | resolve_payables_sequence_export_objects | Manage Document Sequences adds common application-level coverage that the Payables task alone does not establish | Use FND_MANAGE_DOCUMENT_SEQUENCES with the shared exporter, qualify Payables rows independently, and retain it as export-only evidence; do not use it as a Payables write package | FND_MANAGE_DOCUMENT_SEQUENCES mapped to FND_APP_DOCSEQ; qualified Payables coverage and target binding evidence |
| APDS_LEDGER_TASK | Ledger FSM task contract | Conditional | Ledger scope is selected for creation, assignment, export, inventory or migration | Verify | Exact live task/object relationship and the explicit native package contract in this skill | resolve_payables_sequence_export_objects | The selected native FSM task/service establishes LEDGER independently of assignment presence | Use the native Ledger A/G/M create contract with zero or explicitly requested children; no specific ledger or category is required solely for the definition. Resolve supplied identities. Use the shared exporter and Core Data Loader; no separate pillar skill dependency | ORA_FND_MANAGE_DOCUMENT_SEQUENCES_LEDGER mapped to FND_APP_DOCSEQ_LEDGER; exact DocSeqLedgerWS service, native members and target binding evidence |
| APDS_LEGAL_TASK | Legal entity FSM task contract | Conditional | Legal Entity scope is selected for creation, assignment, export, inventory or migration | Verify | Exact live task/object relationship and the explicit native package contract in this skill | resolve_payables_sequence_export_objects | The selected native FSM task/service establishes LE independently of assignment presence | Use the native Legal Entity A/G/M create contract with zero or explicitly requested children; no specific legal entity or category is required solely for the definition. Resolve supplied identities. Use the shared exporter and Core Data Loader; no separate pillar skill dependency | ORA_FND_MANAGE_DOCUMENT_SEQUENCES_LEGAL mapped to ORA_FND_APP_DOCSEQ_LEGAL; exact DocSeqLegalWS service, native members and target binding evidence |
| APDS_BU_TASK | Business unit FSM task contract | Conditional | BU scope is selected for definition creation, export, inventory or migration | Verify | Exact live task/object relationship and the explicit native package contract in this skill | resolve_payables_sequence_export_objects | The native BU task/service establishes determinant scope independently of numbering Type and assignment presence | Use ORA_FND_MANAGE_DOCUMENT_SEQUENCES_BU with the Shared exporter and native BU package through Core Data Loader for Automatic A, Gapless G or Manual M definition-only creation. No separate pillar skill, specific BU or category is required solely for the definition | ORA_FND_MANAGE_DOCUMENT_SEQUENCES_BU mapped to ORA_FND_APP_DOCSEQ_BU; exact DocSeqBUWS service, native members and actual Core binding evidence |
| APDS_CATEGORY_TASK | Manage Document Sequence Categories (FND_MANAGE_DOCUMENT_SEQUENCE_CATEGORIES) | Conditional | Category reference export is requested explicitly or through export with dependencies, or category resolution/listing is required for the request | Verify | Current Fusion task-to-business-object metadata and task catalog; shared export contract available by FSM task code | resolve_payables_sequence_export_objects | Category names and codes require the category master rather than a determinant sequence package or existing assignments | Return the exact task selection to the project router for an authorized shared reference export; a task dependency does not authorize category creation or maintenance | selected_task_code = FND_MANAGE_DOCUMENT_SEQUENCE_CATEGORIES; expected_business_object_code = FND_APP_DOCSEQ_CATEGORY; catalog and relationship evidence |
| APDS_LEDGER_IDENTITY | Ledger identity | Conditional | A ledger reference is supplied or required, or a ledger list is explicitly requested | Verify | Current Fusion ledger identity through the documented Core read route | resolve_payables_ledger | The selected ledger must resolve uniquely before it is used as reference context | Correct or disambiguate the supplied reference; use the separate owning setup task if missing. Keep policy, enterprise and write qualification separate | Resolved ledger identity/context or explicitly requested visible-ledger list; lookup evidence |
| APDS_LEGAL_ENTITY_IDENTITY | Legal-entity identity | Conditional | A legal-entity reference is supplied or required, or a legal-entity list is explicitly requested | Verify | Current Fusion legal-entity identity through the documented Core read route | resolve_payables_legal_entity | A display name, legal-entity identifier and internal ID must not be confused | Correct or disambiguate the supplied reference. Ledger association, effective assignment eligibility and writable determinant mapping remain separate qualification requirements | Resolved legal-entity identity and returned effective dates, or explicitly requested visible-entity list; lookup evidence |
| APDS_BU_IDENTITY | Business-unit identity | Conditional | A BU reference is supplied for inspection or export context, or a BU list is explicitly requested | Verify | Current Fusion financial business-unit identity through the documented Core read route | resolve_payables_business_unit | A selected BU must be uniquely identified; its identity is not proof of supported Payables BU sequence configuration | Correct or disambiguate the reference. Do not infer a supported export criterion or create/maintain a BU sequence from this lookup | Resolved BU identity and returned ledger/LE context, or explicitly requested visible-BU list; lookup evidence |
| APDS_POLICY | Consumer sequencing policy | Conditional | The selected consumer and determinant require sequencing-policy evidence | Verify | Fresh target owning-task policy export and verified ledger association | read_payables_ledger_policy | Source policy and task availability do not prove target eligibility | Validate the required target policy or return its exact missing setting; do not change policy | Current policy and association evidence or explicit applicability/eligibility finding |
| APDS_CATEGORY | Payables document category | Conditional | A category name/code needs resolution, category listing is requested, or an assignment is created or maintained | Verify | Completed authorized populated export from Manage Document Sequence Categories in the selected environment; package qualification through the named resolver | resolve_payables_category | A wrong-application, payment-only or ambiguous category cannot be linked to an invoice safely; sequence assignments alone omit unassigned categories | Resolve the supplied category through the reference export, request correction or disambiguation as needed, and return unresolved enterprise/eligibility gaps; category maintenance belongs to its owning task | Resolved category name/code, application and table context with package provenance; explicit enterprise and eligibility limitations when the requested decision requires them |
| APDS_CURRENT | Source inventory and target current state | Conditional | Migration, scoped collision, update, overlap or saved-state decision | Verify | Qualified source inventory plus fresh target exact-task data exports across required supported applications/scopes | find_payables_sequence_state | Cross-application/determinant collision checks require complete relevant definition exports; missing enterprise/seed-set columns alone are not a dependency failure | Apply Scoped Uniqueness and Reporting; retain assignment/selector evidence when applicable and compare a fresh target export after import | Counts, applicable joins, field comparison, declared coverage, provenance and separate unrestricted-assurance limitation |
| APDS_APP_MODULE | Application and module references | Conditional | New definition or cross-environment identity mapping | Verify | Target application and taxonomy references | resolve_payables_application_module | Both IDs are required without defaults | Resolve supplied names/keys and corroborate target IDs; never copy a source ID blindly | Verified target ApplicationId and ModuleId |
| APDS_ENABLED_CODE | Numbering and optional method codes | Conditional | Definition Type or nonblank assignment method supplied | Verify | Target enabled/effective lookup | resolve_payables_enabled_code | Numbering and transaction-creation method are distinct | Require the exact field meaning and effective code | Verified code and meaning |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | An applicable dependency has unique, current evidence from its verified resolver | No create; reuse the verified result |
| Lookup | A documented reference can be resolved through the selected Core read route | Read only after the resolver contract is complete |
| Blocked | Missing capability, access, ambiguous identity or unresolved contract | No create; return the exact dependency gap |
| Not Applicable | The operation has no assignment or optional feature requiring that dependency | No; record why the dependency does not apply |

## Route Qualification

Use the selected FSM code and native package through the shared exporter and
Core Data Loader. The generic package does not cover every determinant scope.
Complete current-state coverage, field qualification and saved-state verification
are independent requirements.

The [common sequence text loader](https://docs.oracle.com/en/cloud/saas/applications-common/26d/facia/file-format-for-importing-document-sequences.html)
is a separate format and is not a substitute FSM ZIP. Do not invent an endpoint,
registration, archive layout or privileged database workaround.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| APDS.CHECK_DEPENDENCIES | step | 30 | resolve_dependency | satisfied->APDS.APPLY_CREATE_DEFAULTS;blocked->APDS.DIAGNOSE | APDS.RESOLVE_REFERENCES | stop | Evaluate native Ledger/Legal Entity A/G/M creation dependencies for definitions with or without assignments. Require target schema, application/module, enabled Type and collision evidence; require category, determinant and assignment evidence only for requested children or explicit reference requests. Resolve supplied identities; retain applicable policy, access and Core binding checks and existing generic/BU operation dependencies |
