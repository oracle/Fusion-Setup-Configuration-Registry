# Manage Person Name Styles Reference Lookups

## Purpose

Defines deterministic, read-only reference resolution for this task.

## Lookup Operations

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| find_manage_person_name_styles | Read is requested, or an exact target is needed before create or edit | Resolved legislation code, or exact person name style | /hcmRestApi/resources/latest/managePersonNameStyles?expand=nameSetups&limit=499&onlyData=true&orderBy=NameStyle | LegislationCode, NameStyle, NameStyleId, required-name flags, and expanded nameSetups | For a country request, match the exact returned LegislationCode; do not filter by country name. For an exact style, match NameStyle. | NameStyleId, current name-style values, and nameSetups | For create, zero exact matches confirms availability. For edit, stop on zero or multiple exact matches. |
| resolve_name_style_component | A Name Component is supplied | Exact component code or meaning | [Global Human Resources Common > Manage Common Lookups](../../../global-human-resources-common/manage-common-lookups/SKILL.md), lookup type PER_NAME_STYLE_ATTRIBUTES | Enabled lookup code, meaning, and effective range | Require one enabled compatible code; never use a display label as the load value | Stored component code | Stop and request a more precise component |
| resolve_country_context | Country or legislation is supplied | Exact country name or territory code | /hcmRestApi/resources/{version}/hcmCountriesLov | CountryName and TerritoryCode | Follow bounded pages and require one exact name or code match | CountryName and TerritoryCode to LegislationCode and parent GroupingKey | Stop on zero or multiple exact matches |
| validate_parent_before_child | Create or edit source is prepared | Current exported FSM package and scoped parent and child CSV rows | Reviewed exported FSM archive | ASM_SETUP_CSV_METADATA.xml marker, exported CSV names, parent row, child rows, grouping keys, row order, and generated IDs | Require the exact-case marker and exported CSV names. Require the parent first, parent GroupingKey equal to LegislationCode, and each child GroupingKey equal to LegislationCode,ColumnName. Generated IDs remain blank on create. | Immutable FSM ZIP for core.data-loader and submitTaskCSVImport | Stop on a missing marker, renamed CSV, missing parent, malformed key, child-before-parent order, or unrelated row. |

## Lookup Execution Rules

For `find_manage_person_name_styles`, send the required request header
`Prefer: return=representation`. When invoking the shared REST client, pass
`--header 'Prefer=return=representation'` together with the lookup query above.
This applies only to this task's Name Styles read; do not change the shared
client's default headers. The default minimal representation omits `NameStyle`,
`AlternateNameRequired`, and component fields needed for complete results,
including `DisplaySequence`, `Prompt`, and `RequiredFlag`.

| Situation | What Happens |
|---|---|
| A lookup requires authentication | Use core.auth.fusion-oauth-authentication. |
| An exact target or reference is required | Accept exactly one eligible result; stop on zero or multiple results. |
| A collection is requested | Use bounded limit and offset pagination and follow hasMore or the next page only to the declared bound. |
| Person Name Style components are presented | Follow [Component Table Presentation](#component-table-presentation): show every returned component as one row using exactly the six mapped columns and headers in the declared order. Keep provenance, IDs, and audit fields internal; verify source fidelity and completeness before reporting completion. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PNS.READ | decision | 3 | reference_lookup | resolved->PNS.DEFAULTS;not_found->PNS.ERROR;ambiguous->PNS.ERROR;failed->PNS.ERROR | PNS.DEPENDENCY | stop | Read is requested, or exact target and reference resolution is required before create or edit |

## Component Table Presentation

For every Person Name Style component read, export, or validation result, use
one component per row and exactly these six user-facing headers in this order.
Attribute names in the mapping below are internal; do not include them in the
output headers.

| User-facing header | Source attribute | Rendering |
|---|---|---|
| Display Sequence | `DisplaySequence` | Preserve the numeric value. |
| Name Component | `ColumnName` | Preserve the exact stored component code. |
| Display Name | `Prompt` | Preserve the returned prompt. |
| Required | `RequiredFlag` | Render true as Yes and false as No. |
| Mark as Active | `ActiveFlag` | Render true as Yes and false as No. |
| Name Component Lookup | `ColumnLookup` | Preserve a populated value; render null as —. |

Sort rows by numeric `DisplaySequence` ascending, preserving source row order
for ties. Include every returned component, including inactive components.
Do not transpose the table or add IDs, audit fields, or provenance columns.
Keep `component_field_order` and `field_sources` internally for source checking.
This presentation does not remove or alter any fields in exports or import
sources.

Distinguish an explicitly returned null from an absent attribute. Show an
absent mapped attribute as Unavailable, identify the missing field, and do not
claim the result is complete. A null `ColumnLookup` is an available value and
is not a completeness failure. Never interpret a missing or null boolean as No;
show it as Unavailable. Preserve an explicitly blank text value as blank.
Block completion when `ColumnName` is blank or duplicated, a required mapped
source field is unavailable, or the displayed value conflicts with its source.
When an approved export or validation source supplies a mapped field absent
from REST, retain its provenance internally; do not invent or silently replace
conflicting source values.

Example with synthetic component values:

| Display Sequence | Name Component | Display Name | Required | Mark as Active | Name Component Lookup |
|---|---|---|---|---|---|
| 10 | LAST_NAME | Family Name | Yes | Yes | — |
| 20 | FIRST_NAME | Given Name | No | Yes | — |
