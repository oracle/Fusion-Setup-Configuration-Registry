# Source Application Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Request | Selected project and target, operation=create, validate or update_dff, nonempty records list | Hold preparation | Supply exact business request; no mixed operations | Every request | |
| Record | Create/validate: exact LookupCode and Meaning; optional Description, EnabledFlag, StartDateActive, EndDateActive, DisplaySequence, Tag and nonempty dff object. update_dff: existing LookupCode and nonempty dff; standard fields are optional equality assertions | Hold the whole batch | Supply missing values without inventing identifiers | Each record | |
| Spaced-code decision | Optional top-level approved_spaced_codes list of exact requested codes retained after explicit user approval; no duplicate, unrelated or space-free entries | Hold only requests with an unresolved spaced-code decision | Strongly recommend the underscore-separated replacement and ask for confirmation; do not offer keeping spaces in the initial nudge. If the user explicitly insists on the exact spaced code, record that decision before populating this list; it does not waive the hold on spaced-code DFF writes | Code contains spaces | |
| Original package context | Exact-task template, populated baseline, complete business snapshot and original business request | Hold preparation | Acquire through the selected workflows | Before an FSM phase only | inspect_source_application_package |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Text | Require nonblank string LookupCode and Meaning, maximum lengths 30 and 80; no uppercase-only or letters/digits/underscore-only restriction; optional Description and Tag are nonblank strings of at most 240 and 150 characters respectively; preserve exact case and text, no truncation | Every row | |
| Whitespace | Strongly recommend underscores instead of spaces and explain that spaces may cause API access/update problems; DFF and Context Segment updates on spaced codes are unsupported by this skill. Ask for confirmation of the underscore-separated suggestion; omit testing/environment details and the keep-spaces alternative from the initial prompt. An exact approved_spaced_codes entry still permits retaining spaces when the user explicitly insists; never silently trim or normalize. Control characters remain unsupported | Code supplied | |
| Flag | Accept exactly Y or N string | Supplied EnabledFlag | |
| Dates | Require valid YYYY-MM-DD calendar dates; when both supplied end must be on or after start, equality allowed | Supplied dates | |
| Display order | For negative or fractional input, guide the user to provide a positive whole number such as 10 or 20 and wait for correction before preview; do not round, take absolute values or default the field. Positive values are skill guidance, not an Oracle ban on negatives. Retain the existing integer 0–999999999999999999 envelope, reject booleans/numeric strings/overflow, and preserve unrequested existing values | Supplied DisplaySequence | |
| Presence | Reject null, blank optionals, controls, unknown properties, audit, parent fields, children other than declared dff, and mixed operations | Every row | |
| Cardinality | Nonempty records list with unique exact codes; any malformed record blocks the batch | Every request | |
| Integration context | If supplied, require originating system and exact code owner agreement | Integration use | |
| Spaced-code DFF availability | DFF/Context Segment writes on spaced codes are unsupported by this skill, even with keep-spaces approval. Hold the whole request before any base creation or submission; ask for a replacement for a new code and never rename an existing code. Exact matching DFF values may return a read-only no-op | A spaced row would require DFF changes | |
| DFF shape | Nonempty object keyed by exact resolved segment API names; writable text values and context code only, no null/blank clears or display/identity keys | DFF intent present | inspect_source_application_dff_metadata |
| DFF metadata | Validate writable status, string type, strictest deployed length, format-only text value set and required fields; enabled exact context with matching describe; reject unknown types/value sets and switching an existing nonblank context before any phase | Every supplied DFF value | inspect_source_application_dff_metadata |
| DFF field intake | Resolve unique API name or UI label; ambiguous/missing field or value blocks, never discard it or infer FSM from a keyword alone | Natural-language DFF request | inspect_source_application_dff_metadata |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Parent cannot be read | Blocked | Restore exact-parent evidence | resolve_source_application_parent |
| Code collection cannot be read completely | Unknown | Complete reference reads before preparing | inspect_source_application_codes |
| Native originals or captured sources mismatch | Blocked | Resolve exact-task schema and original-source mismatch for FSM only | inspect_source_application_package |
| DFF metadata or context evidence missing | Blocked | Resolve actual target schema and context before any phase | inspect_source_application_dff_metadata |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SRCAPP.INPUT | step | 10 | validate_input | valid->SRCAPP.DEFAULTS;invalid->SRCAPP.ISSUES | none | stop | Validate the full request, give the strong spaced-code nudge, resolve user decisions and DisplaySequence guidance, and retain DFF intent; block spaced-code DFF writes under this skill's spaced-code DFF hold before any creation; no writes |
| SRCAPP.ROUTE | decision | 25 | evaluate_result | selected->SRCAPP.PARENT;issues->SRCAPP.ISSUES | SRCAPP.DEFAULTS | stop | Select declared route from resolved DFF intent and original record count before external work |

## Route Selection

| Condition | Selected Route |
|---|---|
| No actual DFF/context change intent | FSM regardless of count |
| DFF intent and exactly one original record | REST for entire record operation |
| DFF intent and more than one original record | FSM_THEN_REST; native creation then separate REST DFF phase |
| A spaced code would require DFF/context writes | Unavailable through this skill; hold the whole request, retain intent and obtain a replacement for a new code |
| Unresolved DFF intent | Hold input; never strip fields to select FSM |

## Oracle Evidence and Guidance Boundary

Verified 12 November 2026 against 26D, the latest relevant public topics accessible
during review; the corresponding 27A overview was unavailable.

- [Overview of Lookups](https://docs.oracle.com/en/cloud/saas/applications-common/26d/facia/overview-of-lookups.html) recommends avoiding spaces and using underscores. This skill permits a user-approved departure; it does not promise server acceptance of every identifier.
- [File Format for Importing Lookups](https://docs.oracle.com/en/cloud/saas/applications-common/26d/facia/file-format-for-importing-lookups.html) includes mixed-case and lowercase lookup codes. Its pipe-delimited import is a separate mechanism, not this skill's native FSM ZIP specification.
- [Standard Lookup Code API](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-http-servername-fscmrestapi-resources-11.13.18.05-standardlookups-lookuptype-child-lookupcodes-lookupcode-patch.html) defines LookupCode as a non-null string of at most 30 characters without an uppercase pattern, and DisplaySequence as a nullable integer/int64 with 18-digit precision. Fractions do not conform to that API contract. No nonnegative minimum is specified; recommending a positive replacement for a negative is the requested skill policy, not an Oracle requirement.
