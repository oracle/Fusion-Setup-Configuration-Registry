# Institution Contact Official Types Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Code request | Project and target plus one operation and nonempty records | Block preview | Resolve create, validate, update_code or update_dff | Code validation and maintenance | |
| Read one code | Project and target plus the exact saved LookupCode | Block the read | Resolve one existing code in the complete collection and verify its item GET | Standalone code read | read_official_type_item |
| Code identity | Exact LookupCode. Create and validate also need Meaning | Block the request | Resolve the agreed code and Meaning. Update requires an existing code | All code rows | read_official_type_codes |
| Standard fields | Meaning, Description, EnabledFlag, StartDateActive, EndDateActive, DisplaySequence and Tag | Preserve omitted update fields | Require at least one field for update_code | Standard fields | |
| Lookup type text | update_lookup_type with nonempty lookup_type containing Meaning, Description or both | Block preview | Resolve the intended text on the fixed parent | Lookup type update | resolve_official_type_lookup |
| DFF values | Nonempty dff object keyed by resolved segment API names. Context code can use __FLEX_Context | Block unresolved DFF intent | Resolve values and the unique deployed attributes before preview | DFF intent, required on each update_dff row | read_official_type_dff_metadata |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Exact code | Nonblank text up to 30 characters. Preserve case and existing identity. Block a new code with whitespace and ask for a confirmed replacement with underscores | Every code row | read_official_type_codes |
| Text length | Meaning at most 80 characters, Description at most 240, and Tag at most 150. Supplied text is nonblank and free of control characters. Preserve the supplied text | Standard code fields and supported parent text | |
| Enabled | Accept the exact string Y or N | Supplied EnabledFlag | |
| Effective dates | Accept valid YYYY-MM-DD values. End must be on or after start. Include the other saved date when only one date changes | Supplied dates | read_official_type_codes |
| Display Sequence | Accept whole numbers from 0 through 999999999999999999. Reject fractional or negative values, numeric strings, booleans and overflow. Ask for a whole nonnegative value | Supplied DisplaySequence | |
| Request bounds | Reject duplicate request codes, duplicate requested Meanings, conflicting saved Meanings, unknown fields and mixed operations. A blocked row holds the request | All rows | read_official_type_codes |
| DFF shape and deployment | Accept writable format-only text supported by the resolved schema, the applicable enabled context and all required values. Apply the strictest deployed length. Reject empty values, protected keys and unsupported value sets | DFF intent | read_official_type_dff_metadata |
| Required DFF on create | Check every absent code for required global segments and segments in its resolved enabled context. Use the deployed mandatory indicator or FND_ACFF_IsRequired. Before preview, require supported explicit values or concrete validated deployed defaults. Identify the missing code and field and hold the whole request on any failure | Every new row in create or create validation, including rows without a dff object | read_official_type_dff_metadata |
| Required DFF on context selection | Require a supplied value for each segment marked mandatory or FND_ACFF_IsRequired in the newly selected context. Identify the code and missing field and hold the entire request before any PATCH preview | Each existing code changing from a verified blank DFF context to an enabled context | read_official_type_dff_metadata |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Exact parent is unavailable | Blocked | Resolve the target parent through the selected workflow | resolve_official_type_lookup |
| Code state is incomplete | Blocked | Finish the required collection and item reads | read_official_type_codes |
| Requested DFF is unresolved | Blocked | Read the deployed describe and matching context data | read_official_type_dff_metadata |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| GMS.INSTITUTION_CONTACT_OFFICIAL_TYPES.INPUT | step | 10 | validate_input | valid->GMS.INSTITUTION_CONTACT_OFFICIAL_TYPES.DEFAULTS;invalid->GMS.INSTITUTION_CONTACT_OFFICIAL_TYPES.BLOCKED | none | stop | Validate the selected operation, record shape and field values |
| GMS.INSTITUTION_CONTACT_OFFICIAL_TYPES.ROUTE | decision | 25 | evaluate_result | selected->GMS.INSTITUTION_CONTACT_OFFICIAL_TYPES.PARENT;issues->GMS.INSTITUTION_CONTACT_OFFICIAL_TYPES.BLOCKED | GMS.INSTITUTION_CONTACT_OFFICIAL_TYPES.DEFAULTS | stop | Select the applicable Standard Lookup and DFF phase under Apps Common Lookups |
