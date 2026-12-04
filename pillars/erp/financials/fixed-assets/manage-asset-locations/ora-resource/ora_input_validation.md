# Input Validation

## Location Mapping Activation

| Customer request | Scope |
|---|---|
| Location only | Skip HR/mapping checks and input questions; keep any required mapping member header-only. |
| Mapping only | Validate the existing parent; do not infer parent creation or maintenance. |
| New location and HR mapping | Retain both in one FSM scope under the combined-create design rules. |

Only an explicit mapping request activates mapping. A template/export member
does not. Keep location Enabled and Mapping Enabled as separate inputs.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Requested operation | `Create` or `Update` | Request an explicit operation decision. | Preserve the requested operation exactly. Never infer `Update` from an existing location, Enabled state, or effective-date values. | Asset Location create or maintenance. | |
| Asset Location identity | Nonblank complete code or labelled Segment1 through Segment7 values | Request a business identity only when none was supplied. | Accept an undelimited value without requiring a label; defer structure, delimiter, physical-column and membership checks until discovery. | Initial intake. | |
| Segment value description | Optional SegmentNDescription for a labelled SegmentN | Use the documented description default only for a confirmed missing value. | Retain explicit descriptions for the owning Value Sets prerequisite; see ora_defaulting_rules.md. | Labelled segment input. | resolve_location_segment_values |
| Enabled state | Optional at intake; explicit Yes/Y or No/N is preserved | Obtain the choice before artifact creation when omitted for create; preserve existing state for an explicitly selected update. | Normalize supplied values without overriding intent. Do not treat an Enabled value on a Create request as permission to update an existing location. | Asset Location create or maintenance. | |
| Effective dates | Optional `StartDateActive` / `EndDateActive` | Leave blank on create; preserve existing dates for an explicitly selected update unless a change or clearing is explicit. | Preserve the requested lifecycle operation. Do not treat supplied effective dates on a Create request as permission to update an existing location. | Asset Location create or maintenance. | |
| Mapping identity | Parent location code or labelled segments plus HR Location Code and HR Set Code for HR mappings; Customer Site Number for TCA mappings | Report the missing supplied business fields for the affected row. | Preserve the parent request and defer source eligibility to reference discovery. | Mapping-row intake. | |
| Mapping branch | Optional Customer Site Number | Retain the HR branch when blank. | A nonblank value is an unsupported request until an approved customer-site resolver contract exists. Retain it only to report the blocker. | Mapping-row intake. | |

Preserve supplied DFF context and values at intake. Derive required global and
context fields from the current batch DFF export; dependency/design validation
owns their eligibility. Normalize flags below; mapping defaults belong to
ora_defaulting_rules.md.

## Field Validation

### Flag Value Normalization

Accept Yes/Y and No/N case-insensitively; serialize the uppercase value below.
Reject other flag values. Normalization adds no defaults or permissions and
does not change optional, clearing, or update-preservation rules. Keep returned
target values unchanged as evidence; do not conceal mismatches.

| Database table | Database column | Affirmative stored value | Negative stored value |
|---|---|---|---|
| FA_LOCATIONS | SUMMARY_FLAG | `Y` | `N` |
| FA_LOCATIONS | ENABLED_FLAG | `Y` | `N` |
| FA_LOCATION_MAPPINGS | ENABLED_FLAG | `Y` | `N` |
| FA_LOCATION_MAPPINGS | SUGGESTION_FLAG | `Y` | `N` |

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Start date is later than end date | Reject the supplied date range; equal dates are valid. | Both dates are supplied. | |
| Explicit combination Enabled value is not Yes, Y, No or N, ignoring case | Request an unambiguous enabled choice without replacing the supplied value. | Combination Enabled is supplied. | |
| Requested operation is not Create or Update | Request an explicit operation decision without replacing the supplied value. | Asset Location create or maintenance. | |
| A labelled physical segment exceeds 30 characters | Reject that segment. Do not apply this limit to an unresolved concatenated multi-segment code. | A physical Segment1 through Segment7 value is explicitly labelled. | |

## KFF Input Representation

Prefer labelled segments; a delimiter is not required at intake. Interpret
concatenated input only after discovering the active structure and delimiter.
Use an undelimited value as one segment only when that structure has one
segment. Deployed metadata determines requiredness, physical columns, and
membership; do not infer these from the supplied text.

SegmentNDescription describes the value-set value, not the location combination.
Never serialize it as an Asset Location CSV field. Retain it with the parent
request for the owning Value Sets workflow. Preserve explicit descriptions and
apply the documented missing-value description default without another prompt.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MAL.VALIDATE_INPUT | decision | 10 | validate_input | valid->MAL.RESOLVE_REFERENCES;invalid->MAL.HANDLE_INPUT | none | stop | Validate supplied identity, flags, dates, formats and required fields for the requested mode. |

## HR Location Mapping Business Input

These are business inputs. Use the inspected target template for CSV headers
and serialization.

| Business Field | Input Handling | Rule Owner |
|---|---|---|
| Parent Asset Location | Supply the complete location code or labelled physical Segment1 through Segment7 values. | Mapping identity in Required Groups; structure and parent resolution in ora_reference_lookups.md. |
| HR Location Code | Supply the exact business code, not the display name or a technical ID. | resolve_hr_location_reference in ora_reference_lookups.md. |
| HR Set Code | Supply the exact reference-data set code together with HR Location Code. | resolve_hr_location_reference in ora_reference_lookups.md. |
| Mapping Enabled | Optional Yes/Y or No/N, case-insensitively. Keep separate from the parent's Enabled state. | Normalization above; omission default in ora_defaulting_rules.md. |
| Customer Site Number | Blank selects the HR branch. | Mapping branch in Required Groups; unsupported customer-site handling in ora_design_enforcement.md. |

### Filled Input Example

Synthetic input for an existing parent or an explicitly requested new parent.
The HR location must exist:

| Segment1 | Segment2 | Segment3 | Segment4 | HR Location Code | HR Set Code | Mapping Enabled | Customer Site Number |
|---|---|---|---|---|---|---|---|
| DEMO_COUNTRY | DEMO_REGION | DEMO_CITY | DEMO_BUILDING | DEMO_HR_OFFICE | DEMO_HR_SET | Yes | |

Example only: discover the target structure and validate all values; do not
copy its segment count, delimiter, or technical identities.
