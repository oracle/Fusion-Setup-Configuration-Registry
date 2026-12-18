# Manage Invoice Formats Reference Lookups

No public direct REST CRUD route is selected. Prefer current reference values through the approved task export/read workflow. Use the local seed fallback below when current values cannot be accessed. A failed or incomplete read is not evidence of absence.

## Lookup Operations
| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_invoice_format_type | Create or update preparation | Requested InvoiceFormatType | Approved current task export/read | LookupCode, Meaning, EnabledFlag, dates | Exact enabled PJB_INVOICE_FORMAT_TYPE code | Code and display meaning | Stop; never invent code |
| resolve_existing_invoice_format | Create name availability or Update identity | Requested Name | Completed current task setup-data export with verified target and full format-name coverage | Header and detail rows, including inactive formats | Exact Name; accept a header-only data export as a complete empty baseline when its coverage is verified | Name availability on Create or exact existing identity and details on Update | Zero matches permits explicit Create; an existing match blocks Create. Update requires exactly one existing header. Missing, partial or denied evidence blocks either check |
| resolve_invoice_group | Header preparation | Format Type and requested InvoiceGroupName | Approved current task export/read or assisted grouping selector read below | InvoiceGroupId, Name, GroupTypeCode, InvoiceFormatType; record IDs only when exposed | Exact Name within selected Format Type | Exact native group name and confirmed type where required | Zero or multiple reference matches stop; an eligible group may be reused by different Invoice Format names |
| resolve_invoice_group_column | Detail validation | Selected group and requested column name | Approved current task export/read or assisted grouping selector read below | Column ID, group ID, Name, ColumnCode; record IDs and codes only when exposed | Exact Name within selected group | Exact native column name and visible eligibility evidence | Zero or multiple reference matches stop; an eligible column may be reused by different Invoice Format names |

## Local seed fallback

[Invoice Format seed catalog](../references/invoice-format-seed-catalog.json)
contains the shipped 26D format types, grouping options, group types, and
column names and codes. Use it for reference resolution when the approved
target workflow cannot supply the current choices and there is no observed
target conflict. A complete target result takes precedence, including an exact
choice it shows as absent or ineligible. A missing or ambiguous catalog entry
requires current target evidence.

Match the enabled format type by code, the group by exact name within that
type, and each column by exact name within that group. Apply the same Receiver
Project and internal non-INVOICES rules using the seed codes and group type.
The catalog supplies reference names and relationship evidence for preparation.
Runtime IDs, target package compatibility, and saved-state evidence still
come from their owning workflows.

To validate with the fallback, pass `reference_read_outcome` with
`status: "unavailable"`, a nonblank `reason`, and the scope, `observed_at`,
and `observation_refs` described below. Record this outcome only after the
approved reference workflow establishes that the current choices cannot be
read. Record `status: "conflict"` if current evidence identifies a conflict.
The validator stops on a reported conflict. Missing current evidence by itself
does not qualify for fallback. The `product_seed_catalog` receipt retains
the unavailable outcome and binds the catalog release, ADE label and SHA-256
to the exact lookup scope.
Keep this evidence with the proposal and check it against the final archive
during Task Hook evaluation.

## Assisted grouping selector read

Use the **Manage Invoice Formats** Setup and Maintenance page in the selected
Fusion environment. This route authorizes reading the visible controls in a
temporary, unsaved format row. Open a clean task editor, choose the requested
Format Type and Customer/Internal invoice flags, and inspect the Grouping
Option list. Clear search filters or complete an exact search and check all
matching pages. Select the exact unique option and inspect the Grouping
Column or Field Name list from a temporary detail row. Confirm the visible
format type, invoice flags and selected group when observing the column list.
Cancel the draft and verify that it was discarded. No Save, Save and Close,
or UI execution is part of this read. Keep import and status with Data Loader.

Record only the visible values, the observed HTTPS origin, selected project
and task, offset-aware observation time, whether the matching lists were fully
examined, and references to retained observations. If the UI cannot open the
scoped lists, the matching set is incomplete, or the draft cannot be confirmed
discarded, the read is incomplete. Never obtain reference data from unrelated
saved rows, browser state that is not shown in the UI, or guessed endpoints.

The native files take group and column names. One exact selectable option
inside the confirmed scope can qualify each of those names even when the UI
does not expose their numeric IDs. For an internal non-INVOICES format,
independent current evidence must also show the exact group's `CONTRACT LINE`
type; a name containing “Contract Line” is insufficient. Such formats require
the exact **Contract Line** detail in the scoped list. If the selector only
shows names, the exact English **Text** and **IC Receiver Project Number/Name**
labels identify their corresponding rules. Record codes when visibly available.
For another UI language, require the actual codes when interpreting these
special columns. If a displayed name cannot be tied to the exact native name,
stop before package preparation.

From the project workspace workflow, register the observed evidence and pass
the request and evidence on standard input. The validator writes its receipt
to standard output. Check that the validated header and detail scopes still
match the final immutable FSM archive during Task Hook evaluation.

```text
python scripts/validate_grouping_selection.py < project-artifact.json
```

Pass `project_id`, `target_origin`, `header`, and `details` using native
property names in the header and detail rows. Each evidence object repeats the
exact scope using `project_id`, `target_origin`, `task_code`, `format_type`,
`customer_invoice_flag`, `internal_invoice_flag`, and `selected_group`.
Include `observation_refs` pointing to retained evidence and an offset-aware
ISO 8601 `observed_at` within the last 24 hours. The receipt retains both
fields. Future timestamps are rejected.

Pass normalized reference choices from the approved workflow in `approved_read`
and assisted observations in `selector`. Both include `groups_complete` and
`columns_complete` set to true and `groups` and `columns` lists with exact
native `name` fields. Supply `group_type` where the business rules require it.
Approved export/read columns require `code`. Selector evidence also needs
`draft_discarded` set to true and a `ui_language`. A selector column needs a
`code` when the selector language is not English.

When both current sources are supplied, both must validate and their observed
codes and group types must agree wherever both supply a value. The receipt
uses the approved export/read result and retains the selector observation time
and references. Current evidence takes precedence over an unavailable outcome.
A supplied current result with a missing or ambiguous choice blocks resolution.

## Lookup Execution Rules
| Situation | What Happens |
|---|---|
| Format Type | Accept only EVENTS, INVOICES, LABOR, or NON LABOR. |
| Receiver columns | Offer IC RECEIVER PROJECT NUMBER and IC RECEIVER PROJECT NAME only when CustomerInvoiceFlag is N and InternalInvoiceFlag is Y. |
| Reference reuse | Do not treat reuse of a resolved Grouping Option or Grouping Column by a differently named Invoice Format as a duplicate. Header uniqueness is evaluated by Invoice Format Name. |
| Exact matching | Preserve exact code/name punctuation; partial names are not matches. |
| Reference read unavailable | Apply Local seed fallback when eligible. Stop for unresolved or conflicting choices. |

## Task Nodes
| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJBIF.FORMAT_TYPE | step | 30 | reference_lookup | resolved->PJBIF.INVOICE_GROUP;failure->PJBIF.ISSUES | PJBIF.DEPENDENCIES | stop | Valid request |
| PJBIF.INVOICE_GROUP | step | 40 | reference_lookup | resolved->PJBIF.GROUP_COLUMN;failure->PJBIF.ISSUES | PJBIF.FORMAT_TYPE | stop | Valid request |
| PJBIF.GROUP_COLUMN | step | 50 | reference_lookup | resolved->PJBIF.DEFAULTS;failure->PJBIF.ISSUES | PJBIF.INVOICE_GROUP | stop | Valid request |

## Empty format baseline and reference evidence

Keep the Invoice Format baseline separate from grouping reference evidence.
A completed data export with no saved headers or details can establish that
the target has no formats. Its empty rows do not describe the available
Grouping Options or Columns. Populate the validator's `approved_read` only
with actual scoped grouping reference observations. If the export does not
expose those choices, use a qualified selector observation, or use the local
seed catalog after the approved reference workflow records an eligible
unavailable outcome. A complete grouping reference read showing an exact
choice absent or ineligible still blocks that selection.
