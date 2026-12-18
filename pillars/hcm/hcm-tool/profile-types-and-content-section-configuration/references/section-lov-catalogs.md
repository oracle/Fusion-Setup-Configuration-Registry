# Section LOV and item-value-set sources

Read this when resolving available values for a section's LOV attributes,
item-value-set assignment, or rating-model assignment. These definitions retain
only resource-relative paths and query parameters supplied for this workflow.
Do not retain a tenant hostname, browser runtime route or token, language
segment, session header, or endpoint version. Use the configured environment
and the shared Core REST client, never a captured browser URL. A supplied
template ID is contextual evidence, not a universal default.

## Plan the applicable reads

`scripts/profile_section_lovs.py` is the local resource/query registry. It
creates a local, GET-only plan, accepts no arbitrary URL or query, reads no
credentials, and never calls Fusion. Run it only for the catalog required by
the resolved property; do not fetch every catalog for every section.

```text
python3 scripts/profile_section_lovs.py --catalog countries --dry-run
python3 scripts/profile_section_lovs.py --catalog item_value_sets \
  --template-id <verified-catalog-template-id> --dry-run
```

The planner always remains local, even without `--dry-run`; it has no live
flag. Exit 0 means a plan was formed, not that the endpoint works or the
catalog is complete. Invalid inputs return exit 2: argument syntax/type errors
use the CLI's standard usage diagnostic, while plan-validation errors return
JSON with `input_validation`. It does not create a workbook or modify an import
package.

All plans use decoded query values. Pass each pair to Core's query encoder
once; do not persist `%2C`, escaped Markdown ampersands or a concatenated URL.
`onlyData=true`, `limit` and `offset` are explicit. Default page size is 500,
except rating models retain 25; a page size is not a total-result limit.
Keep `fields`, finder/filter and supported ordering unchanged across pages.

Plans keep `api_family` separate from `resource_path` (for example,
`/talentContentItemCatalogs`) and set `endpoint_resolution_required=true`.
These are not executable endpoint paths. The declared execution workflow must
resolve the configured API collection root before using Core; do not invent a
versionless endpoint or assume `latest`. Neither endpoint resolution nor a
working target provider is established by this local plan; the confirmation
gate below still applies.

| Planner catalog | API family / resource | Selection and essential scope |
| --- | --- | --- |
| `countries` | HCM / `hcmCountriesLov` | `CountryName` labels and `TerritoryCode` identities |
| `states` | HCM / `hcmAddressesLov` | Exact selected Country code; `findByWord;PrimaryFlag=Y,GeographyType=STATE,CountryCode=<code>`; preserve `CountryCode,GeographyType,GeographyElement2Val,IdentifierValue` |
| `property_lookups` | FSCM / `commonLookupsLOV` | Exact resolved `InputType=LOOKUP` property's `ValueSetName` as `LookupType`; `Meaning` labels and `LookupCode` values; explicit active date, with legislation context retained |
| `currencies` | FSCM / `currenciesLOV` | `Name` labels and `CurrencyCode` identities; project only these two verified fields |
| `job_families` | HCM / `jobFamiliesLov` | Name, code, ID and status; preserve `q=ActiveStatus='A'` |
| `preferred_regions` | HCM / `locationsLov` | Location name/code/ID, country and effective dates; preserve `finder=findByWord;Status=A`. This returns locations, not a newly inferred geographic-region catalog |
| `item_value_sets` | HCM / `talentContentItemCatalogs` | Value-set name/code/ID; require `q=TemplateId = {verified TemplateId}` for every template |
| `rating_models` | HCM / `ratingModelsLOV` | Model name, description, code and ID; used for the supplied Proficiency, Performance, Reading, Writing and Speaking model-selection controls when the resolved property supports them |
| `person_interest_display` | FSCM / `commonLookupsLOV` | Preserve `finder=LookupTypeFinder;LookupType=ORA_HRT_DISPLAY_PROP_OPTS` and `q=LookupCode = 'N'`. This is the supplied restricted lookup, not all person interest values |
| `valueset_field_types` | FSCM / `commonLookupsLOV` | Every exact `InputType=VALUESET` property; returned `Meaning` and unique `LookupCode` values `VALUESET` and `TEXT` for Field Type |

`TemplateId` must come from the selected template's independently verified
catalog relationship. It is not automatically the profile type ID, template
section ID or content type ID. Do not substitute one of those identities or
reuse an ID from an unrelated sample URL. The same item-value-set resource is
parameterized for all applicable templates; do not maintain per-template
hardcoded URLs.
If the relationship is unresolved, identify that technical evidence gap and
resolve it through the supported provider, not by asking a PM to invent an ID.

### Resolve the requested catalog automatically

`resolve_catalog_template(context_name)` uses the shared Content Library
`content-item-rest-provider-registry.json`. Supply the canonical context from
independently resolved template metadata. It requires one registered mapping
and returns the exact TemplateId, registry path, SHA-256 and provider identity.
Missing, ambiguous or unregistered mappings fail closed. It never assumes
`TemplateId == ContentTypeId` and does not accept a display name as a context.

For every eligible Person property with exact `InputType=VALUESET`,
`SourceProfileTypeCode` P or B, and null/empty `SourceCode`, use the requested
template's registered context. This includes `CONTENT_ITEM_ID` and other
returned VALUESET fields; do not restrict discovery to a field-name list or
infer a catalog from the field label. A conflicting nonempty
`ContentValueSetCode` blocks a numeric assignment. For the exact
`EDUCATIONAL_ESTABLISHMENT_ID / ITEM_NUMBER_9` field, resolve the separate
`EDUCATIONAL_ESTABLISHMENT` context when its source is B; this is the known
cross-template override. No PM must invent these technical IDs. Model profiles
retain their existing Person-parent inheritance contract.

### Generic VALUESET Field Type control

When the resolved properties contain an exact `InputType=VALUESET`, acquire
`valueset_field_types` once for the applicable fields at the declared metadata
GET step. Its generic request has this fixed scope:

```text
API family: fscmRestApi
Resource: /commonLookupsLOV
fields: Meaning,LookupCode,LookupType
finder: LookupTypeFinder;LookupType=ORA_HRT_TMPL_PROP_FIELD_TYPE
orderBy: Meaning
q: LookupCode IN ('VALUESET','TEXT')
onlyData: true
limit: 500
offset: 0
```

Preserve this exact two-code filter through pagination and validation. Do not
add a second predicate restricting it to `VALUESET`, or route
`ORA_HRT_TMPL_PROP_FIELD_TYPE` through general `property_lookups`.

Require the returned `LookupType` to match and every `LookupCode` to be one of
`VALUESET` or `TEXT`, with no duplicate codes. Show each returned
`Meaning [LookupCode]` in response order in Properties column B, using a range
in LOV Choices and exact property assertions in `lov_catalogs.valueset_field_types`.
Select the initial `VALUESET` label by its code, never by response order.
Blank or unchanged selection retains the native source settings. Selecting Text
emits explicit `field_type=TEXT` for the verified native pair mapping; the
builder adds no new CSV column. An unexpected label requires correction.
Failed, incomplete or empty evidence must not create an invented choice.
Both choices are generic for all exact raw VALUESET properties; no template-name
or field-name allowlist selects which labels to show. Native Text construction
is Person-only and requires one proven blank-input companion. It clears the
catalog row's `InputFieldTypeCode`, `ValueSetName` and `ContentValueSetCode`, and
sets the companion's `InputFieldTypeCode=TEXT`. Follow
[Explicit Text construction](rest-metadata-fsm-package-preparation.md#explicit-text-construction)
for logical edits, unresolved catalog defaults, model inheritance and conflicts.

For saved-workbook compatibility only, exact evidence with the former
`LookupCode IN ('VALUESET','TEXT') AND LookupCode = 'VALUESET'` plan remains
readable and permits only its returned `VALUESET` choice. It cannot supply a
Text option. New acquisition rejects that old scope and uses the current
two-code query. Preserve the matching old evidence when reading an existing
workbook; a new generation acquires fresh evidence.

In version 5, Properties column G (**Value Set Name**) selects the returned
`ContentItemValueSetId` and writes `ValueSetName` through `value_set_id`.
Field Type does not select a catalog or an individual-item default. The Field
Type control itself requires no workbook-version change; version 5 moves the
item-catalog input beside it. Legacy versions 2, 3 and 4 retain their original
Catalog Settings input and reference cells on read-back. Existing metadata
bundles without `valueset_field_types` retain their original layout and
read-back behavior. For old bundles whose item-catalog assertions cover only
the original B-source field identities, read-back retains exactly that legacy
binding scope. It does not add new assignments to an existing workbook.
Fresh acquisition always discovers all eligible VALUESET properties using the
generic rule above. Fetch fresh values for each new generation; store no
hostname, runtime route, API version or cached lookup values in this contract.

### Reusable acquisition

For each applicable `InputType=VALUESET` property, preload both the Field Type
(`valueset_field_types`) choices and its template-scoped Value Set Name
(`item_value_sets`) choices before workbook creation or asking the user to
select a catalog. A null current `ValueSetName` is a reason to offer the
available choices, not to defer the catalog GET. No completed workbook or user
selection is a prerequisite for these reads. The existing acquisition planner
discovers both catalogs from property metadata and deduplicates the Field Type
lookup and each resolved TemplateId within the run.

After all pages are collected and bindings checked, populate Properties column
B for Field Type and column G for the item catalog. Version-5 item-catalog
labels use the returned `ContentItemValueSetName` alone when unique within
that catalog; duplicate names retain the code/ID-disambiguating label.
Retained metadata/context choices stay unchanged, and LOV Choices preserves
the native `ContentItemValueSetId`. Prefill an existing
assignment only when its native ID matches a verified choice. If the source
assignment is blank and exactly one choice exists, prefill that sole choice as
a proposal; with multiple choices, leave the selection blank with its dropdown
ready. Never overwrite an unmatched existing source assignment or select the
first of multiple choices. With Field Type VALUESET, retaining the sole-choice
proposal emits `value_set_id`; clearing G preserves the source assignment.
With Text, ignore an unchanged prefill, whether the sole proposal or an existing
assignment. A changed nonblank G choice with Text is an explicit conflict;
clearing G with Text is valid. Keep source `ValueSetName` and
`ValueSetDisplayName` unchanged in Property Reference. Version-5 Catalog Settings
contains only non-item controls, such as rating models, so there is no duplicate
item assignment input. Report failed or unresolved
catalogs as unavailable, and a successful complete empty response as no
available choices. Neither may be presented as a populated dropdown or replaced
with values from an earlier run. Opening the workbook or a dropdown makes no
Fusion request.

`scripts/acquire_profile_section_lovs.py` discovers applicable reads from each
resolved metadata bundle and deduplicates shared catalog requests. It defaults
to a dry-run plan. Run live mode only at this workflow's declared GET step after
provider, environment and authentication preflight. Its `--help` documents the
required environment/project inputs and output paths. Multiple
`--metadata-json` inputs can share one acquisition run.

```text
python3 scripts/acquire_profile_section_lovs.py \
  --metadata-json <resolved-template-metadata.json> \
  --active-date YYYY-MM-DD --dry-run

python3 scripts/acquire_profile_section_lovs.py \
  --metadata-json <resolved-template-metadata.json> \
  --active-date YYYY-MM-DD \
  --preload-states --workers 5 \
  --environment <verified-https-origin> \
  --project project/<existing-project-id> --execute
```

The helper uses the Core REST client with explicit GET, fixed plans and bounded
pagination. Each invocation discards input `lov_catalogs` and reacquires the
requested catalogs; previous empty or populated responses never satisfy a new
request. It retains current-run successful catalogs when another catalog fails, writes
raw evidence to a private local temporary directory outside the project, and
persists a sanitized audit in the selected project's run folder. An incomplete
catalog, unresolved field or provider error produces a nonzero result and an
explicit diagnostic. Regeneration uses the resulting enriched metadata for
both creation and read-back; a plan alone is never presented as populated LOVs.

## Discovery boundary and response handling

For a populated template, inventory its actual LOV, LOOKUP and VALUESET properties before
delivery. Fetch the supported catalogs and bind them to the applicable default,
catalog-assignment or display controls. Each workbook contains values returned
during its generation; it does not call Fusion when a user opens a dropdown.
Every new generation or regeneration reacquires all applicable catalogs,
including every State country scope in preload mode. Do not cache LOV values
in the skill or reuse a previous workbook, metadata file, run report or empty
response as the result of a fresh request. Retain generation evidence only for
that workbook's provenance and read-back validation.

For `property_lookups`, require an exact resolved `InputType=LOOKUP` property and
use its `ValueSetName` unchanged. Plan with `--lookup-type <verified-type>` and
`--active-date YYYY-MM-DD`. The finder is
`LookupTypeFinder;LookupType=<verified-type>,ActiveDate=<date>` and the projection
is `LookupType,LookupCode,Meaning,LegislationCode`, ordered by `Meaning`. Validate
every row's type and context. The supported global binding requires null/empty
legislation; a legislation-specific collection requires a separate verified
context mapping. Certification's observed `YES_NO` and `ORA_HRT_CERT_STATUS`
properties use this route. Do not reuse or broaden the separately restricted
`person_interest_display` or `valueset_field_types` plans to obtain these choices.

Country's exact supported property is `FieldName=COUNTRY_CODE`,
`ColumnName=COUNTRY_CODE`, `InputType=LOV`, `ValueSetName=CountryPVO`. Its selected
`TerritoryCode` is the scalar default. The matching exact State property is
`STATE_PROVINCE_CODE / STATE_PROVINCE_CODE`, `InputType=LOV`,
`ValueSetName=StateProvincePVO`. Its provider is `hcmAddressesLov` with the selected
Country code in the finder; see the dependency contract below.

Select these reads only within the metadata-discovery stage in
[REST metadata preparation](rest-metadata-fsm-package-preparation.md), including
its Excel-template discovery use. A request to author the skill or plan reads
does not execute them. Before a live GET, bind the exact environment and scope,
complete the existing identity/authentication checks, and independently confirm
the resource, projection, finder and privileges against its supported provider.
All HTTP transport remains `core.fusion-api.rest-api-client` with explicit GET;
there is no new authentication, fallback transport or write route here.

The public resource contracts below document six resource names. The exact
`talentContentItemCatalogs` stable provider contract is user-supplied and still
requires independent target/provider confirmation. Likewise, the public common
lookup endpoint does not establish the meaning or availability of
`ORA_HRT_DISPLAY_PROP_OPTS` or code `N`. Do not infer `N=Hide`, an interest
rating, or a required default from the URL. Preserve the filter, show the
returned Meaning only after verification, and never silently drop `q` to
broaden the result. Do not probe alternative prefixes after a 400/404.

Collect every page from offset zero through explicit `hasMore=false`, advancing
by returned row count and validating offsets, count/total consistency and
progress. Reject an empty page with `hasMore=true`, repeated pages or incomplete
collections; do not label a truncated catalog complete. Use the enclosing
metadata workflow's bounds and classify a failed GET separately from a valid
empty response. Keep successful independent evidence on failure. Apply the
existing bounded authentication recovery once, not repeated alternate queries.
Persist only redacted status, source path/query scope, environment, timestamp,
counts, evidence hashes and recovery action; raw responses stay in a safe local
non-project location. No current-data FSM export is needed for these LOVs.

Match selections exactly using stable returned identities. Country rows may
repeat because the REST resource includes phone-country identities: collapse
identical country-code/name options only after collecting all raw pages; reject
conflicting labels for the same code. For other catalogs, preserve any context
or effective dates needed to distinguish rows. Never use the first name match
when different identities share a display name.

## State depends on the selected Country

The supplied provider request is retained as this parameterized contract:

```text
API family: hcmRestApi
Resource: /hcmAddressesLov
fields: CountryCode,GeographyType,GeographyElement2Val,IdentifierValue
finder: findByWord;PrimaryFlag=Y,GeographyType=STATE,CountryCode=<selected-country-code>
onlyData: true
limit: 500
offset: 0
```

For new populated Country/State workbooks, use `--preload-states --workers 5`
with the acquisition helper at the declared GET step. Acquire and validate the
complete Country catalog first, then issue one scoped State request per Country
using a bounded worker pool and complete pagination. The Country list is read
from the environment; do not hardcode its count or use a public substitute.
The bulk mode sets `state_dropdown_mode: "dependent"` in enriched metadata.
No Country or State is selected as a business default by preloading.

For a targeted refresh or older snapshot, use `--catalog states --country-code
<selected-code> --dry-run` with the local planner, or `--country-code
<selected-code>` with the acquisition helper. Only exact two-character uppercase
alphanumeric TerritoryCodes are accepted, including numeric custom codes returned
by the Country catalog. An explicit choice takes precedence over the original
metadata Country default. Without either, the targeted mode reports the Country
dependency. A code in an example URL is not a business default. Both modes
verify every requested code against the complete Country catalog first.

Authenticate the initial serial read through Core. Concurrent workers use only
the matching cached token through the Core client; they cannot start overlapping
login or token-refresh flows. Keep request and whole-run deadlines bounded,
retain completed country scopes, and report incomplete requests separately.
A complete zero-row response is a successfully acquired empty list for the
current generation. Accept it without repeating the same request within that
acquisition. On the next generation or an explicit targeted refresh, invoke
the API again regardless of the previous result; use all current returned
values, or accept a newly confirmed empty list. Failed current calls remain
unresolved and cannot fall back to a prior populated or empty response. There
are no country-specific empty-result rules.

Store evidence under `lov_catalogs.states.<country-code>`, with the exact State
property assertion plus `CountryCode`, `Destination=DefaultValue` and
`ValueField=IdentifierValue`. Every row must match that country and
`GeographyType=STATE`. Preserve both returned value fields. The supported
binding requires `IdentifierValue == GeographyElement2Val`; if they disagree,
report the ambiguous value contract instead of guessing which value is native.
Use the returned scalar unchanged. Do not translate it to an ISO subdivision
code, infer a full name, trim its identity, or derive Country from a State label.
The native section-property `DefaultValue` supports 30 characters; reject a
longer new State default without truncation.

A preloaded workbook keeps the Country-to-State map in shared reference sheets
and uses generated named ranges and a bounded dependent validation formula.
Selecting Country changes State choices locally without macros or a Fusion
call. Empty countries point to a blank list. Older snapshots keep their static
choices until explicitly regenerated; do not reinterpret their format silently.

Read-back resolves the selected Country from its validated dropdown and checks
every retained or changed State against that country. A missing matching State
catalog produces `catalog_refresh_requests` for the skill to execute through
Core GET; a successfully acquired empty catalog does not. Preserve the user's
other answers during refresh. Changing Country does not automatically erase
an existing State, so require an incompatible State to be reselected. A blank
cell retains the original default; it does not clear a State. Never apply a
State from an earlier country, even if its cell was unchanged. No additional
permission question is needed for this already requested read-only refresh.

Oracle's current Certification and Education item contracts identify
`hcmAddressesLOV` as their State provider. They do not establish a universal
full-name versus abbreviation rule. The value-agreement check keeps this
binding limited to an unambiguous returned value.

## Excel and CSV meaning

Keep three kinds of controls distinct:

- Country, currency and supported reference fields offer possible **item
  values**. A name shown to the user is mapped to the exact code or ID required
  by that property's verified destination contract.
- `talentContentItemCatalogs` returns **item value sets/catalogs**, not the
  degrees, competencies or other items inside a set. Selecting a set configures
  the field's catalog; it is not a `DefaultValue` for an individual item.
- `ratingModelsLOV` returns **rating models**, not proficiency scores or reading,
  writing and speaking levels. Do not insert a model ID as a default rating.

The guided workbook accepts an optional `lov_catalogs` bundle, independently
retained with its other metadata. Workbook helpers perform no network calls.
The acquisition helper fills this bundle through the declared Core GET route.
Older bundles retain their original workbook layout and read-back behavior.

| Control | Returned identity | Native destination |
| --- | --- | --- |
| Country default | `TerritoryCode` | `DefaultValue` |
| State default | exact returned `IdentifierValue`, under the verified country/value agreement below | `DefaultValue` |
| Global property lookup default | `LookupCode` | `DefaultValue` |
| Currency default | `CurrencyCode` | `DefaultValue` |
| Job Family default | `JobFamilyId` | `DefaultValue` |
| Preferred/excluded Location default | `LocationId` | `DefaultValue` |
| Person item catalog assignment | `ContentItemValueSetId` | `ValueSetName`, via `value_set_id` |
| Person Proficiency/Performance/Reading/Writing/Speaking model assignment | `RatingModelId` | `ValueSetName`, via `rating_model_id` |
| Restricted Person Interest display | exact returned `LookupCode=N` | `DisplayFlag`, via the existing display override |
| VALUESET Field Type | exact returned `LookupCode=VALUESET` or `TEXT` | Retain source when unchanged; explicit `field_type=TEXT` uses the verified native `InputFieldTypeCode` pair mapping |

These assignments require exact field, column, input-type and source-profile
contracts in `profile_section_catalog_bindings.py`. A similar label does not
establish a binding. Item/rating assignments are supported for Person profiles;
model profiles preserve their existing inheritance contract. A nonempty native
`ContentValueSetCode` that could conflict with a new numeric assignment blocks
that override. The same-environment IDs do not imply portable cross-environment
identity. Hidden model companion rows retain their metadata and remain read-only.

The visible **LOV Choices** sheet supplies range-backed dropdowns. Scalar
defaults remain in **Properties / Default item value**. In version 7, item
catalogs and verified rating models use **Properties / Value Set Name**.
Reading, Writing and Speaking remain LOV properties; the same rating control
applies to the established Proficiency/Performance identities. Prefetch all
pages of HCM `/ratingModelsLOV` with `onlyData=true`, the projection
`RatingDescription,RatingModelCode,RatingModelId,RatingName`, page size 25 and
initial offset 0. Resolve the host and API version from the Core client at run
time. Show unique `RatingName` labels and disambiguate repeated names by code/ID.
Only a chosen model's exact `RatingModelId` enters native `ValueSetName` via
`rating_model_id`. Prefill a verified existing source assignment; otherwise
leave the choice blank, including for a single returned model. Do not duplicate
the dropdown in Catalog Settings. Versions 5 and 6 keep ratings in Catalog
Settings; versions 2–4 retain their original item and rating controls.
Catalog assignments are not defaults for items
inside a catalog; model assignments are not default rating levels. Do not offer
editing or selecting a new individual-item default for a catalog field, or write
a model ID as a rating. Preserve an existing source `DefaultValue`, including
zero, or `DefaultListValue` when `DefaultValue` is null. Show that returned
default as a read-only reference in Properties column F. A nonempty returned
default does not block a catalog assignment: changing `value_set_id` changes
only `ValueSetName`, and the source default remains in the native CSV. Editing
that reference cell requires correction; catalog choices do not establish an
individual-item default-selection provider.
With `valueset_field_types` evidence, Properties column B provides the separate
Field Type dropdown using the provider's returned labels and native `VALUESET`
or `TEXT` codes. Only an explicit Text selection requests a type change; the
builder validates the supported native pair contract. Model inheritance remains
governed by its existing Person-parent contract.

Country evidence retains the legacy `binding` object identifying COUNTRY_CODE,
CountryPVO and TerritoryCode. Global `lookups` entries are keyed by exact lookup
type and retain the explicit active date. New catalogs use `bindings` assertions
for the exact property identities, `Destination` and `ValueField`, plus the
same-environment timestamp, unchanged offset-zero plan and complete collection.
`item_value_sets` is keyed by resolved TemplateId and each assertion includes
its verified `CatalogContext`; an unrelated template's choices are rejected.

Read-back checks retained evidence, reference rows, provenance and the exact
selected label, and sends only its native scalar to the builder. It rejects
foreign lookup types, non-global legislation, wrong catalog scopes, ambiguous
IDs, incomplete pagination and unknown labels. Choices refresh on regeneration;
Excel does not call Fusion when a dropdown opens.

Creation and read-back report bound controls and `unresolved_lov_fields`.
State reports a missing Country selection or required catalog refresh when
its dependency is not ready. An endpoint being registered does not mean its
country-specific choices were fetched. Other properties without a registered
mapping also remain explicit; no unrelated endpoint is used as a substitute.
Successful supported bindings remain usable when an independent provider is
unavailable. Report only the controls actually bound, rather than marking an
entire template complete from the presence of one catalog.

When an approved binding is implemented, show readable names (with a code/ID
for disambiguation as needed), validate selections against independently
retained metadata, and send only the selected native scalar onward. Never copy
the entire LOV collection, display label, catalog object, or unselected options
into FSM CSV rows. A complete empty catalog, unavailable catalog and unchanged
existing value are different states; preserve prior answers and ask only the
unresolved business choice. No lookup or selection grants import approval.

## Public contract references

- [Countries](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-hcmcountrieslov-get.html)
- [Currencies](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-currencieslov-get.html)
- [Job families](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-jobfamilieslov-get.html)
- [Locations](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-locationslov-get.html)
- [Rating models](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-ratingmodelslov-get.html)
- [Common lookups](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-commonlookupslov-get.html)
- [Content-section properties and item catalogs](https://docs.oracle.com/en/cloud/saas/talent-management/fauep/content-section-properties.html)
- [Certification status lookup](https://docs.oracle.com/en/cloud/saas/talent-management/fauep/configuring-licenses-and-certifications-statuses.html)

- [Certification State provider](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-talentpersonprofiles-talentpersonprofilesuniqid-child-certificationsections-profilesectionid-child-certificationitems-post.html)
- [Education State provider](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-talentpersonprofiles-talentpersonprofilesuniqid-child-educationsections-profilesectionid-child-educationitems-post.html)
- [Geography identifier semantics](https://docs.oracle.com/en/cloud/saas/sales/oedms/hzgeographyidentifiers-4177.html)
- [Section property default-value capacity](https://docs.oracle.com/en/cloud/saas/human-resources/oedmh/hrtprofiletpscprpb-21459.html)
