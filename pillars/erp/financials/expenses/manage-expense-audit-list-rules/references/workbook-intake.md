# Customer workbook

Use for an explicit manual-configuration request, a supplied workbook, or a
customer-requested editable review. A supplied CSV is identified automatically
by [the skill's input step](../SKILL.md#identify-the-supplied-data) and follows
[CSV migration intake](ebs-migration-intake.md) directly to the normal FSM
design/import flow. Do not ask the customer to choose EBS or Fusion or require
a workbook round trip for complete CSV data.

## Prepare before customer entry

For the selected workbook request, collect Currencies
from the selected environment and produce the workbook:

```text
python scripts/prepare_customer_workbook.py --environment <selected-environment> --properties <selected-profile> --project-root <project> --output <project>/artifacts/<new-customer.xlsx>
```

The Python standard-library helper
uses the declared core REST client, verifies the profile/environment, retrieves
complete pages and saves original responses in project exports. It supplies a
fresh catalog to the generator. Add `--input <saved.xlsx>` to preserve customer
entries. Invalid entries return cell-specific errors without creating a
replacement workbook or discarding records.

The Currency list is required before customer delivery. Authentication, privilege,
transport, empty-list, ambiguity or pagination failures stop preparation with
the specific lookup problem. Do not ask the customer to fill missing reference
choices manually, silently reuse a different environment, or deliver the blank
authoring asset as a prepared customer workbook. No master data is created.

The low-level `create_workbook.py --offline-starter` option maintains the empty
reusable authoring asset only. Customer execution uses the environment helper.
Both scripts support `--help` and `--dry-run`.

## Layout and values

The single Audit List Rules tab has one short instruction line, column labels
in rows 2–3, and 500 input rows starting at row 4. The FSM heading
Allowable Total Monthly Amount of All Expense Reports spans Currency and
Amount below it; all other headings span the two header rows. Use the exact FSM UI field
labels, light grid formatting, dropdowns and no title banner, section bands
or frozen panes. Repeated UI captions remain unchanged in this plain grid.
Use thin grey borders around every input cell and around each heading, with
no internal divider through the merged Currency/Amount parent heading. This
is the default generator layout for both Fusion input and EBS review workbooks,
and the shipped blank template must match it.
There are no Selected columns. Entering any value in a criterion enables it.
For Create, supply every field for that criterion; leave all fields blank to
leave it disabled. For Edit, blank fields and untouched criteria keep their
existing values, including the enabled state. A partial edit changes only its
entered values and enables that criterion; remaining values come from the
fresh baseline through the existing validation workflow. Blanks never disable
or clear a criterion. Explicit disabling is outside this workbook flow.
Keep only the existing Create/Edit actions and four FSM criteria. Environment
names and URLs stay in project evidence and reference catalogs.

Currency precedes the monthly amount and uses environment-provided code/name
choices. Each criterion retains its own days-on-audit-list field. Positive
number checks and exact Currency validation remain in place. Days and counts
use positive whole numbers in the customer workbook to mirror UI converters;
monthly amounts may contain decimals. This does not change the separate
BigDecimal FSM import contract. Native validation blocks invalid typed values,
and conditional formatting flags invalid pasted values and missing Create
dependents. The parser independently rejects invalid entries before handoff.
Currency cells in the portable authoring template accept blanks only until the
environment preparation helper loads their choices. Source-provided EBS/Fusion
values are populated; no numeric or Currency default is invented. The parser rejects
pasted invalid values independently of Excel formatting. Source models that
explicitly disable a criterion during Edit cannot be represented by this input
grid and must fail before workbook generation, without silently dropping the
change. Earlier workbooks with explicit criterion selections remain readable.

Business Unit assignments are outside this skill scope. Older two-sheet
workbooks are rejected with a scope message; preserve the original and transfer
only reviewed rule entries into a new rules-only workbook. No assignment input
is silently discarded.

## Reference contract

The catalog binds the exact task/environment and timezone-aware `captured_at`
within one hour, with `complete=true`. Currencies have unique code, name,
evidence and monetary/enabled Y/Y flags. No Business Unit catalog is requested
or required. Coverage means the complete collection returned to that user.

After customer entry, refresh stale references and run:

```text
python scripts/intake_workbook.py <saved.xlsx> --references <fresh-catalog.json> --environment <selected-environment> --output <new-intake.json> --design-output <new-design.json>
```

Any issue rejects the entire workbook with no design output. Unknown columns,
excess rows, formulas, duplicate identities, missing dependents,
and off-list choices cannot release partial import rows. Reparse the complete
corrected workbook. Blank workbooks produce no design file.

The parser also reads earlier rules-only workbooks with headers in row 4 and
entries starting at row 5, including their longer labels/order and Update action.
Both layouts produce the same source-backed design. Never discard entries when
refreshing an earlier workbook.
The existing normalizer, fresh baseline, package checks and current Run Book/
Data Loader preview and approval remain mandatory.

## Customer conversation

Deliver the prepared workbook, identify specific missing/invalid entries,
display the governing load preview and report the observed outcome. Explain a
limitation only when it affects the current choice or action. Keep developer
evidence and source detail in project artifacts. Do not append optional
suggestions or new scope proposals.


## Reverse-update preparation

The offline adapter's `rollback` command requires original and freshly exported
current packages plus the validated forward blueprint. It restores only fields
named by that blueprint and preserves unrelated current fields and metadata.
If a changed field has drifted to a third value, reconcile the current state
before preparing a reversal. An already restored field is safe to retain.

Forward reference evidence is never copied into the reverse blueprint. When
restoring Currency, independently verify the restored exact code through the
normal governed reference step. Supply a new JSON array of the resulting
prerequisite items with `--rollback-prerequisites <file.json>` (the `items`
array from `validate_currency.py`'s receipt). Keep the original receipt as
independent evidence; never relabel a forward-code receipt. Missing or
mismatched restored-code evidence blocks preparation before reversal outputs
are written. Use the normal fresh-baseline, immutable-preview and Data Loader
approval gates for any later reverse-update import.
