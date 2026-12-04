# Manage Journal Categories Input Validation

Scope: GL_MANAGE_JOURNAL_CATEGORIES, FSM-based task. Sources are listed in
ora_reference_lookups.md. REST response constraints below describe lookup
evidence; they are not an FSM create/update specification. The developer's
attached FSM export is the explicitly designated local source for the package
contract below. It does not establish new business values or create defaults.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Required Name | Explicitly supplied nonblank UserJeCategoryName (Name), maximum length 25; never defaulted | Block create/update preparation if missing or blank; do not derive it from Category Key | Obtain Name from the request; only Category Key may default from Name for a new category | Create/update preparation; developer-confirmed rule | |
| Update selectors | Original UserJeCategoryName (Name) or original JeCategoryKey (Category Key), at least one supplied for an exact, unique match; if both are supplied they must resolve to the same category | Block updates with neither selector, without one exact matched category, or with conflicting supplied selectors | Resolve either original selector exactly; retain proposed changes separately from selectors | Update preparation | find_journal_category_for_update |
| Existing category identity | JeCategoryName, or UserJeCategoryName plus explicit language context for lookup | Return missing identity; do not guess an identifier | Resolve against the documented Fusion LOV | Existing-category lookup or review | find_journal_category_by_identifier |
| Display-name alternative | UserJeCategoryName when JeCategoryName is not supplied | Require one exact candidate before adopting its identity | Use the display-name resolver and retain ambiguity/visibility limits | Display-name-only request | find_journal_category_by_display_name |
| FSM package structure | The three members, ordered headers and XML types documented below from the supplied export | Block malformed or wrong-task packages | Inspect the explicitly designated local archive | Offline baseline or candidate validation | inspect_journal_category_fsm_package |
| FSM-managed technical and language fields | No caller initialization required for the FSM-managed fields enumerated in ora_defaulting_rules.md; preserve the verified package shape | Do not request fabricated audit, version, seed or language values | Let FSM manage them using the developer-confirmed task contract | FSM create/update preparation | |
| Export baseline authority | Developer-designated attached ZIP; field names and contents at export time only | Do not claim baseline evidence without a designated source | Resolve the exact exported identity or key in that archive | Offline baseline review or update preservation | find_journal_category_in_package |
| Runtime change request | Explicit create/update operation, required Name, at least one original Name or Category Key selector for update, requested attribute values and their stated authority from the authorized caller | Return missing runtime inputs; do not treat a baseline export as a change request | Obtain the operation, scope and intended values through the active workflow; actual values are run-specific inputs rather than missing authored rules | Create/update preparation | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| New category internal identifier | JeCategoryName must be blank in the new-category CSV; FSM populates it. Do not copy Name/Key into it or fabricate an ID. Retain the assigned ID as a string after creation | New-category CSV preparation and post-create identity handling; developer-confirmed contract | |
| Existing category internal identifier | JeCategoryName must never be updated. Preserve the identifier resolved from an exact, unique match on either original Name (UserJeCategoryName) or original Category Key (JeCategoryKey); reject a candidate that changes it | Every existing-category update | find_journal_category_for_update |
| Migration view technical fields | Inspected JournalCategoryVO marks audit fields non-updateable; ObjectVersionNumber is also non-updateable and excluded by exportData for parent and translation views. Developer confirms audit/version/seed/language handling is owned by FSM. Do not add storage-only version/seed columns or turn exported audit values into caller-generated defaults | Comparing the attached export with source evidence and the developer-confirmed FSM-managed-field contract | |
| JeCategoryName | Lookup response identifier is a non-null string with maximum length 25; preserve its exact value and do not regenerate it from a displayed name | REST lookup evidence | find_journal_category_by_identifier |
| UserJeCategoryName | Lookup response displayed name is a non-null string with maximum length 25 | REST lookup evidence | find_journal_category_by_display_name |
| Description | Optional under the developer-confirmed task rule; when supplied, a string with maximum length 240. Omission during an update does not authorize clearing an existing description | Task input validation; REST and translation-table length evidence | |
| DisallowMjeFlag | Exclude from Manual Journal Entry checkbox corresponds to database DISALLOW_MJE_FLAG and FSM DisallowMjeFlag. TRUE/checked maps to Y. FALSE/unchecked maps to N, blank or database null equivalently; use N as the explicit CSV representation. Default and omission handling are owned by ora_defaulting_rules.md | Mapping supplied checkbox or REST boolean evidence into FSM; developer-confirmed contract | |
| Unexposed fields | Resolve JeCategoryKey, translations and exported DFF/audit values from the designated package; do not expect the four-attribute LOV to supply them or treat export columns as writable without an import contract | Export review and update preservation | find_journal_category_in_package |
| CSV syntax | Parse quoted fields, embedded commas/newlines and UTF-8/BOM safely; require each row to match its header width and each XML attribute to match its declared type | Package validation | inspect_journal_category_fsm_package |
| Identity and relationships | For exported baselines and existing records, require nonblank unique parent JeCategoryName and JeCategoryKey; translation parent links must resolve and agree with child JeCategoryName; require unique identity plus Language. New-category CSV rows instead have blank JeCategoryName for FSM assignment; do not apply the baseline nonblank-ID check to them or synthesize translation IDs | Baseline/existing-record integrity and operation-aware candidate validation; FSM owns new translation processing | inspect_journal_category_fsm_package |
| Translation preservation | Preserve Language and SourceLang and all nonrequested translations. A session-language REST/view result cannot replace the complete translation file | Update preservation | find_journal_category_in_package |

## Database Contract Evidence

These declarations come from the supplied 26B GL_JE_CATEGORIES_B page.
Database Not-null does not establish which CSV values the importer requires
from the caller or which the framework supplies. Length units are not
specified by the page; do not infer byte/character semantics.

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Base identifiers | JE_CATEGORY_NAME and JE_CATEGORY_KEY are separate required VARCHAR2 columns of length 25; the primary key is JE_CATEGORY_NAME | Reviewing the documented 26B storage contract | |
| Base DFF types | ATTRIBUTE_CATEGORY and ATTRIBUTE1 through ATTRIBUTE5 are VARCHAR2 length 150; ATTRIBUTE_DATE1 through ATTRIBUTE_DATE5 are DATE; ATTRIBUTE_NUMBER1 through ATTRIBUTE_NUMBER5 are NUMBER without listed precision. None is marked Not-null | Comparing storage types with the export XML dateTime/decimal representation; keep the verified CSV types | |
| Base audit fields | LAST_UPDATE_DATE and CREATION_DATE are required TIMESTAMP; LAST_UPDATED_BY and CREATED_BY are required VARCHAR2 length 64; LAST_UPDATE_LOGIN is VARCHAR2 length 32 without a Not-null marker | Storage contract review; audit initialization remains owned by the importer/framework | |
| Base version field | OBJECT_VERSION_NUMBER is required NUMBER precision 9. Updates increment it, and transactions compare it to detect intervening changes | Understanding optimistic concurrency; do not add this absent field to the attached CSV | |
| Base consolidation field | CONSOLIDATION_FLAG is VARCHAR2 length 1 without a Not-null marker and documented as not currently used | Storage contract review; this does not establish an import default or permission to discard the exported column | |
| Base internal fields | SEED_DATA_SOURCE is VARCHAR2 length 512; ORA_SEED_SET1 and ORA_SEED_SET2 are required VARCHAR2 length 1 internal EBR context fields with Y/N context values | Storage reference only; these fields are absent from the attached FSM CSV and are not new task inputs | |

## Translation Storage Contract Evidence

The supplied 26B GL_JE_CATEGORIES_TL page adds the following storage checks.
Use the attached CSV's separate parent-link column for its package relationship;
the database primary key does not replace that exported link. The page does
not enumerate enabled languages. The developer confirms translation processing
is handled by FSM import, so manual translation initialization is not a
separate FSCR prerequisite.

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Translation identity | JE_CATEGORY_NAME is required VARCHAR2 length 25; LANGUAGE is required VARCHAR2 length 4. Their pair is the documented primary key | Reviewing the documented 26B translation storage contract | |
| Translation language provenance | LANGUAGE identifies the translation language; SOURCE_LANG is required VARCHAR2 length 4 and identifies the original language of the translated content. Do not assume these two values must be equal | Reviewing exported translation language fields | |
| Translation text | USER_JE_CATEGORY_NAME is required VARCHAR2 length 25; DESCRIPTION is VARCHAR2 length 240 without a Not-null marker | Comparing translation text with the documented storage contract | |
| Translation audit | LAST_UPDATE_DATE and CREATION_DATE are required TIMESTAMP; LAST_UPDATED_BY and CREATED_BY are required VARCHAR2 length 64; LAST_UPDATE_LOGIN is VARCHAR2 length 32 without a Not-null marker | Storage contract review; do not infer caller-supplied CSV audit initialization | |
| Translation version and seed fields | OBJECT_VERSION_NUMBER is required NUMBER precision 9 with optimistic locking. SEED_DATA_SOURCE is VARCHAR2 length 512; required ORA_SEED_SET1/2 are internal VARCHAR2 length 1 EBR fields. These columns are absent from the verified translation CSV | Storage reference only; preserve the exported CSV header contract | |

## Entity Contract Evidence

The following checks are established by the 26.07 entity source linked in
ora_reference_lookups.md. Apply them when evaluating that entity contract;
the developer-confirmed task rules supply the FSM contract. The developer confirms task
compatibility from 26.10 through 27.01. Entity non-null declarations do not require copying source
audit values or supplying every field in a create CSV.

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Entity identities | JeCategoryName, UserJeCategoryName and JeCategoryKey are non-null strings with precision 25. JeCategoryName is the primary key and is updateable only while inserting; the other two have separate alternate unique keys | Source-compatible entity validation; EO XML lines 34-95 and 440-494 | |
| Entity text lengths | Description has precision 240; AttributeCategory and Attribute1 through Attribute5 have precision 150. Validate applicable flexfield configuration separately before assigning DFF values | Source-compatible entity validation; EO XML lines 165-283 | |
| Entity technical fields | ConsolidationFlag has precision 1 and is not updateable in the entity metadata. ObjectVersionNumber is a non-null integer change indicator with version history. Audit fields declare framework history behavior | Source-compatible entity contract review; EO XML lines 96-163 and 225-253 | |
| Entity manual-entry flag | DisallowMjeFlag is a string with precision 1; the inspected attribute definition supplies no enum or default. Developer-confirmed task defaults and blank/null handling are owned by defaulting rules; REST boolean conversion remains separate | Source-compatible entity contract review; EO XML lines 402-419 | |
| Service XML optionality | SDO fields have minOccurs 0, including fields marked non-null by the entity; optional XML elements are not evidence that an incomplete create will pass entity validation | Comparing SDO, entity and FSM contracts | |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| An existing identity is supplied | Lookup required | Use its exact identity resolver; reference lookup rules own requests and cardinality | find_journal_category_by_identifier |
| Required runtime operation, selectors, requested values or their authority are absent | Missing runtime input | Request the specific missing input and stop before preview/loading; do not invent values or report an authoring gap | |

## Attached FSM Package Contract

| Member | Role | Metadata evidence |
|---|---|---|
| GL_JOURNAL_CATEGORY_DEF.csv | Parent category records | BusinessObjectShortName GL_JOURNAL_CATEGORY_DEF; BatchName JournalCategory; XmlNodePath /JournalCategoryVO/JournalCategoryVORow |
| GL_JOURNAL_CATEGORY_DEF_TRANSLATION.csv | Translation records | BusinessObjectShortName GL_JOURNAL_CATEGORY_DEF_TRANSLATION; same batch; XmlNodePath /JournalCategoryVO/JournalCategoryVORow/JournalCategoryTranslation/JournalCategoryTranslationVORow |
| ASM_SETUP_CSV_METADATA.xml | Task, object and type contract | ObjectShortName GL_MANAGE_JOURNAL_CATEGORIES; ObjectType TASK; CreatedByFlow TASK_CSV_SERVICE (developer-directed contract correction); ProcessType EXPORT; ProcessStatus COMPLETED. The supplied baseline XML contains TASK_CSV; retain that observation as historical source evidence. |

### Parent Header Order and Types

| Position | Column | XML type |
|---|---|---|
| 1 | JeCategoryName | string |
| 2 | UserJeCategoryName | string |
| 3 | JeCategoryKey | string |
| 4 | LastUpdateDate | dateTime |
| 5 | LastUpdatedBy | string |
| 6 | CreationDate | dateTime |
| 7 | CreatedBy | string |
| 8 | LastUpdateLogin | string |
| 9 | Attribute1 | string |
| 10 | Attribute2 | string |
| 11 | Attribute3 | string |
| 12 | Attribute4 | string |
| 13 | Attribute5 | string |
| 14 | ConsolidationFlag | string |
| 15 | Description | string |
| 16 | AttributeCategory | string |
| 17 | AttributeDate1 | dateTime |
| 18 | AttributeDate2 | dateTime |
| 19 | AttributeDate3 | dateTime |
| 20 | AttributeDate4 | dateTime |
| 21 | AttributeDate5 | dateTime |
| 22 | AttributeNumber1 | decimal |
| 23 | AttributeNumber2 | decimal |
| 24 | AttributeNumber3 | decimal |
| 25 | AttributeNumber4 | decimal |
| 26 | AttributeNumber5 | decimal |
| 27 | DisallowMjeFlag | string |

### Translation Header Order and Types

| Position | Column | XML type or role |
|---|---|---|
| 1 | GL_JOURNAL_CATEGORY_DEF.JeCategoryName | CSV parent-link column; not a separate attribute in the child XmlAttributeList |
| 2 | JeCategoryName | string |
| 3 | LastUpdateDate | dateTime |
| 4 | LastUpdatedBy | string |
| 5 | CreationDate | dateTime |
| 6 | CreatedBy | string |
| 7 | LastUpdateLogin | string |
| 8 | UserJeCategoryName | string |
| 9 | Language | string |
| 10 | SourceLang | string |
| 11 | Description | string |

XML also advertises BatchSize 500 and ImportSequence 0. These are exported
metadata, not an instruction to split files or a proven task processing limit.
The service name in metadata is an internal identifier, not a public REST URL.
No CSV member is silently dropped, no translation is regenerated from a parent
label, and no source export audit identity becomes a create default.

## Baseline Inspection Outcomes

Only structural aggregate observations are retained. The attached export has
208 parent records and 416 translation records. Parent identifiers and business
keys are individually unique; all translation links resolve and the
identity/language composite is unique. Identifier and business key differ in
some rows, so they must remain separate. These counts are evidence about this
archive only, not runtime expected counts or customer-independent defaults.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MJC.VALIDATE_INPUT | step | 10 | validate_input | valid->MJC.INSPECT_PACKAGE;invalid->MJC.HANDLE_ISSUES | none | stop | Validate the requested operation and documented fields against the owning source; unresolved FSM contract or source authority blocks the task. |
