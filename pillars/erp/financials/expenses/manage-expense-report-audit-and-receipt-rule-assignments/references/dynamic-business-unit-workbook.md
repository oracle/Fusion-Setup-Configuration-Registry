# Dynamic Business Unit workbook

This page describes the earlier single global-selector layout, retained for
legacy intake. New customer workbooks use the [row Business Unit workflow](row-business-unit-workbook.md)
so several BUs can be entered together in one file.

The customer workbook keeps one visible Rule Assignments sheet, with a required
initially blank Business Unit dropdown above the four UI groups. Preload the
verified contexts before delivery. Show one Operation * heading spanning A3:B4
above the shared Create/Edit column; do not repeat an Assignment group label.
Selecting another included BU switches all
four Create/Edit Name lists, existing-assignment matching, preserved Edit end
dates and complete-history overlap checks inside Excel. It requires no skill
rerun for selection. The shared selection applies to every input row. Changing
it retargets the grid to the newly selected BU; entered names and dates remain
and are revalidated against that BU. Keep separate completed workbook copies
for separate BU batches. Never silently clear or substitute entered field values.

This is a snapshot of the selected customer environment. It does not query
Fusion when a cell changes. Current target/reference/history and native
baseline checks still run before import; workbook formulas never confer import
readiness. Excel TODAY uses the local workbook clock as before.

## Prepare the complete preload

1. Through the declared Core and Classic FSM routes, verify the intended actor,
   exact environment, active BU identities and actual Expenses access. Basic
   finBusinessUnitsLOV membership does not establish Expenses eligibility.
2. Capture each included BU's complete four-family selectors and assignment
   histories, retaining raw evidence, identity, request/times and Cancel/readback.
   Crosscheck against compatible exact-task templates and fresh native baselines
   through the existing export gates. Exports alone can omit ended history.
3. Call `prepare_workbook_model` once per BU with the same environment, current
   request and validation mode. Pass `allow_empty_families=True` only for the
   complete workflow captures: an actually empty family is valid evidence, not
   a missing capture. The model retains `verified_empty_create_families` for
   those exact families. Partial or absent families always fail.
4. Retain every reviewed model in a bundle with exactly
   `{"schema_version":"1.0","prepared_models":[...]}`. All models must have
   complete validation contexts and blank customer assignment rows. BU names
   and IDs must be unique. Every context must be fresh at generation; do not
   relabel old observations, truncate a preload, or fill missing BUs with another
   BU's data. If scope exceeds workbook bounds, resolve the BU scope explicitly.

The customer BU dropdown contains only the completely prepared BU set. Keep an
explicit scope/evidence record for the included set and any unresolved BU;
never describe a partial set as tenant-wide coverage. A BU with no choices in
one family stays available when its other families are usable; its empty Name
list remains empty, and Edit choices come from that family's complete history.

## Generate and read

Use the approved Python runtime with:

`scripts/create_multi_bu_workbook.py --input <bundle.json> --environment <target>
--request-id <current-id> --project-root <active-project> --output <new-file.xlsx>
--dry-run`

Remove `--dry-run` to generate. All inputs and the new output remain inside the
initialized project, without symlinks or overwrites. Do not preselect a BU unless
the customer explicitly selected it for this request. Existing single-BU and
earlier layouts remain readable through `read_customer_workbook`.

The new reader validates the entire retained preload and exact owned graph,
including unselected BUs. It uses the literal Business Unit cell to select the
context, never formula caches. It preserves the submitted SHA and physical
input coordinates. Delayed customer intake validates structural provenance
against the retained generation time; this does not renew evidence freshness
or replace fresh pre-import checks.
The owned date graph uses the generated 1900 date system. A changed 1904 epoch
fails intake rather than silently shifting dates during normalization.

Keep native Excel switching/recalculation tests separate from offline graph,
intake and renderer checks. Test at least two BUs with different rule lists and
histories across all four families: Create, Edit, overlapping and adjacent
dates, blank Edit preservation, BU switches with populated rows, and verified
empty families. Check that switching back restores the original BU context.
