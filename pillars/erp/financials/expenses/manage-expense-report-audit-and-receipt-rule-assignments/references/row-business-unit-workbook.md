# Business Unit per assignment row

Generate new customer workbooks with `scripts/create_row_bu_workbook.py`.
Keep one visible Rule Assignments sheet. Operation * and Business Unit * head
columns A and B, each merged over rows 1..2. Four FSM family headings occupy
C:E, F:H, I:K and L:N in row 1, with Name *, Start Date * and End Date in row 2.
All editable inputs in rows 3..502 start blank. There is no global BU selector,
additional selection tab, introductory prose or redundant Assignment heading.

Each row uses its own exact Business Unit and Create/Edit Operation. Its four
Name dropdowns switch to that BU's current Create choices or complete saved
Edit names. Populate any applicable family groups. Use another row for another
BU or operation. Changing a row's BU retains entered fields and revalidates
them; other rows retain their independent contexts. A selected rule value is
never silently replaced or treated as proof that it is valid for a changed BU.

## Preparation and generation

Retain the existing per-BU governed preparation: current target/actor, exact
active identity, actual Expenses access, complete four-family selectors/history,
unambiguous full-year dates, Cancel/readback and compatible fresh native
baselines/templates. Prepare one blank model per included BU through
`prepare_workbook_model`. Explicitly captured empty families remain empty.
Combine all included models in the exact bundle
`{"schema_version":"1.0","prepared_models":[...]}`. Never fabricate, relabel,
truncate or substitute missing evidence. The same environment, current request
and validation mode must bind all models; every capture must be fresh at the
actual generation clock. Existing bounds and no-follow/new-output paths apply.
Combined retained history is bounded at 10,000 records. Exceeding that bound
requires an explicitly resolved smaller complete scope; never truncate history.

Run `create_row_bu_workbook.py --input <bundle.json> --output <new-file.xlsx>
--environment <target> --request-id <current-id> --project-root <project>
--dry-run`, then remove `--dry-run` to generate. There is no global preselection
option. The BU dropdown contains only the fully prepared BU set, not an assumed
tenant-wide catalog. Data is a snapshot; changing a cell does not call Fusion.

## Validation and intake

The owned `FSCR_ROW_BU_V1` layout retains all per-BU models, literal source
tables and hashes in veryHidden MultiBUData. ValidationData uses each row's
exact BU index. Matching, duplicate keys, input overlaps, saved-history overlaps
and proposed Edit replacements include BU and family. Equal dates across
different BUs are allowed. Blank Edit End preserves the matched BU's saved
finite or open end. Classic current-date and ended-row rules remain applicable.
Required markers, peer missing/invalid colors and fixed field-specific Stop
alerts remain; normal skill errors explain actual conflicting periods.

Public intake validates every retained model and the exact owned graph before
mapping any row. Native shared-formula storage uses the reviewed runtime guard;
cached values never supply business data or readiness. Each literal known BU
partition is materialized privately at the same physical rows for the existing
strict horizontal reader and policy checks, then combined. Missing BU remains
a question at B of that row. An optional caller BU is an assertion only: it
cannot fill blank cells, filter other BUs or override a literal selection.
Original submitted SHA and physical coordinates remain in all evidence.

Results expose used `business_units` and per-BU `reference_contexts` and
`validation_contexts`. Validate the complete workbook before a family filter;
keep every unresolved question. At pre-import, refresh every used BU through
the declared workflow and recheck its policies with its exact fresh context.
Assemble the requested BU/family history union for the existing native candidate
helper. Do not relax single-BU model/policy guards or include unrelated history.
The existing candidate helper supports multiple BUs in one family package;
families retain their separate owning tasks and overlapping-package refresh
requirements. Import approval and publication are separate from this workbook.

Keep older global-selector, inline, horizontal and four-tab inputs readable.
Native tests must cover simultaneous different BUs, a changed BU on only one
populated row, all four Create/Edit choices and date rules, equal cross-BU
periods, same-BU inclusive conflicts, blank Edit preservation and Cancel behavior.
Test private copies, preserve the customer's file and distinguish offline/native
results from Fusion Create/Edit or release qualification.
