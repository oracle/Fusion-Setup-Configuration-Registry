# Shipping Legal Entity Document Sequences Input Validation

## Supported Scope

Use Data Loader mode FSM for ORA_WSH_MANAGE_SHIPPING_LEGAL_ENTITY_DOCUMENT_SEQUENCES under SCM, Manufacturing and Supply Chain Materials Management, Shipping. The author explicitly selected FSM only. Do not require REST business-object registration or substitute a direct REST write.

This resource pack supports preparation of native FSM packages containing canonical values. It does not implement friendly-name/code conversion, create an import payload from UI labels, or authorize an import. Follow the generated task skill's Data Loader route, active project binding, validation, immutable preview, and approval workflow.

## Evidence

| Source | Verified Facts | Limits |
|---|---|---|
| Effective task catalog | Exact task code/name and CSV export/import support | Catalog support is not successful import evidence |
| FSM export package | Two related CSV members, metadata, headers, and XML types | Observed export format, not a claim that all exported columns are writable |

## Observed Package

| Member | Role | Observed Columns |
|---|---|---|
| ORA_FND_APP_DOCSEQ_LEGAL.csv | Parent sequence; metadata NodeSequence 1 | Name, ApplicationId, AuditTableName, CreatedBy, CreationDate, DbSequenceName, EndDate, InitialValue, LastUpdateDate, LastUpdateLogin, LastUpdatedBy, MessageFlag, ModuleId, StartDate, TableName, Type, ValidateTransactionDate |
| ORA_FND_APP_DOCSEQ_LEGAL_ASSIGNMENT.csv | Child assignment; metadata NodeSequence 2 | ORA_FND_APP_DOCSEQ_LEGAL.Name, ApplicationId, CategoryCode, LegalEntityIdentifier, MethodCode, StartDate, CreatedBy, CreationDate, EndDate, LastUpdateDate, LastUpdateLogin, LastUpdatedBy |
| ASM_SETUP_CSV_METADATA.xml | Native FSM loader and relationship metadata | Preserve the package metadata and member relationships for governed FSM handling |

The child CSV carries the parent reference in ORA_FND_APP_DOCSEQ_LEGAL.Name. The XML maps the child beneath DocumentSequencesLegalLoaderVORow. Do not flatten the two CSVs into independent REST business objects. This is a task-local parent/child structure, not Run Book cross-task sequencing.

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Selected task and route | Evaluate this pack only for the exact task and FSM route; report a mismatch rather than substituting a task or loader | Preparing task input | |
| Friendly input boundary | Use canonical FSM values already present in the native source. If preparing the source requires an unverified name/code conversion, stop with the field and missing resolver contract; do not guess or reuse an unrelated record's IDs | Preparing task input | |
| Backend ownership | Leave required fields, lengths, uniqueness, dates, domain values, audit handling, keys, relationship enforcement, and final import acceptance to Data Loader/Fusion | All input | |
| No local transformation | Preserve supplied values and blanks. No local default, checkbox conversion, or friendly-value normalization is approved | All input | |

LegalEntityIdentifier is an input explicitly exposed by the assignment loader. Passing it unchanged is not a local name-to-ID resolver.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|---|
| SHIPLEGAL.INPUT_SCOPE | decision | 10 | validate_input | passed->SHIPLEGAL.LOOKUP_READINESS;failed->SHIPLEGAL.DIAGNOSE | none | stop | Before preparation; passed means exact task/FSM scope and no unsupported friendly-input conversion, failed means a scope mismatch or unsupported conversion |
