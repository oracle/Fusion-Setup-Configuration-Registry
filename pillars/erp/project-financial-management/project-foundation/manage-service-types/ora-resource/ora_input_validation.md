# Service Types Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Code request | Project and target plus one operation and nonempty records | Block preview | Resolve create, validate, update_code or update_dff | Code validation and maintenance | |
| Read one code | Project and target plus the exact saved LookupCode | Block the read | Resolve one existing code in the complete collection and verify its item GET | Standalone code read | read_service_type_item |
| Code identity | Exact LookupCode. Create and validate also need Meaning | Block the request | Resolve the agreed code and Meaning. Update requires an existing code | All code rows | read_service_type_codes |
| Standard fields | Meaning, Description, EnabledFlag, StartDateActive, EndDateActive, DisplaySequence and Tag | Preserve omitted update fields | Require at least one field for update_code | Standard fields | |
| Lookup type text | update_lookup_type with nonempty lookup_type containing Meaning, Description or both | Block preview | Resolve the intended text on the fixed parent | Lookup type update | resolve_service_type_lookup |
| DFF values | Nonempty dff object keyed by resolved segment API names. Context code can use __FLEX_Context | Block unresolved DFF intent | Resolve values and the unique deployed attributes before preview | DFF intent, required on each update_dff row | read_service_type_dff_metadata |
| Explicit native request | Select the documented native package or maintenance operation and its allowed business inputs | Block ambiguous route selection | Resolve the native intent before asking for an export or package | Explicit native maintenance only | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Exact code | Nonblank text up to 30 characters. Preserve case and existing identity. Block a new code with whitespace and ask for a confirmed replacement with underscores | Every code row | read_service_type_codes |
| Text length | Meaning at most 80 characters, Description at most 240, and Tag at most 150. Supplied text is nonblank and free of control characters. Preserve the supplied text | Standard code fields and supported parent text | |
| Enabled | Accept the exact string Y or N | Supplied EnabledFlag | |
| Effective dates | Accept valid YYYY-MM-DD values. End must be on or after start. Include the other saved date when only one date changes | Supplied dates | read_service_type_codes |
| Display Sequence | Accept whole numbers from 0 through 999999999999999999. Reject fractional or negative values, numeric strings, booleans and overflow. Ask for a whole nonnegative value | Supplied DisplaySequence | |
| Request bounds | Reject duplicate request codes, duplicate requested Meanings, conflicting saved Meanings, unknown fields and mixed operations. A blocked row holds the request | All rows | read_service_type_codes |
| DFF shape and deployment | Accept writable format-only text supported by the resolved schema, the applicable enabled context and all required values. Apply the strictest deployed length. Reject empty values, protected keys and unsupported value sets | DFF intent | read_service_type_dff_metadata |
| Required DFF on create | Check every absent code for required global segments and segments in its resolved enabled context. Use the deployed mandatory indicator or FND_ACFF_IsRequired. Before preview, require supported explicit values or concrete validated deployed defaults. Identify the missing code and field and hold the whole request on any failure | Every new row in create or create validation, including rows without a dff object | read_service_type_dff_metadata |
| Required DFF on context selection | Require a supplied value for each segment marked mandatory or FND_ACFF_IsRequired in the newly selected context. Identify the code and missing field and hold the entire request before any PATCH preview | Each existing code changing from a verified blank DFF context to an enabled context | read_service_type_dff_metadata |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Exact parent is unavailable | Blocked | Resolve the target parent through the selected workflow | resolve_service_type_lookup |
| Code state is incomplete | Blocked | Finish the required collection and item reads | read_service_type_codes |
| Requested DFF is unresolved | Blocked | Read the deployed describe and matching context data | read_service_type_dff_metadata |

For a fractional Display Sequence, use the confirmed-integer clarification in the task guidance before planning an operation.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFST.INPUT | step | 10 | validate_input | valid->PJFST.DEFAULTS;invalid->PJFST.BLOCKED | none | stop | Validate the selected operation, record shape and field values |
| PJFST.ROUTE | decision | 25 | evaluate_result | selected->PJFST.PARENT;native->PJFST.NATIVE_INPUT;issues->PJFST.BLOCKED | PJFST.DEFAULTS | stop | Select Apps Common Lookups for ordinary Standard Lookup and DFF requests. Select native only for documented explicit native intent |
