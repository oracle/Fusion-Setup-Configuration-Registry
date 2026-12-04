# Document Sequence Categories Input Validation

## Scope and Evidence

This task uses Data Loader mode FSM only, as confirmed by the author. The effective catalog identifies FND_MANAGE_DOCUMENT_SEQUENCE_CATEGORIES under Shipping and confirms CSV export/import support. REST BO registration is not required for this route.

The FSM package contains FND_APP_DOCSEQ_CATEGORY.csv and identifies the FSM business object FND_APP_DOCSEQ_CATEGORY in ASM_SETUP_CSV_METADATA.xml. That identifier is not a registered Data Loader REST BO discriminator.

Keep populated exports and run-specific evidence in the active project's untracked workspace. The observed export format does not establish a complete import contract or support for every operation.

## Observed CSV Fields

These names and types are observations from the CSV header and export XML. They do not declare required fields, writable attributes, keys, defaults, or local validation rules.

| CSV Field | Export XML Type | Evidence |
|---|---|---|
| Code | string | CSV header and XmlAttributeTypeList |
| ApplicationId | long | CSV header and XmlAttributeTypeList |
| CreatedBy | string | CSV header and XmlAttributeTypeList |
| CreationDate | dateTime | CSV header and XmlAttributeTypeList |
| Description | string | CSV header and XmlAttributeTypeList |
| LastUpdateDate | dateTime | CSV header and XmlAttributeTypeList |
| LastUpdateLogin | string | CSV header and XmlAttributeTypeList |
| LastUpdatedBy | string | CSV header and XmlAttributeTypeList |
| ModuleId | string | CSV header and XmlAttributeTypeList |
| Name | string | CSV header and XmlAttributeTypeList |
| TableName | string | CSV header and XmlAttributeTypeList |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Task and route identity | Require the selected task to be FND_MANAGE_DOCUMENT_SEQUENCE_CATEGORIES, with Data Loader mode FSM; stop on a different task or route | Before evaluating this task's rules | |
| Backend validation boundary | Delegate required fields, lengths, uniqueness, domains, keys, audit-attribute handling, and supported import operations to the governed Data Loader/Fusion contract; do not infer them from export columns | Preparing task input | |
| Friendly input boundary | Preserve supplied values and blanks; no local friendly-value normalization or default is approved | Preparing task input | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|---|
| DOCSEQCAT.INPUT_SCOPE | decision | 10 | validate_input | passed->DOCSEQCAT.EVIDENCE;failed->DOCSEQCAT.DIAGNOSE | none | stop | Before task preparation; passed means identity and route match, failed means they do not |
