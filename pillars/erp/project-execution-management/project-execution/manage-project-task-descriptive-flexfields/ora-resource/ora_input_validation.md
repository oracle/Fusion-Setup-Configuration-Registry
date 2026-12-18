# Project Task DFF Input Validation

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJT_TASK_DFF.INPUT | step | 10 | validate_input | passed->PJT_TASK_DFF.LOOKUPS;failed->PJT_TASK_DFF.RETURN_ISSUES | none | stop | Selected stage; require definition fields only for definition work |

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Target and operation | Confirmed environment; project_id; operation; PJT_PROJECT_EXECUTION_MGMT / ORA_PJT_PROJECT_EXECUTION_FA; ApplicationId 10037; exact DescriptiveFlexfieldCode | Block external operation | Resolve exact task membership and registered parent | Every request |  |
| Included flexfield ancestor | Exact keys plus verified current Name and Delimiter | Hold preparation for absent, blank, invalid or unverified required values | Carry unchanged values from the exact current parent in its selected language; parent-property changes remain held | Every parent data row, including child-only changes | find_pjt_task_dff_current_configuration |
| New global or ordinary character segment | Name or SegmentCode; compatible ValueSetCode; DisplayType; resolved ColumnName and data type; reviewed flags and dimensions | Return pending fields; no package | Resolve the common DFF blueprint and required choices | Create global segment |  |
| Ordinary context | Explicit code, API identifier, name and enabled flag; exact existing parent | Return missing field or collision | Validate context physical length, reserved branches and final batch linkage | Context create/update |  |
| Context-sensitive segment | Exact ordinary context plus complete character segment fields | Block unresolved context | Resolve existing context or include its creation in the same native hierarchy | Context segment create/update |  |
| Segment label | Exact label code, Name and BIObjectName | Return missing field | Validate unseeded editability and parent-scoped uniqueness; preserve existing identity | Label create/update |  |
| Held branches | Delete/clear, non-character storage, dependent/table/custom validation, parameter/SQL/Groovy/derived defaults, BI/service exposure, discriminator, EFF and storage changes | Return unsupported branch | Do not silently drop requested settings | Outside Supported branches |  |
| Controlled execution | Confirmed nonproduction target, active task-bound Run Book, positive task sequence and current owning immutable-package approval covering stated limitations | Stop before upload/import | Prepare otherwise valid preview first; use Data Loader approval once | Controlled import |  |
| Scope-verified FSM execution | Confirmed target, verified applicable current-state/protection and full accommodated affected-set evidence, active task-bound Run Book, positive sequence and current owning immutable-package approval | Stop this import before upload | Resolve the exact missing evidence through supported owners; production cannot use the nonproduction uncertainty exception | Normal FSM import, including production |  |
| Standalone API deployment | Exact application 10037 and supported code, independently verified configured state, effective privileges, reconciled prior operation and exact action-time environment/endpoint/payload approval | Stop this deployment | Use the common exact-target contract with current PJT_TASK target confirmation; record api_target_scope_source=current_request_confirmation. No new import ZIP, column allocation/value-set lookup or complete environment inventory required | API-only deployment |  |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Presence | Retain omitted, empty, whitespace-only and literal null distinctly. The controlled create sends explicit nonblank mandatory values and omits unused optional/audit columns. Updates omit unchanged columns; blank/clear and whitespace-only changes are unsupported. Sibling PFM guidance defines empty/quoted-empty as null and literal null-like text separately. This skill does not implement clearing or whitespace-only changes: reject them rather than borrowing unverified broader cell behavior. Downstream XSL strips whitespace-only XML text and maps explicit XML null to seed isNull; that is not proof of every upstream CSV-cell representation. Optional native omission defaults and advanced typed fields remain outside the selected profile. Verify each created row's actual values instead of claiming all upstream conversion/default behavior is source-complete. | All supplied fields |  |
| Global segment identities | Require nonblank SegmentCode of at most 30 characters, SegmentIdentifier of at most 30 ASCII letters/digits starting with a letter, and the exact registered ColumnName of at most 30 characters. SegmentCode cannot be Context Segment. Explicitly supply the API identifier on creation; do not depend on a generated identifier. | New global or ordinary character segment |  |
| Global display text | Require Name of at most 60 characters and Prompt and ShortPrompt of at most 80 each. Description is at most 240, TerminologyHelpText 80 and InFieldHelpText 160 when supplied. Reject excess length rather than truncate. ShortPrompt remains internal to the native mapping. | Character segment design |  |
| Segment dimensions | SequenceNumber is required and has model precision 3, scale 0; the FSCR positive sequence policy accepts 1 through 999. DisplayWidth is required by the native service view and accepts integers 1 through 999. DisplayHeight accepts 1 through 99 when applicable; omit it for the simple TEXT_BOX profile. Do not treat the model sequence default 999 as an available sequence. | Character segment design |  |
| Segment required values | Require explicit EnabledFlag, RequiredFlag, ReadOnlyFlag, BIEnabledFlag, DisplayType and resolved ValueSetCode in a creation design. An optional editable text field can use TEXT_BOX, Y/N/N/N and no default; these are design choices, not product defaults. | New global or ordinary character segment |  |
| Native controlled profile | Apply the Native CSV package contract and Supported branches for explicit nonblank context/character-segment/label create or update. Native acceptance and partial persistence require independent checks; a locally valid package is not a live result. | Native preparation |  |
| Flags and sequence | Flags must be reviewed Y/N choices; sequence must be a unique positive integer in the exact global or context scope, including disabled/proposed rows. Apply the precision bounds above and context/label bounds under Supported branches. | Segments and contexts |  |
| Display and default shape | Require DisplayType and ValueSetCode; no implicit defaults. Validate conditional dimensions, checkbox pairs, typed/default representations only under a qualified branch contract. | Segments |  |
| Deployment option | forceDeployment is the JSON string true or false; omitted becomes string false through the common DFF contract. Reject JSON booleans, null and blank. | Deployment handoff |  |
| Native audit fields | Do not send manual CreationDate, CreatedBy, LastUpdateDate, LastUpdatedBy or LastUpdateLogin. The downstream seed loader excludes ordinary history-column assignment and has special seed-origin handling; customer values must never impersonate reserved seed actors. Omit those columns in the controlled delta. | Populated native delta members |  |
| Native package schema | Apply Native CSV package contract, its exact member/header inventory and controlled field mapping. Use the separate Completed-export schema and relationships contract for original exports; minimal deltas intentionally omit unchanged columns. | Native preparation and completed-export inspection |  |

## Controlled branch validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Offline domain checks | Run scripts/validate_design.py on bound actual observations and the proposed batch. Require valid_for_local_preparation and no issues; retain false completeness/availability/execution flags. The helper does not authenticate evidence or replace Task Hook | Context, segment and label preparation |  |
| Context | Physical context capacity is 30 for these registrations despite model maximum 80; Name 80, identifier 30, Description 240, help 400. No reserved code, duplicate API/name or context key/identifier reassignment | Context create/update | find_pjt_task_dff_current_configuration |
| Character segment | Require explicit keys/identifier, registered character column, names/prompts, sequence/width, supported display, flags and compatible FORMAT/INDEPENDENT reference. Global collisions cover all contexts; ordinary columns may be reused in distinct contexts but never globals/discriminator/same-context rows | Global or context-sensitive segment | find_pjt_task_dff_current_configuration |
| Default and readonly | Only explicit nonblank CONSTANT character defaults; validate actual length/case/zero-fill and active independent membership as applicable. Required plus read-only needs a verified constant; required plus editable can rely on entry | Supported segment flags/defaults | find_pjt_task_dff_value_set |
| Displays | TEXT_AREA needs height 1 through 99. DROP_DOWN_LIST requires INDEPENDENT with complete child-value acquisition. TEXT_BOX accepts the supported compatible character sets. Width remains 1 through 999 | Supported segment display | find_pjt_task_dff_value_set |
| Labels | Code 30, Name 60, Description 240, BIObjectName 128; require parent-scoped Name/BIObjectName uniqueness. Preserve posted label identity and BIObjectName on updates; known seeded/protected labels are uneditable | Unseeded label create/update | find_pjt_task_dff_current_configuration |
| Update preservation | Match one exact key. Omit unchanged fields and reject key/identifier/column/value-set reassignment or explicit clears. Preserve all unrequested settings and other branches | All supported updates | find_pjt_task_dff_current_configuration |
| Native identity caveat | Native reserved-name/protection/conflict validation can still reject or adjust a locally valid row; no silent correction, retry or local-to-live success inference | Create/update |  |
| Read/status scope | Require target and selected DFF identity; skip segment/value-set/column requirements when no definition change is requested | Read/export/inspection/status |  |

## Supported branches

| Branch | Create | Update | Preserve / reject |
|---|---|---|---|
| Ordinary context | Explicit ContextCode, ContextIdentifier, Name and EnabledFlag; optional nonblank Description/InstructionHelpText | Name, description/help and EnabledFlag | Keep code/identifier stable. No reserved global/discriminator context, multirow/EFF flags, delete or discriminator redesign |
| Global character segment | Existing or proposed registered parent; explicit identity, identifier, eligible character column, value set, names/prompts, sequence, width, display and flags | Nonblank text, sequence, EnabledFlag, RequiredFlag, ReadOnlyFlag, supported display and constant-default fields | Preserve identity/identifier/column/value set. BI remains N. No clearing, type/storage reassignment or silent collision repair |
| Ordinary context character segment | Same segment fields, linked to one existing or proposed ordinary context | Same supported update fields in the exact context | No blank context interpreted as global. Preserve IndexedFlag, ShowValueDescription and other unrequested settings; no new search/multirow behavior |
| Unseeded segment label | Explicit SegmentLabelCode, Name and BIObjectName; optional nonblank Description | Name and Description | Preserve code and BIObjectName. Known seeded/protected labels cannot be edited. Creating a label does not enable reporting |

ContextCode must fit both its model maximum 80 and the registered context column
capacity (30 in the established PJT_TASK schema). ContextIdentifier is at most 30
ASCII alphanumeric characters starting with a letter; Name is at most 80,
Description 240 and InstructionHelpText 400. Context API identity is unique
ignoring case, including a context-code fallback for existing rows without an
identifier. Preserve an existing null API identifier on updates instead of
requiring new-row identity generation. Reject reserved branches and leading/trailing context-code spaces.
A context's protection and existing assignments remain authoritative. Context
creation alone does not make it selectable on a transaction page: retain the
actual selector/usage conditions and verify runtime visibility separately. This
profile does not redesign a hidden or incompatible discriminator.

Segment code, identifier and column names have maximum length 30; identifier
starts with an ASCII letter and contains letters/digits. Name is at most 60,
Prompt/ShortPrompt 80, Description 240, TerminologyHelpText 80 and InFieldHelpText
160. New rows explicitly supply these required naming fields. Sequence is a
positive integer through 999; width is 1 through 999; applicable height 1 through
99. The native segment views require width even when the entity declaration is
nullable. Do not depend on native omission/default generation.

Label code is at most 30, Name 60, BIObjectName 128 and Description 240. Name and
BIObjectName must be unique within the selected parent. Do not infer label
editability from shared template membership: seeded labels are omitted by CSV.

## Cross-record checks

Apply checks to the observed baseline plus the entire proposed batch, including
disabled rows, before materializing any delta. Resolve relationships independent
of input order. A new context and its first segments can be in the same package;
include that context before its ordinary segments in native hierarchy order.

Globals must avoid code/identifier/column collisions with every ordinary context
and the discriminator. Ordinary segments must avoid those global/discriminator
identities and conflicts within their own context. Compatible ordinary columns
and identifiers can be reused in distinct contexts; that does not make them
available to a global segment. Names, prompts, short prompts and sequences are
unique in their own segment context. Do not silently alter conflicting names,
identifiers, order or storage. Native validation may still reject reserved words
or adjust alternate keys; independent readback governs exact acceptance.

## Existing value sets and constant defaults

Use the common value-set owner for one exact existing, unsecured FORMAT or
INDEPENDENT definition with ValueDataType VARCHAR2, ValueSubtype TEXT and actual
positive MaximumLength within the selected registered column capacity. Resolve
UppercaseOnlyFlag, ZeroFillFlag, SecurityEnabledFlag and bounds explicitly.
Bounded definitions, dependent/subset/table/view-object validation and non-text
subtypes remain outside this execution profile. Do not create references here.

For INDEPENDENT, read all child values through the common owner's returned
resource identity/link, exhausting paging. Retain Value, EnabledFlag,
StartDateActive and EndDateActive. A failed/incomplete read blocks that segment;
it is not an empty value list. A constant default needs one exact enabled value
whose inclusive dates contain the explicitly recorded target business date.
Missing or ambiguous values, dates or target date block that default. The
numeric zero character string is a real value, never a missing default.

Supported defaults use DefaultType CONSTANT and nonblank character DefaultValue.
Check maximum length, uppercase and applicable zero-fill rules without changing
the requested value. Required plus read-only requires that verified constant;
required plus editable can rely on user entry. A default value without CONSTANT
is invalid. Updates that omit default columns preserve existing values; removing
an existing default would need a qualified clear operation and remains held.
PARAMETER, SQL, Groovy, derivation, range pairs and custom cross-field validators
need their own reference/execution evidence and are not enabled by these rules.

## Display and exposure

TEXT_BOX and TEXT_AREA use compatible FORMAT or INDEPENDENT sets. TEXT_AREA
requires explicit height. DROP_DOWN_LIST requires INDEPENDENT with completed
value acquisition. Existing supplied RequiredFlag, ReadOnlyFlag and EnabledFlag
are explicit Y/N choices, not fixed optional/editable defaults. Reject unsupported
checkbox/URL/rich-text/display conditions instead of silently resetting them.

New segments and behavioral changes retain BIEnabledFlag N. A text-only update
to an existing segment preserves advanced existing settings, including BI and
formula defaults, without claiming to requalify or enable them. Its validator
result explicitly limits the check to changed text, existing references and
collisions. Changing such behavior needs the applicable qualified profile. The label branch prepares
label metadata only. BI equalization, analytics extension, search, business-object
service exposure and their downstream jobs remain separately held until their
owners and target prerequisites are selected and verified. The lack of a numeric,
date or timestamp column family in these PJT_TASK registrations is a product storage
constraint, not permission to add one in a segment package.

## Native CSV package contract

The current exact-task template supplies thirteen CSV members and
ASM_SETUP_CSV_METADATA.xml. Bind current template and populated export receipts
to the confirmed environment/task/release and immutable hashes. Use the native
FSM + CSV channel through Data Loader; public pipe-delimited DFF bulk import is
a different channel and supplies no implicit native mapping or null semantics.

The table inventories full native export headers. A controlled delta selects
only applicable columns in their native order; it does not resend every full
export row or fill unused columns with blanks. Keep native member names and
parent-qualified spellings. Retain unused members as header-only current
native members and keep ASM metadata unchanged. Other shared/EFF members are
not permission to write those branches.

## Finished-package ancestry and template order

At PJT_TASK_DFF.DESIGN check the exact finished candidate before preview using
scripts/validate_design.py --native-zip and the bound blank template, independently
inspected populated baseline, environment and all three immutable SHA256 hashes
under SKILL.md. This is offline validation; no import/upload is selected.
For Task Hook evaluation, inspect the exact Core-prepared immutable ZIP and its
bound template/baseline; bind the evaluated results to finalData.archiveSha256.

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Required parent values | Require exactly one parent with keys and valid nonblank Name of at most 60 characters and Delimiter from -, ., pipe, :, +, *, ^, ~, ! or =. Both business values must equal the exact current baseline; no parent changes or padding with blank cells | Every included FND_APP_DESCRIPTIVE_FLEXFIELD.csv data row | find_pjt_task_dff_current_configuration |
| Native ancestors | Every supported child must match that parent by canonical decimal ApplicationId and exact code. Every ordinary segment additionally requires one matching ordinary-context data row in this ZIP. Reject missing, mismatched, duplicate and reserved ordinary-context keys. A parent in Fusion, baseline-only context or header-only CSV is insufficient | Populated supported members |  |
| Bound template order | Serialize each populated header as an order-preserving subset of its bound template CSV header; preserve full original headers on unused members. Compare mapped root and ordinary-context composite key order across parent/child/template. No dictionary/sort or ASM attribute-list order authority. A conflicting template holds preparation | Exact finished package before preview and same-package pre-import handoff |  |
| Ordering diagnostic | Return COLUMN_ORDER_MISMATCH with member/edge and expected versus observed header/key order, without row values. Retain failed package and template hashes; correct into a new immutable artifact, revalidate and obtain its applicable preview/approval | Header or mapped key order mismatch |  |
| Presence and scope | Require explicit `EnabledFlag` on new ordinary contexts and explicit `EnabledFlag`, `RequiredFlag`, `ReadOnlyFlag` and `BIEnabledFlag` on new global and context-sensitive segments. Classify rows using exact application, flexfield, member and native key in the bound baseline. On updates, omission preserves the stored flag. A present flag must be `Y` or `N` on every applicable row. If a column is needed for another row in the member, carry the verified baseline value for an unchanged flag. Reject blank flag cells, populated unsupported members, audit columns and wholly unused blank columns. Keep all branch and reference checks. | Native delta |  |
| Outcome | Fail through PJT_TASK_DFF.DESIGN unsupported to RETURN_ISSUES before a valid preview; success retains actual member row counts and candidate/template/baseline SHA256. Local success never sets submission_ready or configuration_submitted | Candidate preparation; read-only and API-only operations record Not Applicable |  |

Required ancestor business values take precedence over general omission guidance.
The costing fix observed blank parent values; it did not prove genuinely omitted
headers safe. PJT_TASK now requires verified unchanged values without claiming a past
PJT_TASK live failure or native acceptance from these checks.

| Member | Role | Observed native headers |
|---|---|---|
| FND_APP_DESCRIPTIVE_FLEXFIELD.csv | Parent | DescriptiveFlexfieldCode, ApplicationId, Name, Description, Delimiter, CreationDate, CreatedBy, LastUpdateDate, LastUpdatedBy, LastUpdateLogin |
| ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.csv | Ordinary contexts | FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode, FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId, ContextCode, ContextIdentifier, Name, Description, InstructionHelpText, EnabledFlag, MultirowFlag, AdvancedQueryFlag, TranslatableFlag, CreationDate, CreatedBy, LastUpdateDate, LastUpdatedBy, LastUpdateLogin |
| ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT_SEGMENT.csv | Context discriminator | FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode, FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId, ContextCode, SegmentCode, SegmentIdentifier, ColumnName, Name, Description, Prompt, ShortPrompt, TerminologyHelpText, InFieldHelpText, DisplayType, DisplayWidth, RequiredFlag, DefaultType, DefaultValue, DerivationValue, ReadOnlyFlag, BIEnabledFlag, BIEqualizationTag, CreationDate, CreatedBy, LastUpdateDate, LastUpdatedBy, LastUpdateLogin, ValueSetCode |
| ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_GLOBAL_SEGMENT.csv | Global segments | FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode, FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId, ContextCode, SegmentCode, SegmentIdentifier, ColumnName, Name, Description, Prompt, ShortPrompt, TerminologyHelpText, InFieldHelpText, SequenceNumber, EnabledFlag, DisplayType, DisplayWidth, DisplayHeight, CheckboxCheckedValue, CheckboxUncheckedValue, RequiredFlag, RangeType, DefaultType, DefaultValue, DefaultValueNumber, DefaultValueDate, DefaultValueTimestamp, DerivationValue, ReadOnlyFlag, BIEnabledFlag, BIEqualizationTag, CreationDate, CreatedBy, LastUpdateDate, LastUpdatedBy, LastUpdateLogin, ValueSetCode, UomClassCode |
| ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_GLOBAL_SEGMENT_VALIDATOR.csv | Additional branch; held | FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode, FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId, ContextCode, ValidatorCode, ValidatorExpression, ErrorMessage, Description, CreatedBy, CreationDate, LastUpdateDate, LastUpdateLogin, LastUpdatedBy |
| ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_SEGMENT_LABEL.csv | Unseeded label create/update; see design profiles | FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode, FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId, SegmentLabelCode, Name, Description, BIObjectName, CreationDate, CreatedBy, LastUpdateDate, LastUpdatedBy, LastUpdateLogin |
| ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_USAGE.csv | Additional branch; held | FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode, FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId, FlexfieldUsageCode |
| ORA_APPLICATION_DESCRIPTIVE_FLEXFIELD_CONTEXT_VALIDATOR.csv | Additional branch; held | FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode, FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId, ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.ContextCode, ValidatorCode, ValidatorExpression, ErrorMessage, Description, CreatedBy, CreationDate, LastUpdateDate, LastUpdateLogin, LastUpdatedBy |
| ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT_CATEGORY.csv | Additional branch; held | FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode, FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId, ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.ContextCode, CategoryCode, CreationDate, CreatedBy, LastUpdateDate, LastUpdatedBy, LastUpdateLogin |
| ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT_USAGE.csv | Additional branch; held | FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode, FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId, ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.ContextCode, FlexfieldUsageCode, ViewPrivilegeName, EditPrivilegeName, CreationDate, CreatedBy, LastUpdateDate, LastUpdatedBy, LastUpdateLogin |
| ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_PAGE.csv | Additional branch; held | FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode, FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId, ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_USAGE.FlexfieldUsageCode, CategoryCode, PageCode, ProtectedFlag, SequenceNumber, Name, Description, InstructionHelpText, CreationDate, CreatedBy, LastUpdateDate, LastUpdatedBy, LastUpdateLogin |
| ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_SEGMENT.csv | Context-sensitive segments | FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode, FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId, ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.ContextCode, SegmentCode, SegmentIdentifier, ColumnName, Name, Description, Prompt, ShortPrompt, TerminologyHelpText, InFieldHelpText, SequenceNumber, EnabledFlag, DisplayType, DisplayWidth, DisplayHeight, CheckboxCheckedValue, CheckboxUncheckedValue, RequiredFlag, RangeType, DefaultType, DefaultValue, DefaultValueNumber, DefaultValueDate, DefaultValueTimestamp, DerivationValue, ReadOnlyFlag, BIEnabledFlag, BIEqualizationTag, IndexedFlag, MultirowUniqueKeyFlag, ShowValueDescription, CreationDate, CreatedBy, LastUpdateDate, LastUpdatedBy, LastUpdateLogin, ValueSetCode, UomClassCode |
| ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_PAGE_TASK_FLOW.csv | Additional branch; held | FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode, FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId, ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_USAGE.FlexfieldUsageCode, ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_PAGE.CategoryCode, ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_PAGE.PageCode, ContextCode, ContextCategoryCode, SequenceNumber, CreationDate, CreatedBy, LastUpdateDate, LastUpdatedBy, LastUpdateLogin |

### Keys and controlled field mapping

Parent identity is ApplicationId plus DescriptiveFlexfieldCode. Every child
uses the FND_APP_DESCRIPTIVE_FLEXFIELD prefix for both parent keys. Globals use
unqualified ContextCode equal to Global Data Elements, plus exact SegmentCode.
Ordinary context-sensitive rows use their separate parent-qualified context;
the ordinary context/segment branch follows Supported branches; the discriminator remains preserved.

| Native member | Controlled delta |
|---|---|
| FND_APP_DESCRIPTIVE_FLEXFIELD.csv | One existing selected parent with its exact ApplicationId and DescriptiveFlexfieldCode; omit unrelated parent attributes |
| ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_GLOBAL_SEGMENT.csv | New global: parent keys, ContextCode, SegmentCode, SegmentIdentifier, ColumnName, Name, Prompt, ShortPrompt, SequenceNumber, EnabledFlag, DisplayType, DisplayWidth, RequiredFlag, ReadOnlyFlag, BIEnabledFlag and ValueSetCode; requested nonblank Description/help, applicable DisplayHeight and explicit CONSTANT DefaultType/DefaultValue |
| Global/ordinary member, supported update | Exact branch keys and requested nonblank supported text, sequence, display, flags or CONSTANT fields; no key/identifier/column/value-set reassignment. See Supported branches for conditional checks |
| ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.csv | Context create: parent keys, ContextCode, ContextIdentifier, Name, EnabledFlag and requested nonblank description/help. Existing-context linkage/update includes exact parent/context key and only intended fields |
| ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_SEGMENT.csv | Ordinary segment: parent keys plus ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.ContextCode, and the same supported segment fields as globals |
| ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_SEGMENT_LABEL.csv | Parent keys, SegmentLabelCode, Name and BIObjectName for create; only Name/Description deltas on update |
| Other native members | Header-only unless the selected supported branch explicitly needs its rows; preserve discriminator, validators, usages and unrelated business state |
| ASM_SETUP_CSV_METADATA.xml | Original current exact-task template metadata; preserve task ownership and original bytes |

Use UTF-8 comma-separated CSV with standard double-quote escaping and doubled
embedded quotes. Header names are exact and unique; every row has matching
width. Supply all keys, no invented DataType/Language or environment-specific
ValueSetId field. The existing ValueSetCode resolves through its owner.

For an optional editable text-field create, explicitly set TEXT_BOX and
enabled/required/read-only/BI to Y/N/N/N, with valid width, sequence and
identifier. These are design choices, not importer defaults. Omit default
columns when no default is requested; supported constant-default designs supply
DefaultType/DefaultValue under Supported branches. Omit derivation, range,
checkbox, UOM and unused optional columns; preserve unrequested ordinary-segment
flags. Native DisplayWidth is nonnull and must be supplied for creation.

## Logical design validator input

scripts/validate_design.py reads a JSON observation/proposal object and returns
machine-readable checks and minimal logical deltas. It performs no network,
imports, approval handling or file writes. Use it after the owning workflow has
bound actual registration/export/reference observations to target/release/time,
request/process and hashes. It cannot authenticate an input JSON assertion or
turn partial discovery into a complete reader.

```sh
python3 pillars/erp/project-execution-management/project-execution/manage-project-task-descriptive-flexfields/scripts/validate_design.py --project-id <active-project-id> --input project/<active-project-id>/artifacts/<design.json>
```

The input contains:

- application_id and flexfield_code for the selected supported parent.
- registration: the same identity, seeded_parent_protected_flag,
  registered_segment_columns with column_name/usage/data_type/length, and
  context_storage with data_type/length, from the versioned evidence.
- baseline: the same identity and actual contexts, global_segments,
  context_segments, labels and discriminator arrays. Use the inspector's
  selected_rows for these arrays. Ordinary native context keys are normalized
  only after their exact parent-qualified join has passed inspection.
- value_sets: complete actual root definitions indexed by exact ValueSetCode;
  no ValueSetId is required. Follow find_pjt_task_dff_value_set for acquisition and
  required compatibility metadata, including explicit nullable bound fields.
  INDEPENDENT records additionally carry every acquired Value, EnabledFlag,
  StartDateActive and EndDateActive and values_has_more false after paging is
  exhausted; no numeric child ID is required. This represents acquisition
  output, not a caller override of completeness. The local validator accepts
  flattened observations, not REST envelopes: root paging, returned-link
  ownership and target provenance must pass the owning lookup before this call.
- as_of: explicitly evidenced target business date in YYYY-MM-DD for validating
  independent constants; never silently substitute the agent's local date.
- changes: 1 through 100 objects with kind (context, global_segment,
  context_segment or label), operation (create/update), exact code, context_code
  for ordinary segments, and fields using the supported native attribute names.

A valid result is valid_for_local_preparation. Failure returns issues and no
partial delta. Completeness/availability/deployment and execution flags remain
false. Persist the result privately; it contains supplied business rows. In a
Task Hook evaluation, validate the exact Core-prepared ZIP and bound immutable
template/baseline before preview. Do not reevaluate original sources after
approval. The owning Task Hook and native package checks still apply.

Map logical deltas to native members: context to
ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.csv; global to
ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_GLOBAL_SEGMENT.csv; ordinary segment to
ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_SEGMENT.csv; label to
ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_SEGMENT_LABEL.csv. Repeat exact parent keys.
For ordinary segments, serialize ContextCode under the native
ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.ContextCode header. Include a linkage
row for an existing context without resending unrelated fields. Omit unused
optional/audit columns; do not emit normalized helper-only fields as CSV headers.

## Completed-export schema and relationships

Inspect a populated export against a separate immutable, completed exact-task
blank template from the same environment and release. Supply both ZIP hashes.
The inspector requires matching ordered headers for every member, including
header-only members, before reading current state. It rejects missing business
columns and schema drift; an import delta intentionally has different headers
and must use the final-package check instead.

All exported parents and branches receive key/duplicate and parent checks.
Context validators, context categories/usages and ordinary segments must link
to exported ordinary contexts. Context usages and pages must link to usages.
Page task flows must link to both the exact usage/category/page and the exact
context/category association. Global validators use the reserved global branch.
Shared EFF-shaped members are inspected for preservation, not enabled for writes.
References to entities not represented by these native members are not certified.

## Explicit project authority for every validator mode

Both --input and --native-zip require --project-id from the active owning workflow.
Never infer project authority from the input path or JSON content. Every input
must be inside that selected initialized project's exports/artifacts subtree;
external files, other projects, state/private subtrees, traversal and links are
blocked before any design evidence is read or domain validation is entered.
The helper uses bounded non-following snapshots after project authorization.
