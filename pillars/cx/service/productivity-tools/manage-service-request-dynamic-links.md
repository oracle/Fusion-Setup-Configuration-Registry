---
task_code: "ORA_SVC_MANAGE_SERVICE_REQUEST_DYNAMIC_LINKS"
task_name: "Manage Service Request Dynamic Links"
parent_skill_id: "cx.service.productivity-tools"
pillar: "CX"
offering: "Service"
functional_area: "Productivity Tools"
functional_area_code: "ORA_SVC_PRODUCTIVITY"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
depends_on:
  - core.data-loader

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






## Use Cases

### View Service Request Crm Dynamic Links

Read Dynamic Link values for SERVICE_REQUEST_CRM within the selected Service environment.

1. Require the selected Service task/project, environment and read privileges, then use core.fusion-api.rest-api-client with the list_dynamic_link_values contract.
2. Query dynamicLinkValues with q=ObjectType='SERVICE_REQUEST_CRM'. Preserve that restriction when adding approved BU or other query filters; do not replace it with a caller-supplied ObjectType or return SERVICE_REQUEST_HCM rows.
3. Follow limit/offset pagination until hasMore is false, rejecting failed or non-advancing pages. Preserve LinkId, ObjectType, ObjectTypeId and BUOrgId for every returned row; multiple CRM business-unit rows are not interchangeable.
4. Resolve ObjectTypeId and BUOrgId only from verified returned rows or same-task export/XML mappings. Never copy a sample numeric ID or assume dynamicLinkPatterns.ObjectId maps to a load field without explicit metadata evidence.
5. Return the scoped read result only. An empty list is not proof that the object type is unsupported, and a read result authorizes no write.

### View Help Desk Dynamic Links

Reuse the Service-owned read implementation for delegated Help Desk HCM/HRHD Dynamic Links without changing caller identity.

1. Accept only an explicitly delegated view_help_desk_dynamic_links read with original offering Help Desk ORA_SVC_HELP_DESK, functional area ORA_SVC_PRODUCTIVITY and exact task ORA_SVC_MANAGE_SERVICE_REQUEST_DYNAMIC_LINKS. Preserve project selection, environment, task sequence and Run Book binding; never rewrite them to Service. Verify originating catalog membership and read privileges. This named read requires no new project, Run Book or setup-creation prevalidation.
2. Read dynamicLinkPatterns through the shared core client, requesting ObjectType, ObjectId and Label plus pagination. Complete every page, then recognize SERVICE_REQUEST_HCM and Service_Request_HRHD by case-insensitive symbolic-code comparison only; preserve exact returned codes and labels. These are distinct documented families, not aliases for SERVICE_REQUEST_CRM. Missing families are reported separately; no fuzzy label or prefix match is permitted.
3. For every discovered supported code, GET dynamicLinkValues using q=ObjectType equal to its exact server-returned value, encoded through --query. Request LinkId, ObjectType, ObjectTypeId, BUOrgId, BusinessUnitName, Pattern, PatternPrefix, PatternSuffix, InternalURL and CustomerPortalURL. Retain all matching BU rows and complete limit/offset pagination until hasMore is false.
4. Use limit 100 and advance offset by the returned page count with no more than 100 pages/300 seconds. A request failure, repeated page, unexpected scope or incomplete discovery is a blocked/partial result, never an empty-success claim. Treat 401/403 as access failures, not absent data.
5. Return the exact object type, LinkId, BU identity, pattern and configured URLs, keeping unset fields explicit. If all supported families are absent after complete discovery, report that absence without querying or returning CRM values. No URL is opened and no configuration is changed.
6. Keep results transient for a standalone fetch. Persist only when a Help Desk project is explicitly selected, using its exports/artifacts, registry/state and token log; never create a Service output path or modify Run Book binding.

### Create Service Request Crm Dynamic Link

Prepare a catalog-supported FSM create for SERVICE_REQUEST_CRM only.

1. Preserve SERVICE_REQUEST_CRM as the explicit approved business scope. Reject a supplied different ObjectType rather than silently changing it; require the same-task export/XML to support that exact scope and map its fields before constructing rows.
2. Use the exact task's immutable export and ASM_SETUP_CSV_METADATA.xml to resolve required identities, BU scope, relationships, generated fields and requested values. Do not construct CSV columns from REST fields or copy a numeric ObjectTypeId from an Oracle example.
3. Check duplicates using the full identity declared by the same-task package, including BU scope when applicable. Do not assume ObjectType alone is globally unique or treat a different BU row as the requested target.
4. Return validated create intent only through DYNLINK.CREATE_PREFLIGHT and CREATE_HANDOFF_GATE to the active Run Book/core.data-loader FSM workflow for its exact-artifact preview, approval, import and verification. No direct REST mutation is enabled.

### Update Service Request Crm Dynamic Link

Prepare a catalog-supported FSM update for one exact SERVICE_REQUEST_CRM Dynamic Link.

1. Require exactly one exported target under SERVICE_REQUEST_CRM using the complete package-defined identity and requested BU scope. Reject zero/multiple matches, SERVICE_REQUEST_HCM or any other object type; never choose the first row.
2. Preserve target IDs, ObjectTypeId, BU scope, relationships and unchanged values. Apply only approved fields supported by that same-task export/XML, with no cross-object or cross-BU scope change.
3. Return validated update intent through DYNLINK.UPDATE_PREFLIGHT and UPDATE_HANDOFF_GATE to the owning Run Book/core.data-loader FSM workflow; core owns immutable preview, approval, submission and verification. Stop on unresolved mapping or ownership.
## Purpose

Manage Service CRM Dynamic Links and reuse this task for explicitly delegated Help Desk reads while preserving originating scope.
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

Route to core.data-loader.
## Guard Rails

1. Require an authenticated Fusion user context before any Fusion operation; use `core.auth.fusion-oauth-authentication`.
2. Do not use `core.fusion-api.rest-api-client` to create, update, or delete records.
3. Do not use `shared.setup-import.task-level-import` to create, update, or delete records.
## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export task setup data with `shared.setup-export.task-level-export`.
2. Validate exported or prepared task setup data with `shared.validation.setup-data-validator`.
3. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Service`
- Functional area / Setup Object: `Productivity Tools`
- Setup task name: `Manage Service Request Dynamic Links`
- Setup task code: `ORA_SVC_MANAGE_SERVICE_REQUEST_DYNAMIC_LINKS`




## Usage

Use this metadata file when planning, sequencing, exporting, importing, or validating setup data for `Manage Service Request Dynamic Links` under `Productivity Tools`.
