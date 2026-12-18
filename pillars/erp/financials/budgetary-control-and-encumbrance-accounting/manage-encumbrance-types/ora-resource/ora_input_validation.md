# Encumbrance Type Input Validation

Owns input shape, native CSV mapping and field bounds. Defaults, lookup mechanics,
dependency policy and business conflict decisions have separate owners.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Operation | Explicit create or update intent per base row | Block ambiguous upsert intent | Collect intended action before comparing target records | Every request | |
| Base identity | Create: EncumbranceType and optional EncumbranceTypeCode; update intake: exact existing name or code resolving one current identity, with both stable native fields materialized before archive preparation | Block an unidentified update or missing/whitespace-only resolved name | Resolve a supplied update code to its current source-language name, or name to code; do not request redundant values when the declared lookup resolves one consistent identity | Every base row | find_encumbrance_types |
| Translation identity | ORA_GL_ENCUMBRANCE_TYPE.EncumbranceType, EncumbranceType, Language; SourceLang resolved before serialization | Block incomplete child | Collect translated name and installed language; resolve source language | Translation rows present | resolve_installed_languages |
| Native envelope | Exact-task compatible target template, both native CSV members, original ASM_SETUP_CSV_METADATA.xml bytes | Block archive preparation | Route template-only export when no explicit compatible template context exists | FSM import | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Name | Require non-whitespace EncumbranceType of at most 80 characters; preserve original case, accents, punctuation and surrounding spaces | Base and translated names | |
| Description | Optional text, at most 240 characters; distinguish omitted input from explicit clearing intent | Base and translation rows | |
| Code | Optional on create; if supplied require non-whitespace text of at most 30 characters; treat numeric-looking codes as strings | Base rows | |
| Enabled input | Accept boolean true/false or exact Y/N and serialize to Y/N; reject all other supplied values, including blank, X and ambiguous words | Supplied EnabledFlag | |
| Native enabled value | Require explicit Y or N after defaulting; a UI default is not an FSM CSV default | Prepared archive | |
| Language shape | Require nonempty installed application language codes, at most 4 characters; do not substitute an ISO tag for an application code | Translation Language and SourceLang | resolve_installed_languages |
| Flexfield shape | Only AttributeCategory and Attribute1 through Attribute5 exist in this native schema; each physical column is at most 150 characters; deployed segment rules can be stricter | Flexfield values supplied | |
| Flexfield support boundary | Populated flexfield values require current authoritative owner metadata proving DFF identity, context, segment-to-column mapping, requiredness, deployment and value-set eligibility; block this task preview while any is unresolved; never infer a label or limit from another environment | AttributeCategory or Attribute1 through Attribute5 populated | |
| Read-only identity | EncumbranceTypeId is a read result, not a native CSV field; reject it as an import assignment | Input requests identity assignment | |
| Audit values | CreatedBy, CreationDate, LastUpdateDate, LastUpdateLogin and LastUpdatedBy are native schema columns, not user assignments; keep empty in newly prepared business-data imports | CSV preparation | |
| Package duplicates | Reject repeated exact parent names or supplied codes and repeated exact parent-name plus Language child keys within one archive; retain all offending row numbers | Multirow inputs | |
| Parent link shape | Require the child link to equal the exact base EncumbranceType in the same archive; the child EncumbranceType is its translated name | Translation rows | |
| Base-language projection | An included child whose Language equals the resolved language context of the base row must have the same EncumbranceType and Description as that base row. Reject inconsistent prepared representations; do not use a child name to bypass the rename boundary. Resolve the base language from the current context, not a hardcoded code or every child's SourceLang | Prepared archive contains the base-language child | resolve_installed_languages |
| CSV fidelity | Use the fresh native header order, valid UTF-8 CSV quoting and blank cells for unused native columns; preserve Unicode, commas, quotes and significant spaces; never manually split CSV on commas | CSV preparation | |
| Description line endings | Retain source text when preparing CSV. Native FSM has been observed to convert CRLF to LF in base and translated descriptions; retain and disclose the raw difference during verification. Do not collapse line breaks, trim names/codes or claim a byte-exact CRLF requirement was met by LF | Multiline descriptions | |
| Envelope identity | Require exact TaskCode, expected object names, compatible release and selected target provenance; compare the metadata member digest to the retained template bytes | Native ZIP preparation | |
| Archive hygiene | Require one copy of each expected member, no path traversal or unrelated setup objects; maintain an expected base/child row inventory | Native ZIP preparation | |

## Native Schema

The native template is the runtime authority for member names, column order and
metadata. If it differs from this contract, stop for review rather than removing
unknown columns or borrowing another task's template.

| Member | Exact columns in order |
|---|---|
| ORA_GL_ENCUMBRANCE_TYPE.csv | EncumbranceType,Attribute1,Attribute2,Attribute3,Attribute4,Attribute5,AttributeCategory,CreatedBy,CreationDate,Description,EnabledFlag,EncumbranceTypeCode,LastUpdateDate,LastUpdateLogin,LastUpdatedBy |
| ORA_GL_ENCUMBRANCE_TYPE_TRANSLATION.csv | ORA_GL_ENCUMBRANCE_TYPE.EncumbranceType,CreatedBy,CreationDate,Description,EncumbranceType,Language,LastUpdateDate,LastUpdateLogin,LastUpdatedBy,SourceLang |
| ASM_SETUP_CSV_METADATA.xml | Preserve native bytes, including environment and process metadata; do not author replacement XML |

| Business input | Native destination | Interpretation |
|---|---|---|
| Source-language name | Base EncumbranceType | Base package link key; never normalize it |
| Stable code | Base EncumbranceTypeCode | Caller-supplied business code or server-generated code; not an ID assignment |
| Enabled | Base EnabledFlag | Materialized Y/N |
| Base description | Base Description | Source-language text |
| Parent source-language name | Child ORA_GL_ENCUMBRANCE_TYPE.EncumbranceType | Exact same-package parent link |
| Translated name and description | Child EncumbranceType and Description | Text in child Language |
| Application language codes | Child Language and SourceLang | Installed language identities, not browser locale or country |
| Owner-validated DFF values | AttributeCategory and Attribute1 through Attribute5 | Conditional support only after the metadata gate passes |

## Native Metadata Boundaries

These are observed task-template identities for compatibility review, not public
API paths or instructions to rebuild the metadata member. The selected fresh
template remains authoritative; a different contract requires review.

| Native item | Observed task contract |
|---|---|
| Root object / batch | ORA_GL_ENCUMBRANCE_TYPE / JournalEncumType |
| Root XML node | /JournalEncumTypeVO/JournalEncumTypeVORow |
| Translation object | ORA_GL_ENCUMBRANCE_TYPE_TRANSLATION |
| Translation XML node | /JournalEncumTypeVO/JournalEncumTypeVORow/JournalEncumTypeTranslation/JournalEncumTypeTranslationVORow |
| Import service metadata | oracle.apps.financials.generalLedger.journalSetup.encumbTypes.encumbSetupSourceService.EncumbranceTypeServiceService; native FSM service identity only, never a direct REST route |
| Native BatchSize | 500 in the template; not a caller-assigned value, Data Loader processing limit or proof of row completion |

## Evidence Boundaries

[Published REST metadata](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-encumbrancetypeslov-get.html)
documents read-only name/code/description bounds and the LOV fields. The native
CSV schema and required EnabledFlag are target-contract observations, not REST
write mappings. Observed form behavior preserves exact case and surrounding
spaces, accepts Unicode, defaults Enabled on, and rejects blank or overlength
names. Native import can accept a non-Y/N flag; rejecting it is FSCR policy.

The [26A base-table topic](https://docs.oracle.com/en/cloud/saas/financials/26a/oedmf/glencumbrancetypesb-27802.html)
supports physical flexfield bounds. Its individual 26D replacement has not been
located; do not treat the older table topic as proof of current deployment or of
deployed value-set rules. No implementation-source validation rules are claimed.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ENC.INPUT | step | 10 | validate_input | passed->ENC.DEFAULTS;failed->ENC.DIAGNOSE | none | stop | Every selected request; pre-default input shape and package contract |
| ENC.PREPARED | step | 60 | validate_input | passed->ENC.DESIGN;failed->ENC.DIAGNOSE | ENC.DEPENDENCIES | stop | Recheck materialized native fields, row inventory and archive after defaults and lookups |
