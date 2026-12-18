# Source Application Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Code read | Selected project and target, operation=read_code and exact existing LookupCode | Hold the read | Supply one exact saved code and preserve its case and spaces | Standalone code read | |
| Code request | Selected project and target, operation=create, validate, update_code or update_dff, nonempty records list | Hold preparation | Supply exact business request; no mixed operations | Code requests | |
| Lookup type request | Selected project and target, operation=update_lookup_type and nonempty lookup_type object containing Meaning, Description, or both | Hold preparation | Supply the requested lookup type text. Reject any code records, extra operation inputs or fields inside lookup_type | Lookup type update | |
| Record | Create/validate: exact LookupCode and Meaning; optional Description, EnabledFlag, StartDateActive, EndDateActive, DisplaySequence, Tag and nonempty dff object. update_dff: existing LookupCode and nonempty dff; standard fields are optional equality assertions | Hold the whole batch | Supply missing values without inventing identifiers | Each record | |
| Standard code update | Existing exact LookupCode and at least one of Meaning, Description, EnabledFlag, StartDateActive, EndDateActive, DisplaySequence or Tag | Hold the whole batch | Supply the current code and only the requested standard field values | update_code | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Text | Require nonblank string LookupCode and Meaning, maximum lengths 30 and 80; no uppercase-only or letters/digits/underscore-only restriction; optional Description and Tag are nonblank strings of at most 240 and 150 characters respectively; preserve exact case and text, no truncation. Reject ASCII control characters U+0000 through U+001F and U+007F in standard text | Each code row | |
| Lookup type text | Require nonblank strings without control characters. Meaning is limited to 80 characters and Description to 240. Omit text that should be preserved. Reject null or blank values | Lookup type update | |
| Whitespace | For an absent code containing whitespace, hold the whole request and ask the user to confirm an underscore-separated replacement. Preserve literal case and existing code identity. Reject control characters | New code or exact existing-state comparison | |
| Flag | Accept exactly Y or N string | Supplied EnabledFlag | |
| Dates | Require valid YYYY-MM-DD calendar dates. When both are supplied, end must be on or after start. For a date update compare the requested date with the other saved date if omitted. Equality is allowed | Supplied dates | inspect_source_application_codes |
| Display order | For negative or fractional input, guide the user to provide a positive whole number such as 10 or 20 and wait for correction before preview; do not round, take absolute values or default the field. Positive values are skill guidance, not an Oracle ban on negatives. Retain the existing integer 0–999999999999999999 envelope, reject booleans/numeric strings/overflow, and preserve unrequested existing values | Supplied DisplaySequence | |
| Presence | Reject null, blank optionals, controls, unknown properties, audit, parent fields, children other than declared dff, and mixed operations | Every row | |
| Cardinality | Nonempty records list with unique exact codes; any malformed record blocks the batch | Code requests | |
| Integration context | If supplied, require originating system and exact code owner agreement | Integration use | |
| Spaced-code DFF availability | Compare DFF intent with the existing saved value. Hold the whole request if a DFF or context write would be needed on a spaced code | DFF intent on an existing spaced code | inspect_source_application_codes |
| DFF shape | Nonempty object keyed by exact resolved segment API names; writable text values and context code only, no null/blank clears or display/identity keys. Reject ASCII control characters U+0000 through U+001F and U+007F in DFF text | DFF intent present | inspect_source_application_dff_metadata |
| DFF metadata | Validate writable status, string type, strictest deployed length, format-only text value set and required fields; enabled exact context with matching describe; reject unknown types/value sets and switching an existing nonblank context before any phase | Every supplied DFF value | inspect_source_application_dff_metadata |
| Required DFF on create | Check every absent code for required global segments and segments in its resolved enabled context. Use the deployed mandatory indicator or FND_ACFF_IsRequired. Before preview, require supported explicit values or concrete validated deployed defaults. Identify the missing code and field and hold the whole request on any failure | Every new row in create or create validation, including rows without a dff object | inspect_source_application_dff_metadata |
| Required DFF on context selection | Require a supplied value for each segment marked mandatory or FND_ACFF_IsRequired in the newly selected context. Identify the code and missing field and hold the entire request before any PATCH preview | Each existing code changing from a verified blank DFF context to an enabled context | inspect_source_application_dff_metadata |
| DFF field intake | Resolve unique API name or UI label; resolve ambiguous or missing fields and values before proposing writes | Natural-language DFF request | inspect_source_application_dff_metadata |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Parent cannot be read | Blocked | Restore exact-parent evidence | resolve_source_application_parent |
| Code collection cannot be read completely | Unknown | Complete reference reads before preparing | inspect_source_application_codes |
| DFF metadata or context evidence missing | Blocked | Resolve actual target schema and context before any phase | inspect_source_application_dff_metadata |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SRCAPP.INPUT | step | 10 | validate_input | valid->SRCAPP.DEFAULTS;invalid->SRCAPP.ISSUES | none | stop | Validate the mutually exclusive standalone code read, lookup type update and code maintenance shapes. For code maintenance apply DisplaySequence guidance and retain DFF intent. Send valid requests to Apps Common Lookups for resource preflight at the selected handoff |
| SRCAPP.ROUTE | decision | 25 | evaluate_result | selected->SRCAPP.PARENT;issues->SRCAPP.ISSUES | SRCAPP.DEFAULTS | stop | Select the Apps Common Lookups lookup type or code operation and any DFF phase from the resolved request |

## Route Selection

| Condition | Selected Route |
|---|---|
| Standalone read of an existing code | Apps Common Standard Lookups exact code GET with the documented read-only retry |
| Create without DFF or context values | Apps Common Standard Lookups REST for absent codes, regardless of count |
| Create with DFF intent | REST for any record count. One staged approval for the creates and DFF values; independently verify all saved bases before DFF PATCH |
| Explicit DFF update on existing codes | REST for any record count, subject to the spaced-code DFF write limit |
| Explicit standard-field update on existing codes | Apps Common Standard Lookup code REST for the exact existing records |
| Explicit lookup type Meaning or Description update | Apps Common Standard Lookup type update for PJF_PM_PRODUCT_CODE |
| New code contains whitespace | Hold the whole request and ask for an underscore-separated replacement |
| Existing spaced code requires a DFF or context write | Hold the whole request and preserve the exact existing code |
| Unresolved DFF intent | Hold input until the DFF intent is resolved |

## Oracle Evidence and Guidance Boundary

Verified 12 November 2026 against 26D, the latest relevant public topics accessible
during review; the corresponding 27A overview was unavailable.

- [Overview of Lookups](https://docs.oracle.com/en/cloud/saas/applications-common/26d/facia/overview-of-lookups.html) recommends avoiding spaces and using underscores. The task requires a space-free identifier for new codes.
- [Standard Lookup Code API](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-http-servername-fscmrestapi-resources-11.13.18.05-standardlookups-lookuptype-child-lookupcodes-lookupcode-patch.html) defines LookupCode as a non-null string of at most 30 characters without an uppercase pattern, and DisplaySequence as a nullable integer/int64 with 18-digit precision. Fractions do not conform to that API contract. No nonnegative minimum is specified; recommending a positive replacement for a negative is the requested skill policy, not an Oracle requirement.
- [Standard Lookup Type API](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-http-servername-fscmrestapi-resources-11.13.18.05-standardlookups-lookuptype-patch.html) lists writable Meaning and Description text limited to 80 and 240 characters respectively. This task accepts nonblank values for those two fields on the existing Source Applications lookup type.
