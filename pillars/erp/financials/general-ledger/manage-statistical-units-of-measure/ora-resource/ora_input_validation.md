# Statistical units of measure input validation

Sources: [source boundaries](../SKILL.md#sources-and-evidence-boundaries),
TABLE, BO and CATALOG. Field limits are storage-informed FSCR preflight;
the target-compatible native template determines the import schema.
Run Books provide inputs; this resource validates their shape.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Operation | Explicit create or update intent | Block ambiguous intent | Clarify the intended operation before payload preparation | Every assignment | |
| Chart identity | Explicit chart name/code or chart identifier, mutually consistent if several are supplied | Block | Resolve one chart using the public lookup and confirm its native template mapping | Every assignment | resolve_statistical_uom_chart |
| Account and unit | Account segment value as literal nonblank text and unit of measure as nonblank text | Block | Obtain both values; no invented account or unit | Create; update requires a complete intended post-update unit | |
| Update baseline | Existing assignment identity and current values | Block update | Resolve the exact composite key before comparing changes | Update | find_statistical_uom_assignment |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Account value type and length | Require text of at most 25 characters; preserve leading zeroes and case; refuse numeric coercion or truncation | Every assignment; TABLE | |
| Unit type and length | Require nonblank text of at most 25 characters; do not substitute STAT or an SCM UOM code | Every assignment; TABLE | |
| Description shape | Optional text of at most 240 characters. Retain the Description column even when its cell is blank; distinguish omitted requested changes from explicit blank input through the defaulting resource. Process acceptance alone does not establish stored field clearing | Every assignment; TABLE and native CSV profile | |
| Identifier shape | Require a positive integer when an internal chart identifier is supplied; do not equate structure instance ID with chart number | ID-based lookup; COA | |
| Native CSV column contract | Require the eleven exact columns and two-member layout in the Native FSM profile below; confirm agreement with the compatible template and preserve metadata bytes; Description means unit description | Native FSM payload preparation; target-compatible template required | |
| Native CSV serialization | Preserve the compatible template's header bytes and serialization. The verified profile is UTF-8 without BOM, LF line endings and quoted fields. Reject a leading BOM or changed native header before preview; serialize data rows using the same profile. Generic CSV parsing alone is insufficient because it can hide a BOM/header change | Every native FSM archive | |
| Native chart-reference values | Use ApplicationShortName GL and KeyFlexfieldCode GL# within the compatible native profile, with the freshly resolved chart StructureInstanceCode. Numeric IDs are different fields; incompatible native context blocks. Do not request a full-data export merely to re-establish these profile constants after a successful BOSS check | Native FSM payload preparation | |
| Native FSM operation contract | Use the full Native FSM profile below for create and same-key update. Require explicit intent and an accepted baseline; retain every native column and blank audit cells. Do not invent an operation column or infer native upsert behavior from a successful load | Native FSM payload preparation | |
| Brand-new unit text | Accept explicit nonblank statistical unit text within the documented limit. Do not require an SCM unit code, conversion class or an existing statistical-unit catalogue entry. Preserve literal case and text | A new unit name is requested | |
| Multirow shape | Require the same verified native schema for every row; no unknown/duplicate columns, malformed CSV or metadata changes. Preserve account text through spreadsheet/CSV conversion | Bulk input | |
| Multibyte boundaries | Storage documentation alone does not establish encoded-length behavior for non-ASCII values; block material uncertain multibyte cases pending compatible native evidence, without shortening text | Non-ASCII values whose encoded boundary is material | |

## Native FSM profile

Obtain the exact-task, same-target template through the shared export workflow
when no explicitly compatible template is available. Require
`GL_STAT_ACCOUNT_UOM.csv` and `ASM_SETUP_CSV_METADATA.xml`. Preserve the original
ZIP and copy the XML member bytes unchanged into the reviewed import package.
The compatible CSV header is:

```text
"AccountSegmentValue","ApplicationShortName","KeyFlexfieldCode","StructureInstanceCode","UnitOfMeasure","Description","LastUpdateDate","LastUpdatedBy","CreationDate","CreatedBy","LastUpdateLogin"
```

Use the compatible template's exact header bytes, UTF-8 without BOM, LF line
endings and quoted fields. Check raw bytes before decoding; a decoder that
silently removes a BOM can conceal an incompatible header. Generic ZIP/CSV
parsing does not establish native FSM compatibility.

Map the fields as follows:

- AccountSegmentValue is literal natural-account text, preserving leading zeroes.
- ApplicationShortName is GL and KeyFlexfieldCode is GL# in this native profile.
- StructureInstanceCode is the resolved chart code; neither numeric chart number
  nor structure-instance ID belongs in that column.
- UnitOfMeasure is the intended statistical unit text; Description describes
  that unit, rather than the natural account.
- Keep all five audit columns present with blank cells. Never fabricate creator,
  updater, dates, session identity or optimistic-lock fields.

Match XML attributes by exact column name; CSV order need not equal XML mapping
order. The native metadata maps StatisticalUnitOfMeasureVO/StatisticalUnitOfMeasureVORow.
Do not add RestAction, operation flags, object IDs or columns absent from the
compatible template. Task context carries create/update intent outside the CSV.
Omitted native columns are outside this profile. A blank cell is input, not
independent evidence that a stored field was cleared.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SUOM.INPUT | step | 10 | validate_input | pass->SUOM.LOOKUPS;fail->SUOM.RETURN_ISSUES | none | stop | Validate every supplied row against this contract before lookups |
