# Transaction Calendar Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Operation and identity | Explicit create, update or verify operation; transaction calendar name | Ask for missing intent or identity; never derive a production name from an example | Collect one exact name and requested changes | Always |  |
| Date exceptions | Actual calendar date and explicit business-day Yes/No for every requested exception | Ask for the missing date or flag | Accept unambiguous ISO dates; clarify ambiguous locale dates | Date changes requested |  |
| Date initialization scope | Complete explicitly approved date collection or inclusive interval; otherwise a qualified application-derived coverage contract | Ask for intended coverage or stop until application coverage is established; never assume a current year | Generate every real Gregorian date in the approved interval, derive its weekday/workweek flag, then apply explicit exceptions. This defines child rows, not a UI/API generation parameter | Complete calendar creation or date initialization |  |
| Definition security | Approved enable-definition-access-set-security Yes/No decision or qualified target policy | Ask for the policy decision when no qualified value exists; never copy a diagnostic value or another calendar's setting | Serialize the approved decision as SecurityFlag Y/N. Preserve existing value on ordinary updates; new security-policy changes are outside the qualified update scope | Create or an explicitly separately scoped policy decision |  |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Name | Require nonblank text of at most 25 characters, corroborated by the published data model and accepted native boundary case. Preserve case/internal spaces; clarify leading/trailing whitespace instead of silently renaming | Create and identity input |  |
| Description | Optional text, at most 240 characters. Native boundary and Unicode/quoted/multiline cases were accepted. Preserve explicit text using UTF-8 CSV parsing/writing; arbitrary multibyte boundaries are not exhaustively qualified | Supplied description |  |
| Business weekdays | Accept a distinct subset of the seven named weekdays or seven explicit Yes/No flags; reject unknown weekday names, duplicate conflicting values, booleans disguised as strings and incomplete explicit seven-flag objects. An omitted workweek differs from an explicit empty selection | Create |  |
| Dates | Require a real Gregorian date without a time component. Reject impossible dates, conflicting duplicate exceptions and an inconsistent user-supplied day of week. Derive the weekday from the actual date rather than trusting a supplied label | Date exceptions |  |
| Unknown fields | Reject unverified attributes, accounting-calendar ownership IDs, invented start/end generation parameters, audit columns, unapproved security-policy changes and DFF values until their task contract is established. Explicit approved child-date coverage is separate from a UI generation parameter | Any supplied extra input |  |
| Import mapping | A successful target template establishes GL_TRANSACTION_CALENDAR.csv and ORA_GL_TRANSACTION_CALENDAR_DATE.csv. Preserve every column/order. Populate parent Name, all seven Mon/Tue/Wed/Thu/Fri/Sat/SunBusinessDayFlag values and SecurityFlag as explicit Y/N decisions; blanks failed. Child linkage is GL_TRANSACTION_CALENDAR.Name; serialize TransactionDate as ISO YYYY-MM-DD, matching DayOfWeek MON/TUE/WED/THU/FRI/SAT/SUN and BusinessDayFlag Y/N. Explicit bounded initialization had an additional successful BOSS comparison without browser access. Require approved coverage/security inputs; there is no assumed automatic range or security default. Rename and configured DFF serialization are unsupported, not guessed from SQL names | Supported package construction |  |
| Child date coverage | Distinguish definition creation, complete initialization and exception changes. A parent-only import can process successfully with no dates. Validate every intended date in the source before upload; sparse sources produce sparse scope. Later exception-only changes require an established baseline. Confirm from reviewed native success/error-free logs; additional BOSS checks are requested or issue-driven | Create, initialization and date changes |  |
| CSV and metadata | Use a CSV parser/writer, exact metadata-declared headers and UTF-8 as supported by the source package. Validate unique headers, row width, logical keys, valid dates and exact parent-child linkage. Reject duplicate ZIP members, unsafe paths, malformed XML and DTD/entity declarations | Every package |  |
| Template lifecycle | A run without explicit compatible template context must acquire a fresh same-target task template-only export. Retain the pristine ZIP and unchanged ASM_SETUP_CSV_METADATA.xml bytes. Later requests may reuse that exact template only with explicit provenance and task, target, release/schema and checksum validation. An explicit fresh-export request always acquires a new template. A populated full export is reference evidence, never the create template | Before a new package/preflight |  |
| Input isolation | Import only the requested calendar and explicitly requested changes. Never clone an existing calendar, its identifiers, holidays, security policy or DFFs as a new definition | Create |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TC.INPUT | step | 10 | validate_input | success->TC.LOOKUPS;failure->TC.RETURN_ISSUES | none | stop | Always; apply source rows for the requested operation |

## Evidence

The published [26A parent table](https://docs.oracle.com/en/cloud/saas/financials/26a/oedmf/gltransactioncalendar-16918.html)
corroborates name length 25 and description length 240; newer exact table topics
were unavailable during research. Native tests accepted those ASCII boundaries,
Unicode description text and quoted/multiline CSV text. All 128 explicit weekday
definitions were accepted; individual/all-weekday blanks and blank security
failed mandatory-attribute validation. Both explicit security values persisted.

Qualified BOSS reads matched immutable submitted CSV parent values and the
checked date scopes. A definition-only native control had zero dates; explicit
bounded initialization for both security values then produced every intended
date/weekday/flag through BOSS. Do not infer that native success creates rows
omitted from the source. Application-default coverage remains unqualified;
visible public period LOV bounds did not match an observed calendar boundary.
Require explicit intended coverage or a qualified application contract.

Data Loader/FSM terminal success with all intended rows processed and no errors,
after reading its logs, is valid confirmation. BOSS readback is additional when
requested or needed to resolve an issue. Never verify through task UI/browser.
