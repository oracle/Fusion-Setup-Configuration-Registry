---
task_code: "ORA_SVC_MANAGE_SERVICE_REQUEST_DYNAMIC_LINKS"
task_name: "Manage Service Request Dynamic Links"
parent_skill_id: "cx.help-desk.productivity-tools"
pillar: "CX"
offering: "Help Desk"
functional_area: "Productivity Tools"
functional_area_code: "ORA_SVC_PRODUCTIVITY"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
depends_on:
  - cx.service.productivity-tools

---

# Manage Service Request Dynamic Links

## Setup Task Metadata

- Task name: `Manage Service Request Dynamic Links`
- Task code: `ORA_SVC_MANAGE_SERVICE_REQUEST_DYNAMIC_LINKS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``








## FSM Data Loader Package Requirements

1. Read the task's fsm_contract first when it is present. Treat its objects and field guidance as the task-specific starting point for classifying each requested change as an existing-root update, new root, existing-child update, new child of an existing parent, new relationship, or mixed package change.
2. Read `ASM_SETUP_CSV_METADATA.xml` in the task export package for business objects, XML paths, node sequence, attributes, scope, and relationships; reconcile it with the task's fsm_contract when one is present.
3. Use the fsm_contract object and field guidance together with metadata-defined node sequence and relationships to determine package order and required object coverage.
4. Verify the selected baseline or template package includes the members, file names, structure, headers, encoding, scope, relationship rows, and fsm_contract objects and fields required for the requested change.
5. Treat a completed export of this same setup task as authoritative evidence for package structure, headers, node order, key and linkage shape, and generated-identity handling. Use it to corroborate the fsm_contract and record provenance for copied template values.
6. For existing-row updates, retain exported identities and all unchanged values, parent rows, child rows, and relationships required by the fsm_contract and package evidence; do not carry unrelated baseline rows into the change package unless they are required for import integrity. Change only approved fields.
7. For a new child or relationship, retain the existing parent identity and use only linkage, keys, and required values specified by the fsm_contract or confirmed by same-task package evidence.
8. For greenfield rows, construct the create contract from the fsm_contract, task-specific documented requirements, `ASM_SETUP_CSV_METADATA.xml`, a completed export of this same task, and supported preview or dry-run results where available.
9. An export whose data CSV members contain only headers is valid structural evidence for a greenfield contract, not an automatic blocker. Use the fsm_contract, exported package structure, and explicit supported inputs to construct the rows; stop only when required fields, keys, relationships, or values remain unresolved or validation rejects the package.
10. Populate every root, child, scoped, localized, and relationship object required by the fsm_contract or confirmed package contract. Populate approved business keys, required values, and reference values; omit generated identities unless explicitly required.
11. Classify every populated fsm_contract field as request-provided, documented requirement, export-derived structural value, export-derived template value, generated or omittable, or unresolved.
12. A fsm_contract field may be omitted only when it is documented as generated or optional, is absent or consistently blank in semantically comparable exports of this same task, or is accepted as omitted by supported preview or dry-run validation. Do not infer a value solely from a field name or description.
13. Do not copy identities, reference keys, parent keys, scope values, localized values, lookup codes, or behavior-changing settings unless the fsm_contract, request, documented guidance, or approved compatible template default explicitly supports the value.
14. Verify every non-generated parent, lookup, code, scope, locale, and related-object reference required by the fsm_contract against approved same-task package evidence or the workflow's documented resolver; include required parents or relationship rows only when the package contract requires them.
15. Build the complete package required by the fsm_contract and package evidence; never use a child-only package or infer fields, defaults, identities, or relationships from another task or object type.
16. Validate package members, fsm_contract objects and fields, metadata, keys, scopes, references, relationships, node order, field-value provenance, and approved changes before import; confirm that no baseline identity, template-only setting, or unrelated row is introduced or modified unintentionally. Use preview or dry-run validation when available.
17. Stop when a required fsm_contract field or object, identity rule, parent-child linkage, scope, dependency, or behavior-changing setting remains unresolved and lacks an explicit approved value or sufficient same-task evidence. Do not block for fields evidenced as generated or validated-omittable.
## Route To

Route to cx.service.productivity-tools.
## Use Cases

### View Help Desk Dynamic Links

Fetch Help Desk Dynamic Links by reusing the explicit Service-owned Help Desk branch.

1. Validate the original Help Desk offering, functional area and exact task using the effective catalog. Retain the selected environment, task sequence, optional Help Desk project and Run Book binding; do not create or substitute a Service context.
2. Delegate to cx.service.productivity-tools, exact manage-service-request-dynamic-links.md use case view_help_desk_dynamic_links. Load its Service-owned rule sources and select only the explicit Help Desk read branch; a missing/mismatched contract blocks rather than invoking REST directly.
3. Let the Service workflow own discovery, scope checks, complete pagination, core REST invocation and classified errors. Return its exact Help Desk-scoped results and limitations. Do not select the native CRM read or any mutation branch.
4. Keep standalone results transient. If persistence is requested, pass the existing selected Help Desk workspace unchanged for its artifact registry, state and token log; never use Service project paths.

### Review Help Desk Task Through Assisted Guidance

Review inherited guidance while preserving Help Desk applicability; no mutation claim.

1. Load the exact Service task and same-task rule sources for assisted review only; the named read delegates separately to its explicit Help Desk branch.
2. Disclose skipped local canonical validation; it does not establish load readiness.

### Create Update Delete Or Import Help Desk Configuration

Keep unsupported mutations blocked.

Not supported. No independent Help Desk mutation/task-validation contract is selected. Stop before source preparation, preview or external write; a delegated read enables no POST/PATCH/DELETE, import, export or profile-option change.
## Purpose

Delegate Help Desk Dynamic Links reads to the reusable Service-owned branch; retain assisted-only mutation boundaries.
## Guard Rails

1. These task-specific delegation rules take precedence over generic Route To and FSM sections. Only view_help_desk_dynamic_links selects the Service-owned read branch. All Help Desk mutations, source preparation, export and import remain blocked.
2. Route to cx.service.productivity-tools and load its exact manage-service-request-dynamic-links.md view_help_desk_dynamic_links use case and DYNLINK.HD_DISCOVER, HD_VALUES and HD_DONE rule sources. Missing or incompatible delegated contracts block; never fall back to an independent core REST or browser route.
3. Pass original Help Desk ORA_SVC_HELP_DESK, ORA_SVC_PRODUCTIVITY, task code, task sequence, environment, project selection, provenance and Run Book binding unchanged. Require originating catalog membership and read access; never select the native Service CRM branch for Help Desk.
4. The Service-owned branch discovers documented HCM/HRHD families, preserves exact server-returned codes, excludes CRM and owns all page/scope/error checks. This overlay does not duplicate endpoints, field selection or pagination mechanics.
5. No Help Desk project means transient results; delegation creates no project or Run Book and uses no Service output paths. Requested persistence requires an existing selected Help Desk workspace and its registry/state/token logging.
6. The missing local ora-resource directory still means automatic local canonical validation is skipped. Explicit Service skill delegation is a named read workflow, not automatic core resolver inheritance or permission to continue a load.
7. Successful reads enable no Help Desk mutation. Other operations retain assisted applicability review only; preserve Tags boundaries and require a separately supported Help Desk mutation contract and owning workflow before source preparation or writes.
## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export task setup data with `shared.setup-export.task-level-export`.
2. Validate exported or prepared task setup data with `shared.validation.setup-data-validator`.
3. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Help Desk`
- Functional area / Setup Object: `Productivity Tools`
- Setup task name: `Manage Service Request Dynamic Links`
- Setup task code: `ORA_SVC_MANAGE_SERVICE_REQUEST_DYNAMIC_LINKS`




## Usage

Use this metadata file when planning, sequencing, exporting, importing, or validating setup data for `Manage Service Request Dynamic Links` under `Productivity Tools`.
