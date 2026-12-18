# Event Type Input Validation

Source: supplied Manage Event Types functional review, sections 2–3 and 9;
reconciled entity and translation field metadata. This file owns input shape.
Business restrictions belong to ora_design_enforcement.md. The acquired FSM template establishes the native file shape below. Native qualification is operation-specific. Independent readback passed explicit
ordinary creation, separate prepayment-request/application creation and a new blank-code tax association; schema discovery alone
does not establish omitted-column defaults, existing-value clearing, or update
preservation.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| EVT.INPUT | step | 10 | validate_input | valid->EVT.REFERENCES;issues->EVT.ERROR | none | stop | Every task request |

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Request scope | Requested operation, selected project and environment, task PJF_MANAGE_EVENT_TYPES, requested business effect | Report exact missing scope | Resolve through the invoking workflow; do not infer a target from an example | Always | |
| New parent | EventTypeName, RevenueCategoryCode, StartDateActive, RevenueFlag and InvoiceFlag; optional checkbox choices use the defaulting rules | Identify missing required business choice | Apply qualified materialized checkbox defaults when no choice is supplied; do not demand extra checkbox answers or a redundant non-prepayment confirmation | Create proposal | |
| Maintenance intent | Exact existing name and language, requested delta and verified current state | Hold the affected maintenance proposal | Resolve exact identity and retain every unrequested parent, child and language value | Update proposal | find_event_type_by_exact_name |
| Tax child | Parent name, exact implemented business-unit name, optional stored tax code and approved native BU-reference export scope | Report missing parent/BU input or evidence scope | Reference resolution is owned by verify_event_type_tax_references; design enforcement owns child eligibility | Tax addition or classification-code change | verify_event_type_tax_references |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Name | Require nonblank EventTypeName; maximum 240 characters; preserve literal case and whitespace; do not generate an application identifier | Parent identity supplied | |
| Description | Maximum 2000 characters; optional input. A missing value and an explicit clear remain different intentions | Description supplied | |
| Revenue category code | Require stored code, maximum 30 characters; a displayed meaning is not automatically its code | Create proposal | resolve_event_type_revenue_category |
| Flags | Require Y or N for each supplied RevenueFlag, InvoiceFlag, AllowAdjustmentFlag, MigrationFlag, AllowItemFlag, PrepaymentRequest and PrepaymentApplication | Flag supplied | |
| Dates | Require From Date for creation; accept an unambiguous calendar date and clarify ambiguous date text. To Date is optional. Do not silently drop a time zone or invent native serialization | Date supplied | |
| Tax code | Maximum 50 characters when supplied. Preserve the distinction between omitted, blank and nonblank input; eligibility and clearing policy are owned by design enforcement, and reference membership is supplied by verify_event_type_tax_references | Tax association supplied | verify_event_type_tax_references |
| Duplicate requested new parent keys | Reject a proposal with two or more new parent input rows whose EventTypeName values are exactly equal, even when all other values match. Report every affected input row index and stop the entire proposal before lookup, preview or submission. Compare literal names without trimming or case folding; do not deduplicate, merge, choose an order or reinterpret create as update. Tax or translation child rows that repeat their parent link are not additional parent inputs. This is an FSCR input-safety rule and does not assert native Fusion rejection or atomicity | Multiple new parent input rows requested | |
| Duplicate requested child keys | Reject repeated parent/business-unit pairs; different codes do not make the same pair distinct | Multiple tax rows requested | |
| Native structure | Use the target task's current acquired ASM metadata, members and headers; the table below records the known baseline, not a fixed column count or release allowlist. Preserve current header order and all unchanged values, map known fields by name and retain compatible additional columns/members through the owning workflow. Additional optional fields or reordered headers alone are not blockers. Reject missing required fields/links, incompatible field meanings/types, duplicate headers, unsafe paths, unsupported requested changes to new fields or an actual inability to preserve them; report the concrete affected contract rather than the release | Native package proposed | |
| Update value intent | For each requested update field capture preserve, set or clear intent with its originating business request in task facts, never as a native CSV attribute. Omitted input means preserve; an explicit nonblank replacement means set; an explicit business request to remove a stored value means clear. Empty, null or whitespace-only input without explicit clear intent is ambiguous: ask preserve or clear and stop preparation for that row. Do not trim a supplied literal replacement. Reject contradictory intent: clear with replacement text, preserve with replacement input, or set without a valid replacement. For the seven processing flags, Checkbox No is a supplied N value, not null clearing. DFF value and context changes are unsupported; do not transform DFF checkbox input. Intent capture does not authorize a clear; design enforcement owns clearing eligibility | Existing-parent or existing-child update | |
| Native clear mapping | For a proposal under the design-owned Qualified Description/To Date clearing or Qualified existing tax-code clearing profile, require the captured explicit clear intent and complete current headers. Description clear maps to an empty Description cell on the exact parent and every existing synchronized source-group translation row; To Date clear maps only to an empty parent EndDateActive cell. Qualified tax-code clear maps only to an empty OutputTaxClassificationCode cell on the existing tax row, retaining PJF_PROJECT_EVENT_TYPE.EventTypeName and Name exactly; retain the complete parent and every existing translation row unchanged. Copy every other cell from the fresh complete baseline, including existing blanks; preserve all member headers, links and language keys. Do not omit columns, use header-only translations to discard existing rows, emit an intent column or use NULL/#NULL/whitespace sentinels. In a bulk package each row retains its own intent and exact intended empty cells; no row inherits clearing intent merely because it shares a header | Qualified clearing proposal | |
| Presence contract | Require the complete acquired headers and distinguish omitted input from explicit empty input. A complete update row fills unrequested cells from its fresh baseline; included empty cells are null assignments, never an omission marker. Supported serialization and preservation profiles, including clearing policy, are evaluated only by design enforcement | Any native create or update | |

## Review Scenarios

| Input | Expected result |
|---|---|
| Name lengths 240 and 241 | Accept the length at 240; reject 241; independently check actual uniqueness |
| Description lengths 2000 and 2001 | Accept the length at 2000; reject 2001 |
| Two new parent input rows with the same exact name | Reject the entire mixed proposal and report all duplicate parent row indices, whether descriptions match or differ. Repeated child links alone do not trigger this rule |
| Two requested tax codes for one parent and BU | Reject the duplicate key; do not choose one code |
| New prepayment-request or application type in the qualified shape | Accept the complete explicit create row only after references, defaults and design rules pass; do not treat native checkbox columns as a qualified existing-type update contract |
| Existing parent and a description-only delta | Validate supplied Description length and input presence here; use the design-owned synchronized-source-group profile for eligibility and the required preservation/readback contract |

The DIRECT category and populated end dates mentioned in historical qualification
notes are evidence values. Runtime input uses the declared category lookup and
optional-To-Date contract; design enforcement retains the other qualification
and preservation boundaries. No new live qualification is asserted by removing
these independent fixture-value restrictions.

## Acquired FSM Schema

The recorded qualification template contains headers only, with no setup-data
rows. This baseline identifies task PJF_MANAGE_EVENT_TYPES; its thirty-column
parent is an observed snapshot, not a fixed supported field count. At runtime,
use and preserve the current acquired ASM_SETUP_CSV_METADATA.xml, member headers
and supported field mappings through the owning workflow. Keep additional
unchanged fields; never truncate the current shape to this older snapshot.
Header presence does not make every column mandatory or authorize a requested
new-field mutation. Do not block compatible changes merely by version, extra
optional columns or header reordering.

| CSV Member | Qualified Baseline Header Order | Parent Link |
|---|---|---|
| PJF_PROJECT_EVENT_TYPE.csv | EventTypeName, Attribute1, Attribute10, Attribute11, Attribute12, Attribute13, Attribute14, Attribute15, Attribute2, Attribute3, Attribute4, Attribute5, Attribute6, Attribute7, Attribute8, Attribute9, AttributeCategory, Description, EndDateActive, InvoiceFlag, PredefinedFlag, ReclassifyFlag, RevenueCategoryCode, RevenueFlag, StartDateActive, AllowAdjustmentFlag, MigrationFlag, AllowItemFlag, PrepaymentRequest, PrepaymentApplication | Root record identified by EventTypeName |
| PJF_PROJECT_EVENT_TYPE_TAX_CODE.csv | PJF_PROJECT_EVENT_TYPE.EventTypeName, Name, OutputTaxClassificationCode | PJF_PROJECT_EVENT_TYPE.EventTypeName references the root EventTypeName |
| PJF_PROJECT_EVENT_TYPE_TRANSLATION.csv | PJF_PROJECT_EVENT_TYPE.EventTypeName, Description, EventTypeName, Language, SourceLang | PJF_PROJECT_EVENT_TYPE.EventTypeName references the root EventTypeName |

| Schema Fact | Required Handling |
|---|---|
| StartDateActive and EndDateActive | ASM declares date; select the owning workflow's supported date serialization. This template has no value rows proving a lexical date format |
| All remaining ASM attributes | The recorded baseline ASM declares string, including the seven processing flags. Map those flags to explicit Y/N. DFF cells are opaque baseline storage; never apply flag defaults, type conversion or normalization to them |
| Parent and child identity | Do not add EventTypeId, OrgId or generated translation identifiers; these are absent from the template |
| Attribute1 through Attribute15 and AttributeCategory | Retain every acquired storage header. New parents must have blank DFF storage/context and no explicit DFF value request. For supported opaque preservation copy every cell exactly from the fresh complete baseline; omitted business input preserves, never clears. DFF value population, editing, clearing and context selection/switching are unsupported. Design enforcement alone owns operation eligibility; schema presence does not authorize mutation |
| Translation member | Retain the five acquired columns and their native field types. Design enforcement alone owns new/replaced language identity, independent translation and synchronized Description eligibility |
| Empty, omitted or null values | Included cells and omitted columns are distinct native representations. Empty string staging can become database null; native XML has explicit null markers. No NULL or #NULL CSV sentinel is defined here. Apply the Presence contract for row shape and use design enforcement for permitted clearing and preservation profiles |
| Snapshot applicability | Use current target task metadata through shared.setup-export.task-level-export. A historical snapshot is not universal schema certification; a newer release alone adds no separate qualification gate |

## Native Identity and Presence Rules

| Condition | Required Handling |
|---|---|
| Parent create versus update | The migration service resolves the name alternate key before materialization. An existing exact name is an update candidate in the native channel; design enforcement owns duplicate-create policy |
| Tax child identity | Resolve BU name to OrgId, then resolve the parent-ID/OrgId alternate key; an end date is not part of either identity. Preserve the existing child identity and do not generate numeric IDs |
| Translation identity | Parent EventTypeId is propagated through the view link; Language is part of the translation primary key. Explicit language input references verify_event_type_languages. Design enforcement owns permitted language/Description mutation profiles |
| Native XML versus native CSV | Source XML null markers and XML test fixtures are not CSV blank-cell tests. Keep the separate framework-source version and current sandbox applicability evidence in the project review |
| Source tests | Native migration tests exercise parent create/update and protected-flag rejection. They are inspected source evidence; none was executed in this authoring run, and they do not assert complete child/DFF preservation |

[Oracle FSM CSV package guidance (26D)](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/export-and-import-csv-file-packages.html)
requires retaining every CSV member, including header-only members, and preserving
exported value formats. Missing members must never be interpreted as deletion or
as an authoritative empty child set.
