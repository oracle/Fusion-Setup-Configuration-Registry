# Grants Reference Type Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Target context | Bound project ID, initialized project root, Fusion environment and exact setup task from the invoking workflow | GRT.CONTEXT_UNAVAILABLE | Return the missing or conflicting binding to the invoking workflow | All requests | |
| Desired setup values | Name, supplied Description and dates, and original field presence from a natural-language request, document, table or spreadsheet | GRT.MISSING_INPUT | Ask for the genuinely missing business input | Configuration | |
| Name | Nonempty text for each requested definition | GRT.MISSING_INPUT | Ask for the intended Name | Each requested definition | |
| From Date on create | Explicit nonempty calendar date | GRT.MISSING_INPUT | Ask for From Date after a completed lookup confirms absence and creation is allowed | Create | find_grants_reference_type_by_exact_name |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Name format | Require text of no more than 80 characters containing a non-whitespace character. Retain the full supplied string and its original row reference | Each requested Name | |
| Supplied dates | Accept unambiguous calendar dates. Reject an explicitly empty From Date and impossible dates. Ask for clarification when the text can denote more than one calendar date | Date input | |
| Optional date presence | Keep omitted, explicit date and explicit empty To Date separate. Treat an explicitly requested clear as empty. Resolve the intent of a blank in supplied source data when the request is ambiguous | To Date | |
| Description text and presence | Validate supplied text as a string of at most 240 characters. Distinguish omission, explicit blank (including whitespace-only) or null, and nonblank text. Preserve nonblank text exactly | Supplied Description | |
| Requested keys | Return GRT.DUPLICATE_INPUT when a Name repeats. Include every original row reference and stop the affected package, including identical duplicates | Multiple requested rows | |
| Field and context roles | Keep requested restrictions and project, task and language binding as workflow context. Retain per-row field presence and original values | Configuration | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| GRT.INPUT | decision | 10 | validate_input | valid->GRT.BASELINE;issues->GRT.ISSUES | none | stop | Validate the invoking context and independently check requested row shape, Name, presence and supplied dates. Defer create-only From Date requiredness until absence and the applicable restriction are established |
