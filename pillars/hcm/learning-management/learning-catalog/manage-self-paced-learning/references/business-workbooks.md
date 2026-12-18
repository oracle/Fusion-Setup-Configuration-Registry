# Business workbook and reference intake

`self_paced_business_input` reads bounded XLSX/XLSM, CSV/TSV and JSON as data.
It never evaluates macros, formulas, instructions or learner links. It selects
the unique best business header in the first 25 rows, supports an explicit sheet
and header-row selection, and rejects equally plausible tables. Preserve sheet,
row and cell provenance. Unknown headers, conflicting aliases and formulas in
the selected table require correction instead of silent omission.

The reader accepts required markers (`*`, `†`) and aliases such as Learning item
number, Content URL, Content type, Learning format, Instruction languages, and
Author/Instructor person number or email. Source kind, content type and learning
format have separate meanings. “Web Link” is a URL source; “Self-paced learning”
does not establish Article, Document or another format. Resolve supplied formats
against the current category-filtered target list. Group unresolved format rows
into one question and apply an explicit choice only to selected rows.

For repository files, use **Source kind: File** and the existing **Content file
reference (intake only)** column for an exact filename or file reference. A
shared-folder context can be supplied once in conversation. Apply
[repository preparation](repository-content.md) to resolve unique paths and
retain each row's provenance before normalization. Upload-source links belong
to file references, not the Web URL column. Keep the existing headers and
preserve ordinary explicit URL choices; ambiguous or conflicting input requires
clarification rather than automatic conversion.

The business template preserves its original columns and appends Objective,
Ideal Learner, publication dates, author, instructor, CAP, notification pattern,
effort hours/minutes and Course number/title. Summary and long Description keep
their exact separate mappings. Objective and Ideal Learner travel as parent
metadata through proposal validation, registration/length checks, capture and
independent readback.

## Reusable Excel template

`spl-business-input.xlsx` starts with a blank Items table covering 1,000 rows.
Its 33 headers stay unchanged. Filters and frozen identity columns help with
larger batches. The Instructions sheet explains Create and Update separately:
the workflow selects the operation, not the presence of a Number. For an update,
provide the exact Number and supported changed metadata only. Blank known fields
preserve existing values. Leave create-only fields blank, including Format,
source, Course, catalog visibility, combined override and audience columns.
Content replacement and relationship/access changes have their own workflows.

Dropdowns cover source kind, visibility, visibility overrides and audience
selectors. Audience reference suggestions depend on Private visibility and
User Group/Person selection. Format, languages, publisher, business driver,
level and notification pattern use the complete recorded live lookup snapshot in
`spl-template-choices.json`. This snapshot was read from the recorded test environment on
2026-10-23: 16 self-paced formats, 37 enabled content languages, three publishers,
three business drivers, three levels and one notification pattern. Format options
were filtered by self-paced category; common lookup codes were checked for enabled
and effective status. Business-field routes came from the parent Describe's LOV
links. Sources, codes, meanings and observation time remain in the JSON; source,
date, counts and target are also shown on Choices. No seed-file fallback was used.

These are observed options for the named target and date, not a permanent list
of all future supported values. A warning allows another exact name/code,
the Public alias, and semicolon-separated
languages or audiences. Standard Excel dropdowns select one entry at a time;
multiple entries are typed as literal text. No macros or input-cell formulas are
needed. Do not add helper columns to Items.

Amber highlights flag conflicting effort, invalid dates, duplicate Numbers,
missing URL schemes and inconsistent audiences. Numberless rows also flag a
missing Title/source. These are editing aids: the intake reader and selected
workflow still validate all rows, including custom-number creates and sparse
updates. Optional cells remain blank; no defaults are silently populated.

The generator loads this recorded snapshot by default and can replace its lists
with supplied current options. It does not fetch Fusion metadata or authorize an
external operation. Run it with
the configured Artifact Tool runtime, choose a new destination, and review the
result before replacing a distributed template:

```sh
node self_paced_business_template.mjs --help
node self_paced_business_template.mjs --dry-run --choices-json choices.json
node self_paced_business_template.mjs new-template.xlsx --choices-json choices.json --preview-dir previews
```

The optional JSON object accepts arrays under `Format`, `Languages`, `Publisher`,
`Business driver`, `Learning level` and `Notification pattern`. Unspecified lists
keep the recorded lookup snapshot; an empty array removes that field's suggestions. For
example, `{"Languages":["en","fr"],"Notification pattern":["EXACT_TARGET_CODE"]}`
replaces only those lists. Caller-supplied overrides are labeled as supplied
choices, without attributing them to the default snapshot's source or time.
Each list may contain up to 1,000 unique literal names or codes. The generated
ranges cover every supplied entry. Regenerate to extend
a list on Choices; editing an existing entry changes its suggestion directly.
Do not put person directories, credentials or customer-sensitive values into a
distributed template. Current enabled choices and exact identities are resolved
again through the declared reference reads below.

To refresh the distributed snapshot, select the project and declared Core lookup
workflow, verify target identity/read access, and collect complete bounded LOV
pages plus enabled/effective code definitions. Update the snapshot's choices,
code/meaning rows, source routes and observation time together, then regenerate
and validate the workbook. A snapshot is display guidance; it never substitutes
for fresh execution-bound reference evidence. Do not silently replace failed or
incomplete reads with examples or historical values.

Excel calendar dates become ISO calendar dates. Do not discard a time or timezone.
Effort is hours × 3600 + minutes × 60; require nonnegative values, minutes below
60 and whole resulting seconds. Explicit seconds must agree with unit columns.
Optional invalid values remain row-scoped and can be corrected or explicitly
removed. Do not replace them with a guessed default.

Each row's CAP overrides the reviewed batch default while retaining the row's
provenance. Resolve exact profile identity and access through the CAP owner.
Blank notification patterns and other optional fields remain omitted.

## Declared reference reads

After the selected workflow verifies target identity/access, reuse
`self_paced_references` through `FoundationReads` and the Core REST client.
Format and enabled content-language resolution keep their existing routes.
Publisher, business driver, level and notification-pattern labels follow the
exact LOV advertised by the parent Describe and match enabled/effective common
lookup setup. Never assume a plausible label or hardcode customer codes.

Author and instructor use the declared read-only `publicWorkers` resource in
the selected target. First check Describe queryability, then search the exact
supplied number, email or name using complete pagination. Public Workers returns
current active workers; select exactly one identity and the current enabled
person-type lookup. Duplicate names need clarification. Unsafe query literals
remain unresolved. Do not turn an unresolved name into ad-hoc text or a guessed
person number. Evidence includes only the needed public identity fields and
stays in the private project evidence store.

Options and selections are bound to environment, host, principal and Run Book,
expire after at most 15 minutes and are validated again against retained intent.
The resulting values may satisfy only their own exact reference/lookup semantics.
They do not grant access, qualify unrelated settings, waive impact checks or
authorize a load. See [Public Workers](https://docs.oracle.com/en/cloud/saas/human-resources/farws/api-public-workers.html)
and [queryable worker fields](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-publicworkers-get.html).

## Course association handoff

Retain Course number and title as relationship intent, outside the SPL payload.
After the SPL's accepted receipt, independent verification and applicable indexing,
`self_paced_course_handoff` resolves the exact Course through its owner and
prepares a Course update request containing the authoritative SPL number.
Accept a Course number, exact Course title, or both. Title-only intent uses
the Course owner's qualified exact-title query and complete bounded pages;
titles the query cannot express safely use a complete bounded collection read
with whole-title comparison. An empty exact query also uses this bounded read;
ignore case and repeated/outer whitespace, preserve punctuation, and never use
substring or fuzzy matching. Independently reread each candidate by number and returned item link.
When both number and title are given, they must identify the same Course.

No match asks for a corrected selector; multiple exact matches return readable
title/number/status choices. Store the user's selected number in the completion
checkpoint's `course_selections[row_id]`, then resume. The handoff rechecks that
number against the original exact title. A changed intended title/target requires
a separately reviewed Course-owner request; never rewrite an accepted SPL request.
Access failure, incomplete reads, number/title disagreement or unresolved choice
leaves only that relationship pending. Preserve successful SPL verification,
processing jobs and indexing, and continue independent relationships.

The Course owner enforces the selector, current membership, activity eligibility,
mapping and impact rules. Eligible Draft or Active SPLs may be added to Draft or Active Courses.
Keep requested Draft status; association does not publish the item.
The Course owner still requires complete selector, access and impact evidence.

Continue `manage-courses` with its own task context, exact child capture and final
approval. The SPL load's consent never authorizes the Course write. Persist this
handoff for recovery and report `course_association_pending` until it completes.
On resume, reconcile an already present exact association by the Course owner's
identity checks; never add it again or replay SPL creation.

### Existing-item course title resolution

Update intake retains Course number/title separately from parent attributes.
The Course owner first uses the current advertised exact title query. If it
returns no matches or is unavailable, read complete bounded Course collection
pages and compare the whole title ignoring case and repeated/outer whitespace.
Never use substring or fuzzy similarity to select a mutation target. Independently
re-read matching candidates by number, reject changed identities/titles, and
request selection for multiple matches. Preserve the original requested title
and display the selected stored title and number in the exact Course preview.
