# REST Metadata to FSM Candidate ZIP

For GUIDE targets, apply [GUIDE property selection](guide-property-selection.md):
G template inventory plus matching selected Person P/B settings, not the generic
M/B merge. The shared selector drives workbook and FSM preparation. The source
rules below for generic model M/B responses apply to non-GUIDE model types.

> For FSM imports, [existing-record policy](fsm-existing-record-policy.md) governs duplicate-only checks and reporting: no duplicate-check exports, REST failures are advisory, and users may continue with existing records or optionally remove them. Older duplicate-only blocking rules in this resource are superseded; required payload/provider checks and non-FSM contracts still apply.


Use this workflow only after the business proposal has been reviewed and the
requested profile type, content-section template, name, description, flags,
property presentation, and (for Person only) subscriber choices are known. It prepares a new,
review-only `HRT_MANAGE_PROFILE_TYPES` candidate ZIP; it does not submit an
import or change Fusion.

## Discovery Ownership and Readiness

The orchestrating skill collects the builder's technical inputs; the local
builder intentionally does not fetch them. An accepted workbook supplies
business choices, not field identities or permission to bypass discovery.

Track each dependency independently as `not_checked`, `resolved`,
`approval_required`, or `blocked`, with its source/check, evidence date,
unresolved fields, and next action. `not_checked` is work for the skill, not
evidence of a provider failure. Historical failures retain their dates and
must not be described as fresh results. Continue independent permitted checks
when one dependency is blocked.

- **Properties:** resolve the exact template and obtain the supported complete
  property metadata before mapping intake labels to field/column identities.
  If a UI-derived logical path lacks a verified stable provider contract,
  investigate that contract through authoritative documentation/source evidence;
  do not ask the user to identify a REST endpoint or supply raw metadata. A
  provider gap still blocks packaging and does not authorize guessed endpoints,
  opaque UI routes, browser fallback, or invented field mappings.
- **Native archive:** inspect and validate existing same-task template evidence
  first. If none is reusable, prepare the exact template-only export request
  and ask for its required approval in business language under
  [Ask only when required](business-intent-contract.md#ask-only-when-required);
  do not show hashes or export mechanics, or merely ask the user to attach a ZIP.
  An empty-template export supplies structure, not properties or owner values.
- **Owning profile:** resolve the existing seeded profile through its supported
  provider and applicable verified references. "Owner" means the owning profile
  row, not a person whom the user must nominate. Preserve known values and report
  only specific unresolved fields. Follow [Owner attribute resolution](owner-metadata-intake.md)
  for GET mappings, approved answers, documented defaults and optional blanks.
  A failed identity lookup remains a provider blocker; an unexposed preparation
  field is resolved by that contract, not a mandatory owner-data export. Never
  copy values from another environment. For an already supplied native reference,
  [Seeded Owner Export Coverage](seeded-owner-export-coverage.md) explains why
  omission does not prove a missing owner or justify repeating the export.
- **Person subscribers and duplicates:** collect the creation workflow's
  required evidence independently. Skip subscriber discovery for all model
  profiles. A section-not-found diagnostic does not prove that a requested Person
  subscriber was checked or that creation preflight is complete.

Before handing control back, state which checks actually ran and the narrow
remaining access, provider, business-choice, or approval issue. Do not turn
unchecked technical inputs into a user-facing shopping list. These discovery
responsibilities do not relax package validation, project/environment binding,
immutable preview, or executor approval.

## Source Contract

Obtain every Fusion response with GET through
`core.fusion-api.rest-api-client`. Use the stable logical resource paths below,
not a browser-captured `/rest/rv:<opaque-value>/...` URL. Never copy request
headers, bearer tokens, cookies, or session values into input files.

For an applicable LOV attribute, item-value-set or rating-model reference, use
the allowlisted path/query plan and provider-confirmation gates in
[Section LOV Catalogs](section-lov-catalogs.md). These are optional scoped
reference reads, not a reason to fetch every catalog. The local planner grants
no execution authority. At this workflow's GET step, the reusable
`acquire_profile_section_lovs.py` helper can acquire complete scoped evidence
through Core. Verified Person catalog assignments use `value_set_id` and rating
model assignments use `rating_model_id`; both map to native `ValueSetName` and
must be validated against the retained same-environment catalogs.
Catalog TemplateId must be independently resolved; never substitute the
template SectionId or copy an example ID. The supplied restricted Person-interest
lookup keeps its exact filter and does not represent all interest levels.

For every exact `InputType=VALUESET` property, acquire the generic
`valueset_field_types` catalog through the same declared Core GET step. Use
FSCM `/commonLookupsLOV`, projection `Meaning,LookupCode,LookupType`,
`finder=LookupTypeFinder;LookupType=ORA_HRT_TMPL_PROP_FIELD_TYPE`,
`orderBy=Meaning`, `onlyData=true`, and one decoded
`q=LookupCode IN ('VALUESET','TEXT')`.
Validate the returned lookup type and unique `LookupCode` values `VALUESET` and
`TEXT`; use each returned `Meaning [LookupCode]` for the Field Type dropdown in
Properties column B. Prefill by code `VALUESET`, never by response order.
Blank or unchanged selection preserves the native source settings; an explicit
Text selection emits `field_type=TEXT` for the verified `InputFieldTypeCode`
pair mapping, without adding a native CSV column. Do not route this lookup
through general `property_lookups` or add a VALUESET-only predicate.
Exact saved evidence from the former
`LookupCode IN ('VALUESET','TEXT') AND LookupCode = 'VALUESET'` plan remains
readable with its original VALUESET-only choice. This compatibility never adds
Text to old evidence; fresh acquisition uses the current two-code query.

Item-catalog assignment is separate: every eligible Person property with
exact `InputType=VALUESET`, source P/B and null/empty `SourceCode` uses the
selected template's registered catalog context. Preserve the known
`EDUCATIONAL_ESTABLISHMENT_ID / ITEM_NUMBER_9 / B` cross-template mapping to
`EDUCATIONAL_ESTABLISHMENT`. Resolve TemplateId from that registry and bind
returned `ContentItemValueSetId` values to `ValueSetName` through version-5
Properties G (**Value Set Name**) and `value_set_id`; keep `DefaultValue`
independent. Existing versions 2, 3 and 4 retain their separate Catalog Settings
input. The registered TemplateId is resolved per applicable property, including
the establishment override; never hardcode a requested template's example ID.
Model inheritance
remains unchanged. Acquire fresh evidence per generation, retaining only
resource paths and query definitions in the skill. Existing metadata bundles
without `valueset_field_types` retain their original layout and read-back
behavior; this dynamic control requires no workbook-version change.

| Evidence | Logical GET | Required result |
| --- | --- | --- |
| Template catalog | `profileTypeSectionsLOV` with `finder=findTemplateSections` | Fully paginated rows including exact `Name`, `SectionId`, `ContentTypeId`, `ProfileTypeId`, and `TemplateFlag` |
| Person/template properties | `talentProfileTypes/5/child/contentSections/{TemplateSectionId}/child/properties` | For a Person target, a fully paginated response filtered to `SourceProfileTypeCode IN ('P','B')`, plus the documented column and field exclusions |
| Person target sections | `profileTypeSectionsLOV` with `finder=findByProfileTypeId;ProfileTypeId=1` | Complete same-target collection containing ProfileTypeId, SectionContext, Name and ContentTypeId; primary Person duplicate evidence, not a fallback after a child-resource failure |
| Non-Person target sections | Runtime-confirmed `talentProfileTypes/{TargetProfileTypeId}/child/contentSections` | Fully paginated created sections including parent linkage used for duplicate checks; the section LOV alone does not prove model-parent uniqueness |
| Existing profile type | `talentProfileTypes/{TargetProfileTypeId}` or one exact row from its complete collection GET | Exact existing ID/code and available native attributes; map Status to ProfileStatusCode and AutoCreatePersonProfileFlag to AutoCreateFlag. Resolve unavailable preparation values through approved answers and explicit skill defaults, not a populated ZIP |
| Person parents | `talentProfileTypes/1/child/contentSections` with `finder=findParentSections;ModelProfileTypeId={TargetProfileTypeId}`, or the runtime-confirmed equivalent | Required for every non-Person target; rows must expose `SectionId`, `SectionContext`, `ContentTypeId`, and `ActiveFlag` |
| Selected Person base properties | `talentProfileTypes/1/child/contentSections/{PersonSectionId}/child/properties` | Required for every non-Person target; fully paginated rows filtered to `SourceProfileTypeCode IN ('B') and SourceCode is null` |
| Model-only template properties | `talentProfileTypes/5/child/contentSections/{TemplateSectionId}/child/properties` | Required for every non-Person target; fully paginated rows filtered to `SourceProfileTypeCode IN ('M')` |
| Person subscriber catalog | `talentProfileSectionSubscribersLOV` through `resolve_profile_type_reference` | Person only: before an unanswered selection, fully paginate the existing eligible-subscriber predicate and show all available choices; preserve an already approved subset or explicit none. Each selected description/code must resolve to one row with `SourceCode` and `SourceId`. Use the selected template's exact `ContentTypeId` for the relationship; if the LOV exposes a content type, it must match. Skip this lookup for every model profile |

For a Person candidate, pass the complete raw section LOV collection as
`--target-sections-response`. Aggregate every page from offset zero into one
`items` array with `hasMore=false` (and offset zero if retained), preserving
each row's exact profile ID, context, name and content type. Do not pass a
sanitized inventory, a prose preflight summary, a last page alone or a bare
array. The builder rejects missing identities and foreign profile IDs. No
Person `contentSections` child GET, active-state field or model-parent linkage
is needed for this duplicate check. This does not provide property, owner or
subscriber-assignment evidence.

The `talentProfileTypes` child paths above describe the observed logical UI
resources, not proof that a public REST URL exists on every target. Before
using one, require an independently confirmed stable GET contract, resource
keys and required privileges for the target. Do not mechanically prepend a
public REST prefix to a UI path or try alternate prefixes after a 404. Record
the failed stage separately and request provider investigation; the package
builder cannot fetch or invent missing metadata. A successful parent collection
or template LOV does not prove its properties child is available.

### Canonical child links and complete property projection

Resolve child resource keys from the target response, not from numeric IDs
alone. A runtime-verified Profile Types contract uses
`REST-Framework-Version: 9`. With that contract confirmed, GET the selected
profile without `onlyData=true`, verify its ID/code, and follow its returned
`contentSections` child link. Select exactly the template section resolved by
the LOV, verify its section and content-type identities, and follow that row's
returned `properties` child link. Framework 9 returns these under
`@context.links`; preserve canonical composite keys and their URL encoding.
Check each link against the configured HTTPS Fusion origin (including the
equivalence of explicit port 443), expected resource and verified parent before
passing it to the core REST client. Never copy a tenant key from an example,
construct one from an enterprise ID, or follow a foreign-origin link.

Numeric profile IDs alone may not describe canonical child keys. This is not
a universal release guarantee: verify the target's published contract and
returned links each time, and retain target-specific evidence only in the
selected project workspace.

The default property projection can omit builder-required fields even when
the GET succeeds. Request the contract-verified fields explicitly and paginate
the filtered collection completely:

```text
DefaultValue,DisplayModeCode,DisplayModeMeaning,FieldName,InputFieldTypeMeaning,InputType,Label,SectionPropertyId,SourceProfileTypeCode,SourceProfileTypeMeaning,ValueSetName,DisplayOrder,DefaultListValue,ValueSetDisplayName,AttributeLabelKey,SearchFlag,ColumnName,SourceCode,AttributeDisplayLabel,CustomLabel
```

Validate the returned fields rather than treating HTTP 200 as complete metadata.
Do not apply projection recovery to absent owner attributes: inspect the owner
resource schema first. If native owner values are not exposed there, use
`resolve_profile_type_owner.py` and [Owner attribute resolution](owner-metadata-intake.md)
for supported mappings, approved answers, explicit defaults and optional blanks.
Do not fabricate projections or require a current-data export to fill those gaps.

The properties request observed in the Profile Types UI applies a reusable
Person filter:

```text
SourceProfileTypeCode IN ('P','B')
AND ColumnName NOT IN ('COUNTRY_ID','STATE_PROVINCE_ID')
AND FieldName NOT IN ('NEXT_MOVE_LOCATION2')
```

The template is selected by the path's `TemplateSectionId`, not by the `q`
value. For a non-Person target, do not reuse one broad template response for
both property classes. First resolve the exact active Person section. Read its
`B` properties with `SourceCode is null`, then read the template section's `M`
properties. The builder validates both responses independently, merges their
rows, and preserves each property's `FieldName`, `ColumnName`,
`SourceProfileTypeCode`, `SourceCode`, input type, label, display mode, display
order, label key, and value-set identity. Subscriber-scoped Person rows are not
eligible for this merge.

For every supported model profile type, these resolved property rows supply the
field presentation returned for its selected section template. Job is one model
profile type, not a separate template category; do not reuse its field list for
other model types. Person retains its separate property-source and intake flow.
Without an explicit user override, preserve their Summary/Detail/Hidden display,
labels and order automatically. Show the resulting visible field list as
information and continue without a redundant field-choice or field-list approval
question. Only genuinely unresolved supported choices use the
[targeted field clarification rule](business-intent-contract.md#targeted-field-clarification).
Do not unhide every available field or synthesize `property_overrides` to repeat
defaults. Keep explicitly requested overrides; missing, ambiguous or unsupported
metadata still blocks preparation. The final immutable import approval remains
separate and required.

Apply the pairing rule to any exact source `InputType=VALUESET` primary with
a proven blank-input companion, regardless of field name or name prefix.
Do not restrict it to `CONTENT_ITEM_ID`, `NAME`, `*_NAME`, or a template-specific
field list.
Preserve both native rows: a visible catalog field and hidden alternative do
not have to share visibility. Accept that combination only with one exact
partner and matching source identity, placement and label-key evidence; retain
the existing supported equal-visibility pairing. Without an explicit supported
Text selection, do not fill the blank input type, unhide the alternative or ask
the user to choose a mode already resolved by the metadata. Other
blank/unsupported input types, mismatched or ambiguous pairs remain technical
blockers. Field Type selection configures a new section through the verified
construction contract; it is not permission to change the leading mode after
section creation.

Version-4 and version-5 workbook presentation consolidates a proven pair into one leading
logical property row. It requires unique editable field/column identities and
matching `SourceProfileTypeCode`, `SourceCode`, `ContextName`, `DisplayOrder` and
`AttributeLabelKey`, with nonblank order and label-key evidence. Do not deduplicate
by label alone: require exactly one primary and one companion in that relationship.
Distinct properties remain separate, even when their labels match; an unpaired
VALUESET property keeps its own row. Do not remove either proven pair member
from resolved metadata or the native CSV.
Property Reference retains both identities and native settings, linking the
read-only companion to the primary's visible row. While retaining the source
Field Type, an explicit logical Display
edit is mirrored only when both source rows originally shared the same visible
flag (`S`, `D` or `B`); a hidden companion stays hidden, including `N/N` pairs.
Requiredness, custom label, default and catalog edits target only the primary;
retain the companion's values. Presentation consolidation never changes an
input type by itself; an explicit `field_type=TEXT` selection uses the separately
validated native pair mapping. Legacy versions 2, 3 and 4 keep their original
layouts and read-back mapping.
Retain the builder's existing canonical type parsing for source preservation:
case-normalized `InputType` or a supported `InputFieldTypeCode` /
`InputFieldTypeMeaning` fallback can establish a VALUESET primary in retained
metadata. Catalog acquisition still requires exact raw `InputType=VALUESET`
and the current two-code Field Type filter; canonical type parsing does not
broaden that query.

### Explicit Text construction

For a new Person section, `property_overrides` may include `field_type` with
exact value `VALUESET` or `TEXT`, targeting the exact `field_name` and
`column_name`. The source must have raw `InputType=VALUESET`, source P/B and
null/empty `SourceCode`. An unchanged `VALUESET` selection retains the native
source. `TEXT` requires the same unique proven blank-input companion described
above; never infer it from a field name or label.

The verified native Text representation preserves both rows. Set the catalog
primary's `InputFieldTypeCode` to blank and clear its `ValueSetName` and
`ContentValueSetCode`; set the companion's `InputFieldTypeCode=TEXT`. The text
companion receives the logical primary's Display, including an explicit display
edit. Copy known primary `RequiredFlag` and a present `CustomLabel` before
explicit edits. Missing/null/empty requiredness preserves the companion's
returned value; explicit false remains false. A present blank/null custom label
retains the logical blank, while an absent key preserves the companion's label.
Explicit `required`, `custom_label` and `default_value` edits target the
text companion. Retain its returned default when no explicit default edit was
supplied. Do not convert an existing catalog ID into text: any nonblank source
primary `DefaultValue` or `DefaultListValue` blocks with
`catalog_or_metadata_mismatch` until that conversion has a supported contract.

An explicit `field_type=TEXT` and `value_set_id` on the same property are an
`input_validation` conflict. A missing or ambiguous companion is an
assistant-owned metadata gap, not a request for the PM to invent technical
mapping; preserve the selected Text choice and completed answers while resolving
it. Model profiles cannot use `field_type` overrides. Preserve native reverse
TEXT/blank pairs unchanged when inherited from the active Person section.
This contract applies generically to eligible VALUESET properties, without a
template-name or field-name allowlist.

### Version-5 Value Set Name selection

Populate the item-catalog dropdown in Properties G before presenting the
workbook. Prefill a verified existing assignment by ID. If source `ValueSetName`
is blank and exactly one scoped choice exists, prefill the sole choice as a
proposal; leave multiple choices unselected. Never replace an unmatched existing
assignment. Retaining a sole proposal with effective Field Type VALUESET emits
its `ContentItemValueSetId` through `value_set_id`; clearing G retains the source,
including a blank source. Review the proposal with the other workbook answers
before package preparation.

With Text selected, read-back ignores an unchanged G prefill, whether a proposed
catalog or an existing assignment that native Text construction clears. A
changed nonblank G selection is an explicit catalog/Text conflict; clearing G
with Text is valid. Version-5 Catalog Settings retains non-item controls such
as rating models and never duplicates an item-catalog input. Missing, failed or
complete-empty catalog responses retain their existing unavailable/no-choice
behavior; no choice is fabricated or copied from another template.

The created-Person-sections collection may include both active and inactive
rows because its observed query does not explicitly filter `ActiveFlag`. The
builder always rejects an inactive Person parent. It also rejects a target
when the same Person `SectionId` or `SectionContext` is already represented in
that target profile type. This preserves the per-profile-type uniqueness rule:
one Job section, one Position section, and so on for the same Person section.

## Native Package Contract

Report template-properties capability, native empty archive, and owner metadata
as independent readiness checks. If several are missing, give the recovery for
each; do not claim that a template-only export supplies properties or owner
values. Offer the separately approved template-only acquisition below when no
reusable empty template exists; package approval does not authorize an export.
Do not require a current-data export for owner resolution.

REST metadata does not replace the native FSM archive contract. Before making a
live call, inspect the selected project's Profile Types export folder for an
existing native `HRT_MANAGE_PROFILE_TYPES` template/spec ZIP. It is reusable
only when ZIP integrity passes, exactly one `ASM_SETUP_CSV_METADATA.xml` marker
identifies `HRT_MANAGE_PROFILE_TYPES`, all required CSV members are present,
and every CSV contains a header with zero data rows. Record the archive's
SHA-256. If more than one valid candidate exists, select the newest archive
from the same environment only when its provenance is unambiguous; otherwise
stop for review.

When no valid reusable archive exists, route through
`shared.setup-export.task-level-export` in `--template-only` mode. Explain that
the blank Profile Types template from the selected environment is needed for
the requested workbook, then obtain the required explicit approval immediately
before creating the Fusion export process. Keep codes, paths, fingerprints and
the exact request binding internal. Do not use a current-data export as the structural
source and do not create another template export when a valid reusable archive
already exists.

Supply the validated empty native template/spec ZIP to the builder. It uses it
only for:

- the exact CSV headers;
- the complete native member inventory; and
- the unchanged `ASM_SETUP_CSV_METADATA.xml` bytes.

Resolve the selected seeded profile type from the declared GET's exact ID/code
and available values; pass the actual evidence as `--profile-types-response`.
Follow [Owner attribute resolution](owner-metadata-intake.md). Use
`--owner-values-json` for already approved answers, such as the owner's DateFrom.
The shared resolver builds exactly one `HRT_PROFILE_TYPES_B.csv` row with
field-level provenance, the configured seeded-name Description default when
missing/blank, the PidApprovalFlag=Y default when absent, and optional blank
DateTo/ModuleId when unavailable. Preserve nonblank observed or approved names;
never substitute the section description or Summary. A populated native
reference is not required. Follow the
[owning-profile parent serialization gate](fsm-profile-types-package.md#owning-profile-parent-serialization-gate)
for exact identity, headers, environment and source provenance. Unresolved
preparation values produce descriptive questions and `import_ready=false`.
Do not request unsupported projections, fabricate owner values, or create a
current-data export automatically.

Both an empty native template and a valid current-data export with zero rows
are legitimate archive outcomes. Row coverage is independent of owner existence
and process success. If extraction returns `owner_not_exported`, keep the
native template and other resolved metadata, mark only owner-reference readiness
unavailable, and continue normal GET-based owner resolution with approved answers
and documented defaults. Do not retry the same export or infer blank owner
values from missing export rows. DateTo and ModuleId may remain blank only under
the documented optional-field policy. A key-only owner row is not a substitute
for the required owner serialization and import-readiness gates.

The builder preserves all native template members, replaces only the task CSVs
that receive approved candidate rows, and never copies unrelated reference
configuration into the candidate. It refuses malformed or nonempty template ZIPs, unsafe
members, incomplete REST pagination, ambiguous matches, missing profile
parents, unsupported property types, duplicate sections, inactive Person
parents, missing subscriber dependencies, and output overwrite.

For non-Person output, CSV parent linkage uses portable business keys:

```text
ParentSectionProfileTypeCode = PERSON
ParentSectionContextName = resolved content-type context
ParentSectionSectionContext = exact active Person SectionContext
ParentSectionId = empty
ParentSectionContentTypeId = empty
TemplateBasedSectionFlag = Y
```

`AttributeLabelKey` is preserved when Fusion returns it. A null value remains
blank; the builder never fabricates a resource key from the visible label.

## Request JSON

Required fields:

```json
{
  "target_profile_type_id": 1,
  "target_profile_type_code": "PERSON",
  "template_name": "Honor",
  "section_name": "FSCR Honor",
  "description": "Captures honors and awards relevant to field service technicians.",
  "active": true,
  "subscribers": []
}
```

Optional fields include `content_type_id`, `content_type_context_name`,
`approval_required`, `default_section`, `section_item_required`,
`display_order`, `section_layout`, `linkedin_enabled`,
`skill_recommend_enabled`, `property_overrides`, `subscriber_sync`, `translations`,
and `source_language`.

This is a new-creation contract. `operation` defaults to `create`; explicit
migration/update uses the supplied native-archive workflow instead of this
builder. Do not include `section_context`, even blank or copied from a prior
preparation result. After resolving the template/content context, the builder
derives `<content-context>_<numeric-suffix>` from a versioned SHA-256 identity
of target profile code/ID, content context/ID and section name (the first 128
digest bits rendered as decimal). The suffix is not a database SectionId.
Mutable settings do not change that identity. The same value is written into
all section/DFF/security/child keys and returned in the preparation result;
retain that result and reuse the approved ZIP for retries. A known matching
generated key blocks creation rather than silently updating an existing row.
Name/template/parent duplicate findings otherwise retain their advisory policy.
Live target acceptance and readback are still required; local preparation is
not proof of a successful import or exact UI-generated SectionId semantics.

For Person, the example's `subscribers: []` is valid only after the user explicitly chooses
no assignments; it is not a default. Follow
[Subscriber Selection](subscriber-selection.md) to list and explain the current
eligible choices before asking. Nonempty `subscribers` contains the approved
names/codes. Omission is allowed only for a pending draft: it adds a blocker and
keeps `import_ready=false`; `--require-import-ready` stops before output. An
already answered selection is reused, not requested again. Do not populate
every catalog row merely because it was returned.

Model profiles do not support subscribers. Omitted `subscribers` or `[]` is
automatically `not_applicable`, needs no catalog or user decision, and emits no
subscriber rows. Reject nonempty subscribers and any explicit `subscriber_sync`,
including `false`. Do not inherit Person subscriptions or ask whether to include
none. Native subscriber members stay header-only.

For Person only, `subscriber_sync` accepts a JSON boolean and requires explicitly selected
`subscribers`. `false` writes `SyncSectionPropFlag=N` in every selected
section-to-subscriber relationship; `true` writes `Y`. Omission leaves the
native cell blank and does not mean No. Null, strings and numbers are invalid.
The native header must expose `SyncSectionPropFlag`; otherwise preparation
blocks. This flag is section-specific, not global Job-to-Position sync.
If the user requests different values for different subscribers, explain that
the current builder supports one shared choice and obtain a reviewed choice
or stop; never collapse mixed choices silently.

The existing owner's ID/code must resolve exactly once; missing, conflicting
or ambiguous identity blocks preparation. Keep owner answers separate from
section-request fields; do not copy the section description into owner Description.
Preserve supported observed GET values, reuse approved owner answers and label
defaults/overrides and unknown saved state in preview. Do not claim all owner
settings are unchanged merely because identity matched. An already supplied
trusted native owner reference remains an optional preservation mode; it cannot
be mixed with owner overrides. Every section and applicable child retains the verified owner
business key. The archive base remains the native empty template, with only
the selected owner row and approved section/child CSVs populated. Structural
tests do not prove Oracle migration-service acceptance. The owner is distinct
from a parent section: Person
sections have no corresponding Person-section prerequisite, but still require
the native owning-profile parent relationship; model sections require both.

Every non-Person request must also identify the exact Person source through
`person_section_id` or `person_section_context`. Property overrides may change
`display`, `required`, `custom_label`, or `default_value`, and must identify
the property by `field_name` plus optional `column_name`. Verified Person-only
catalog selections additionally accept `value_set_id` or `rating_model_id`,
requiring the exact `column_name`, a positive ID selected from the retained
same-environment catalog, and the allowlisted field/type contract. The separate
Person-only `field_type` override follows Explicit Text construction above.
Catalog selections write
`ValueSetName`; they do not alter default values or hidden model companion rows.
An existing nonempty source `DefaultValue`, or `DefaultListValue` when that
value is null, does not block an item-catalog assignment. Preserve that source
default in the native CSV when `value_set_id` changes. The guided workbook
shows it as a read-only reference in Properties column F; this catalog route
does not select a new individual-item default or authorize editing that cell.
Do not combine both selection types on one property, use these keys on a model
profile, or override a conflicting nonempty portable `ContentValueSetCode`.
Hidden rating companions cannot be edited directly.

Preserve each selected property's literal source `ValueSetName` in its native
CSV column unless an explicit validated `value_set_id` or `rating_model_id`
assignment changes it, or an explicit validated Text conversion clears the
catalog identity as described above. Blank workbook overrides retain that source value;
they do not clear it. Populated versions 3 and 4 expose the source value in
Properties column G and its literal `ValueSetDisplayName` in column H, with
nulls shown as blank. Both columns are unchanged references, not override inputs.
Version 5 uses G for a bound item-value-set dropdown, keeps H and non-item G cells
as raw source references, and preserves the literal source value and display
name in Property Reference. A proposed choice never rewrites that source evidence.
`ValueSetDisplayName` is reference only: do not substitute it for native
`ValueSetName`, infer a missing identifier from it, or add an unsupported
`ValueSetDisplayName` column to the native CSV. Existing version-2, version-3 and version-4
intake remains readable with its original layout and retained matching evidence; it uses the
same native value-preservation rule.

## Local Preparation

First validate without writing:

```text
python3 scripts/build_fsm_profile_type_section_zip.py \
  --request request.json \
  --templates-response templates.json \
  --properties-response properties.json \
  --target-sections-response target-sections.json \
  --profile-types-response existing-profile-type.json \
  --source-template-zip source-profile-types.zip \
  --owner-values-json approved-owner-answers.json \
  --require-import-ready \
  --output candidate.zip \
  --dry-run
```

For Person with requested subscribers, add `--subscriber-response`.
For a non-Person section, add `--person-sections-response` and
`--person-properties-response` with selected Person P/B properties for GUIDE
or B for other model types; `--properties-response` must contain G template
properties for GUIDE or M template properties for other model types. Always add `--profile-types-response` because a
native template/spec export has no seeded profile-type data row. Remove
`--dry-run` only after the plan reports `status=planned` and the local
`import_ready` gate passes. The output must be a
new path under the selected project's Profile Types export folder.

The script returns a machine-readable summary with the exact template
`SectionId`, content type, target type, Person parent when applicable, row
counts, validation checks, output path, and SHA-256. Raw REST responses are not
copied into the ZIP or result.

Omit `--owner-values-json` when the GET and supported defaults already resolve
all preparation values. Missing DateFrom prompts with today's date as a
suggestion, never an automatic default; unavailable DateTo/ModuleId are optional.
Draft-only mode omits `--require-import-ready` and reports actionable questions
and `import_ready=false` when unresolved. Preserve this useful local draft, but
never promote it based on the builder's exit code. With resolved attributes,
one owner row is included; `import_ready=true` means only that the
local native-parent gate passed and the Person subscriber decision is explicit
or model subscribers are not applicable.
Execution authorization and live acceptance
remain false. The flags cannot authorize an upload or replace the source's
authenticity/currentness evidence.

After preparation, run `validate_fsm_owner_parent.py` against the exact ZIP,
original empty template, independent GET and approved owner answers; it recomputes
the expected row and validates every owner/child link. Run the subscriber
validator for every candidate (including supplied model ZIPs, which must have
zero subscriber rows), and the model-parent validator for non-Person targets.
Require all gates before Core Data Loader's Task Hook
preview. An identity/source failure needs the declared lookup, not guessed IDs.
For unresolved preparation values, retain prior answers and ask the resolver's
descriptive question. Do not require a populated ZIP or an owner-data export.

Before submission, select a readback contract that covers all changed values.
The public section/subscriber LOV checks cannot prove saved properties or
subscriber assignments. Use the separately approved post-import data-export
comparison in [FSM Saved-Settings Readback](fsm-saved-settings-readback.md) for
the supported single-section builder output. No current-data export is started
by the builder or by the GET-only verifier.

Oracle references:

- [Profile Type Sections List of Values](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-profiletypesectionslov-get.html)
- [Content Section Properties](https://docs.oracle.com/en/cloud/saas/talent-management/fauep/content-section-properties.html)
