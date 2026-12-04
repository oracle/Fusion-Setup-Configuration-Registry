---
task_code: "ORA_MANAGE_SERVICE_REQUEST_MESSAGE_TYPES_AND_SUBTYPES"
task_name: "Manage Service Request Message Types and Subtypes"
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
  - core.fusion-api.apps-common.lookups

---

# Manage Service Request Message Types and Subtypes

## Setup Task Metadata

- Task name: `Manage Service Request Message Types and Subtypes`
- Task code: `ORA_MANAGE_SERVICE_REQUEST_MESSAGE_TYPES_AND_SUBTYPES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``







## FSM Contract

- `scope`: FSM adds one relationship between existing codes only; standalone code creation uses the separate registered standardLookups Data Loader contract, never this relationship package.
- `source`: Completed same-task export and ASM_SETUP_CSV_METADATA.xml. Revalidate every target export; the observed task structure is not a substitute for current environment evidence.

### ORA_SVC_LOOKUP_CODE_RELS

- `xml_node_path`: /LookupCodeRelationVO/LookupCodeRelationVORow
- `node_sequence`: 1
- `ChildLookupCode`: Exact requested existing ORA_SVC_MESSAGE_SUB_TYPE_CD code, verified by fresh core lookup GET before import.
- `ParentLookupCode`: Exact requested existing ORA_SVC_MESSAGE_TYPE_CD code, verified by fresh core lookup GET.
- `RelationCode`: Source-confirmed relationship identity for this same lookup pair; require approved provenance and uniqueness semantics. Never generate or copy a relation code without evidence that reuse or a new value is permitted.
- `ChildLookupType`: ORA_SVC_MESSAGE_SUB_TYPE_CD; require equality with current XML scope.
- `LookupTypeRelationRelationCode`: Exact source-confirmed lookup-type relation for this same child/parent pair; unresolved or multiple values block.
- `ChildLookupCodeMeaning`: Fresh verified child code Meaning; preserve case and text. This relationship field never changes the lookup code Meaning.
- `EnabledFlag`: Explicit approved relationship enabled state, serialized only in the representation confirmed by the same-task export and owning preview. Never assume it follows the code EnabledFlag.
- `DisplaySequence`: Approved relationship order within the target parent; validate the XML long type and source-confirmed ordering rules. Never copy an unrelated parent sequence as a default.
- `ParentLookupType`: ORA_SVC_MESSAGE_TYPE_CD; require equality with current XML scope.
## Use Cases

### Create Message Type

Create one new code under the existing ORA_SVC_MESSAGE_TYPE_CD lookup through core.data-loader.

1. Select ORA_SVC_MESSAGE_TYPE_CD as the exact fixed LookupType for this operation; reject another supplied type. The registered object route is REST-backed Data Loader, not FSM relationship packaging or direct REST.
2. Require the active selected Service project, exact task and Run Book binding, matching Fusion environment, and reviewed read/create privileges for the requested lookup and loader. Preserve the existing prevalidation decision; add no BOSS scope check.
3. Use core.data-loader sample generation for the registered standardLookups business object and current live schema. Keep the standardLookups root worksheet headers-only; populate only the lookupCodes child worksheet. Its LookupType column directly identifies the existing target type; never invent ParentIdentifier, populate a root row or create/update a lookup type.
4. Collect a customer-owned LookupCode without spaces, length 1-30; Meaning length 1-80; and an explicit EnabledFlag Y or N. Preserve case and supplied values. Set the child RestAction to POST for this create request. All other child columns remain blank; reject extra values, additional rows, other object types and update/delete/upsert intents.
5. Use resolve_message_code_target and find_message_code_duplicate through read-only core lookups. Require the exact existing target, User or Extensible configuration, complete zero exact-code matches and current access. Failed, partial, denied or ambiguous reads block; never treat them as absence.
6. Start the owning core.data-loader persistent interactive session with the standardLookups workbook and exact task context. Require successful current business-object/schema validation, then validate the captured records through MSGCODE nodes. Do not reread or modify the source after capture. Task rules request no separate load approval and perform no REST write.
7. Let the same live loader session own its immutable in-memory preview, contextual approval, conversion, upload and initiation. No rule terminal submits or retries a write. Lost/expired sessions or changed binding require fresh validation and approval, never saved approval replay.
8. Return accepted initiation separately from verified creation. When the owning workflow selects status/verification, use Data Loader status and a fresh exact-code core lookup read to verify LookupCode, Meaning and EnabledFlag in the correct type. Preserve request IDs, sanitized errors and uncertain/partial state; never resubmit, upsert or DELETE cleanup automatically.
9. A subtype code create does not create a parent Message Type mapping. For linking, first finish and verify code creation, then explicitly select the existing-code FSM relationship workflow with fresh parent/child evidence and its own loader validation/approval. An atomic create-and-link load is unsupported; do not silently downgrade a combined request.

### Create Message Subtype

Create one new code under the existing ORA_SVC_MESSAGE_SUB_TYPE_CD lookup through core.data-loader.

1. Select ORA_SVC_MESSAGE_SUB_TYPE_CD as the exact fixed LookupType for this operation; reject another supplied type. The registered object route is REST-backed Data Loader, not FSM relationship packaging or direct REST.
2. Require the active selected Service project, exact task and Run Book binding, matching Fusion environment, and reviewed read/create privileges for the requested lookup and loader. Preserve the existing prevalidation decision; add no BOSS scope check.
3. Use core.data-loader sample generation for the registered standardLookups business object and current live schema. Keep the standardLookups root worksheet headers-only; populate only the lookupCodes child worksheet. Its LookupType column directly identifies the existing target type; never invent ParentIdentifier, populate a root row or create/update a lookup type.
4. Collect a customer-owned LookupCode without spaces, length 1-30; Meaning length 1-80; and an explicit EnabledFlag Y or N. Preserve case and supplied values. Set the child RestAction to POST for this create request. All other child columns remain blank; reject extra values, additional rows, other object types and update/delete/upsert intents.
5. Use resolve_message_code_target and find_message_code_duplicate through read-only core lookups. Require the exact existing target, User or Extensible configuration, complete zero exact-code matches and current access. Failed, partial, denied or ambiguous reads block; never treat them as absence.
6. Start the owning core.data-loader persistent interactive session with the standardLookups workbook and exact task context. Require successful current business-object/schema validation, then validate the captured records through MSGCODE nodes. Do not reread or modify the source after capture. Task rules request no separate load approval and perform no REST write.
7. Let the same live loader session own its immutable in-memory preview, contextual approval, conversion, upload and initiation. No rule terminal submits or retries a write. Lost/expired sessions or changed binding require fresh validation and approval, never saved approval replay.
8. Return accepted initiation separately from verified creation. When the owning workflow selects status/verification, use Data Loader status and a fresh exact-code core lookup read to verify LookupCode, Meaning and EnabledFlag in the correct type. Preserve request IDs, sanitized errors and uncertain/partial state; never resubmit, upsert or DELETE cleanup automatically.
9. A subtype code create does not create a parent Message Type mapping. For linking, first finish and verify code creation, then explicitly select the existing-code FSM relationship workflow with fresh parent/child evidence and its own loader validation/approval. An atomic create-and-link load is unsupported; do not silently downgrade a combined request.

### Import Message Type Subtype Relationships

Add one mapping between an existing Message Type and existing Message Subtype through the task-owned FSM relationship package.

1. Require the active owning Run Book/core.data-loader FSM workflow for ORA_MANAGE_SERVICE_REQUEST_MESSAGE_TYPES_AND_SUBTYPES in the same Service project/environment. Use shared.setup-export.task-level-export for a completed full same-task export plus XML. A template establishes structure only; a complete current data snapshot is required for relationship values and duplicate detection.
2. Resolve the exact existing parent and child through verify_message_relationship_lookup_codes. Import validation requires fresh GET evidence that both codes exist with supported enabled/date state; planned code creation is never evidence. A read error is never absence.
3. Run resolve_message_relationship_package. Require the exact task, environment, child/parent scope, ORA_SVC_LOOKUP_CODE_RELS member, XML node and headers. Resolve RelationCode and LookupTypeRelationRelationCode from an unambiguous same-task same-lookup-pair relationship contract in the current export or separately source-backed approved evidence. Do not derive either code from a label, unrelated task or example. Header-only exports without this value evidence stop before load preview.
4. Require zero existing relationships for the full resolved relation identity and exact requested parent/child pair. Stop on duplicate, incomplete snapshot or conflicting mappings; do not update, reparent or upsert. Verify the requested one-link change and all field provenance through the task FSM contract and the owning loader preflight.
5. Return validated add-relationship intent and immutable same-task source evidence to the owning core.data-loader FSM workflow. That workflow owns package construction, exact ZIP/checksum preview, its single approval, import/status polling and errors. This task terminal submits nothing and requests no duplicate load approval.
6. Verify the exact parent/child mapping and approved relationship fields with a fresh completed same-task data export after successful import. Retain existing-code verification and mapping verification separately. On failure or timeout preserve partial state and process IDs; never retry a write/import or delete the subtype automatically.
## Purpose

Read Message Type/Subtype codes, create one new code through the registered standardLookups Data Loader workflow, and link existing codes through the separate same-task FSM relationship workflow.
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

1. Preserve authenticated project/task/environment and active Run Book binding; code creation uses core.data-loader with registered standardLookups and live schema, while existing-code mappings retain FSM.
2. Core lookups and the shared REST client are read-only here. Task nodes never dispatch a direct REST write, invoke a core lookup create lifecycle, or request a second load approval.
3. Populate only lookupCodes with the exact supported LookupType, supplied LookupCode, Meaning, explicit EnabledFlag and create RestAction POST; keep standardLookups root rows empty and every other child value blank.
4. Require current U/E configuration, complete exact duplicate absence, lookup/loader privileges, successful live schema validation and captured-source validation before the owning loader preview.
5. Use one persistent loader session for validation, preview, approval and submission; no source reread or metadata refresh after approval, no saved approval replay, and no automatic write/import retry, upsert or DELETE cleanup.
6. Preserve the existing prevalidation decision and add no BOSS scope gate. Code creation and FSM mapping are separate phases; no atomic create-and-link or implicit type creation is selected.
## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export task setup data with `shared.setup-export.task-level-export`.
2. Validate exported or prepared task setup data with `shared.validation.setup-data-validator`.
3. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Service`
- Functional area / Setup Object: `Productivity Tools`
- Setup task name: `Manage Service Request Message Types and Subtypes`
- Setup task code: `ORA_MANAGE_SERVICE_REQUEST_MESSAGE_TYPES_AND_SUBTYPES`




## Usage

Use this metadata file when planning, sequencing, exporting, importing, or validating setup data for `Manage Service Request Message Types and Subtypes` under `Productivity Tools`.
