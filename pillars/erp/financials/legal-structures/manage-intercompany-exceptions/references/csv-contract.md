# Native FSM association CSV contract

## Package identity

| Item | Required value |
|---|---|
| Business task / Run Book attribution | XLE_MANAGE_INTERCOMPANY_EXCEPTIONS |
| Native exported task | XLE_MANAGE_ASSOCIATED_BUSINESS_ENTITIES |
| Business object / data member | XLE_ASSOCIATION / XLE_ASSOCIATION.csv |
| Metadata member | ASM_SETUP_CSV_METADATA.xml |
| Row node | /AssociationDataVO/AssociationDataVORow |
| Selected context / type | RELATED_LEGAL_ENTITIES / 10006 |
| ZIP layout | Exactly the two root members above; no wrapper directory, extra members, duplicate names or unsafe paths |
| Encoding | UTF-8 without BOM; LF records; standard CSV quoting |
| Metadata | Preserve original populated-export bytes, task identity, object/node and attribute/type definitions |

Reject export/header drift instead of silently dropping or adding columns. Retain the exact header order below and all trailing empty cells. Do not round-trip the CSV through a spreadsheet editor. The original package may contain associations for other contexts; select only requested exception rows for the outgoing data body.

## All exported fields

For a create, start from 40 blank cells. For an explicit update, select the existing row and preserve its business/DFF fields, changing only the requested end date. Blank audit fields in outgoing rows; the target owns them. Never place display names, PartyId or database surrogate keys in the two identifier columns.

| Position | CSV field | Export type | Population rule |
|---|---|---|---|
| 1 | AssociationTypeId | long | 10006, observed UI seed for RELATED_LEGAL_ENTITIES. Preserve/verify target seed; do not derive from an unrelated association. |
| 2 | EffectiveFrom | date | New row YYYY/MM/DD. Existing pair matching uses target MAX(EFFECTIVE_FROM), replacing incoming start date. Preserve exported start date; block unsupported start-date change. |
| 3 | LeIdentifierSubject | string | Exact LegalEntityIdentifier of scoped entity; server resolves SUBJECT_ID. No PartyId or display name in this cell. |
| 4 | LeIdentifierSubjectParent | string | Blank on create; preserve the exported value on update. Used by other association contexts; retain the complete column shape. |
| 5 | LeIdentifierObject | string | Exact LegalEntityIdentifier of exception counterpart; server resolves OBJECT_ID. Unique REST match required. |
| 6 | BusinessEntityType | string | Blank on create; preserve the exported value on update. Used by other association contexts; retain the complete column shape. |
| 7 | BusinessEntityOrgName | string | Blank on create; preserve the exported value on update. Used by other association contexts; retain the complete column shape. |
| 8 | BusinessEntityLocation | string | Blank on create; preserve the exported value on update. Used by other association contexts; retain the complete column shape. |
| 9 | BusinessEntityAddress | string | Blank on create; preserve the exported value on update. Used by other association contexts; retain the complete column shape. |
| 10 | BsvValueSetCode | string | Blank on create; preserve the exported value on update. Used by other association contexts; retain the complete column shape. |
| 11 | BsvFlexValue | string | Blank on create; preserve the exported value on update. Used by other association contexts; retain the complete column shape. |
| 12 | Context | string | RELATED_LEGAL_ENTITIES. Selects the legal-entity exception import branch; not a DFF context. |
| 13 | AssocInformation1 | string | New row: blank; custom DFF input is outside initial scope. Explicit update: preserve the selected exported row's existing DFF values when not requested; do not blank existing data. |
| 14 | AssocInformation10 | string | New row: blank; custom DFF input is outside initial scope. Explicit update: preserve the selected exported row's existing DFF values when not requested; do not blank existing data. |
| 15 | AssocInformation11 | string | New row: blank; custom DFF input is outside initial scope. Explicit update: preserve the selected exported row's existing DFF values when not requested; do not blank existing data. |
| 16 | AssocInformation12 | string | New row: blank; custom DFF input is outside initial scope. Explicit update: preserve the selected exported row's existing DFF values when not requested; do not blank existing data. |
| 17 | AssocInformation13 | string | New row: blank; custom DFF input is outside initial scope. Explicit update: preserve the selected exported row's existing DFF values when not requested; do not blank existing data. |
| 18 | AssocInformation14 | string | New row: blank; custom DFF input is outside initial scope. Explicit update: preserve the selected exported row's existing DFF values when not requested; do not blank existing data. |
| 19 | AssocInformation15 | string | New row: blank; custom DFF input is outside initial scope. Explicit update: preserve the selected exported row's existing DFF values when not requested; do not blank existing data. |
| 20 | AssocInformation16 | string | New row: blank; custom DFF input is outside initial scope. Explicit update: preserve the selected exported row's existing DFF values when not requested; do not blank existing data. |
| 21 | AssocInformation17 | string | New row: blank; custom DFF input is outside initial scope. Explicit update: preserve the selected exported row's existing DFF values when not requested; do not blank existing data. |
| 22 | AssocInformation18 | string | New row: blank; custom DFF input is outside initial scope. Explicit update: preserve the selected exported row's existing DFF values when not requested; do not blank existing data. |
| 23 | AssocInformation19 | string | New row: blank; custom DFF input is outside initial scope. Explicit update: preserve the selected exported row's existing DFF values when not requested; do not blank existing data. |
| 24 | AssocInformation2 | string | New row: blank; custom DFF input is outside initial scope. Explicit update: preserve the selected exported row's existing DFF values when not requested; do not blank existing data. |
| 25 | AssocInformation20 | string | New row: blank; custom DFF input is outside initial scope. Explicit update: preserve the selected exported row's existing DFF values when not requested; do not blank existing data. |
| 26 | AssocInformation3 | string | New row: blank; custom DFF input is outside initial scope. Explicit update: preserve the selected exported row's existing DFF values when not requested; do not blank existing data. |
| 27 | AssocInformation4 | string | New row: blank; custom DFF input is outside initial scope. Explicit update: preserve the selected exported row's existing DFF values when not requested; do not blank existing data. |
| 28 | AssocInformation5 | string | New row: blank; custom DFF input is outside initial scope. Explicit update: preserve the selected exported row's existing DFF values when not requested; do not blank existing data. |
| 29 | AssocInformation6 | string | New row: blank; custom DFF input is outside initial scope. Explicit update: preserve the selected exported row's existing DFF values when not requested; do not blank existing data. |
| 30 | AssocInformation7 | string | New row: blank; custom DFF input is outside initial scope. Explicit update: preserve the selected exported row's existing DFF values when not requested; do not blank existing data. |
| 31 | AssocInformation8 | string | New row: blank; custom DFF input is outside initial scope. Explicit update: preserve the selected exported row's existing DFF values when not requested; do not blank existing data. |
| 32 | AssocInformation9 | string | New row: blank; custom DFF input is outside initial scope. Explicit update: preserve the selected exported row's existing DFF values when not requested; do not blank existing data. |
| 33 | AssocInformationContext | string | Blank on create; preserve the selected existing row on update. Custom DFF changes are outside this version. |
| 34 | CreatedBy | string | Keep column, leave blank for new row. Do not copy source audit actor, login or timestamps. Blank audit fields succeeded in live import. |
| 35 | CreationDate | dateTime | Keep column, leave blank for new row. Do not copy source audit actor, login or timestamps. Blank audit fields succeeded in live import. |
| 36 | EffectiveTo | date | Create: blank means open-ended. Update: blank clears stored date (live verified); omitted user value must preserve exported date. Explicit date YYYY/MM/DD must be ≥ start. |
| 37 | LastUpdateDate | dateTime | Keep column, leave blank for new row. Do not copy source audit actor, login or timestamps. Blank audit fields succeeded in live import. |
| 38 | LastUpdateLogin | string | Keep column, leave blank for new row. Do not copy source audit actor, login or timestamps. Blank audit fields succeeded in live import. |
| 39 | LastUpdatedBy | string | Keep column, leave blank for new row. Do not copy source audit actor, login or timestamps. Blank audit fields succeeded in live import. |
| 40 | EstablishmentName | string | Blank on create; preserve the exported value on update. Used by other association contexts; retain the complete column shape. |

## Identity and update behavior

The minimum new row supplies AssociationTypeId, EffectiveFrom, LeIdentifierSubject, LeIdentifierObject and Context. EffectiveTo is optional. There is no parent/child CSV pair; both legal entities must already exist. Server resolution maps natural identifiers to target-local association subject/object IDs. AssociationId, SubjectId, ObjectId, PartyId and ObjectVersionNumber are not CSV columns.

Treat `(type, subject identifier, object identifier)` as the candidate pair. The migration service obtains the target's maximum existing EffectiveFrom for this pair before merging. Therefore a supplied different start date can be ignored by Fusion. This version blocks start-date changes and multiple historical matches. A different end date is supported; blank end date clears the stored value. Omitted end-date intent must preserve the baseline value.

Unchanged rows are no-ops. Do not include them merely to retain baseline data; omission from an import package is not a delete request. Never generate a reverse pair without separate input. Source audit identities are not copied to new rows.

## Verification evidence

Capture completed baseline export identity, same-target provenance, original XML/header identity, canonical requested keys and intended row diff. During Data Loader validation compare that plan with its captured native source, not a new read of the input path. Core owns the approval binding; this reference does not add a digest or file-based approval gate.

On requested post-import verification, require terminal success with expected association count and zero failures; disclose warnings rather than treating them as clean success. A readback export must show one selected row per supported pair, expected start/end values and unchanged unrelated baseline rows. An accepted initiation or completed flag alone does not prove this result.
