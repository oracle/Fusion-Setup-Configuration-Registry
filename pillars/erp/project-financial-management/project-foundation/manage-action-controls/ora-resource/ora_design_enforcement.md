# Action Control Design Enforcement

The business rule is a restriction, not a permission grant. The selected FSM route uses the packaged delivered/native profile and fresh target-bound originals. Every run must pass the profile, business, artifact and owning Data Loader gates; a ready graph is not approval or saved-state success.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Exact scope and references | Verify selected target/task, source and delivered action; do not add a Business Unit or Project Unit scope |
| 2 | Complete existing state | Resolve all affected historical, future and open-ended intervals before absence or overlap claims |
| 3 | Identity and intended end | Distinguish additional row from same-key To Date update, preserve the original for changed From Date, and resolve explicit retain/clear intent |
| 4 | Resulting intervals | Enforce required From Date, finite ordering and inclusive overlap across baseline and proposed rows |
| 5 | Native readiness and preservation | Establish accepted date encoding, safe complete reference-cell handling and selected-release compatibility before native generation |
| 6 | Exact owner handoff | Use the documented core.data-loader workflow for validation, immutable artifact, Task Hook, preview, approval, upload and initiation |
| 7 | Separately requested result verification | Do not claim task completion without per-row saved-state and preservation evidence; reconcile uncertain outcomes before correction |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every selected Source Application | Error | resolve_mac_source_application | Exact identity not resolved from complete authoritative evidence | Resolve the actual code; report enabled/effective state separately without imposing an invented native active-only rule | Correct explicit source selection only |
| Every selected Action | Error | resolve_mac_delivered_action | Requested code/description is outside the packaged delivered enumeration or is ambiguous | Resolve the exact delivered code locally; native FSM owns target alternate-key/ID validation. Preserve delivered definitions and report target rejection distinctly | No guessed identity or new action definition |
| Add or changed native From Date | Error | resolve_mac_current_rules | A matching key already exists unexpectedly, original row would be altered, or resulting additional period overlaps | Treat changed From Date as an addition. Preserve the original; a non-overlapping additional rule still requires all other validations | Correct proposed intent/date with renewed validation |
| Same-key end-date or reopen | Error | resolve_mac_current_rules | Existing key not exactly once, To Date intent unresolved, From Date later than finite end, or resulting period overlaps another rule | Preserve source, Action and original From Date; change only the explicit resulting To Date and check all periods | Correct intended end with renewed validation |
| Any resulting interval or multi-row batch | Error | resolve_mac_current_rules | From Date is after finite To Date; inclusive overlap in baseline or proposed rows; conflicting repeated identities | A same-day period is allowed. For the same source/action, intervals overlap when each starts on or before the other's end; an open end is unbounded. Exclude only the exact updated row, then include every other baseline and proposed row. The next period must begin after the prior inclusive end. Different sources/actions are independent. Use the exact overlap message in error handling. One invalid row blocks the package; do not reorder to hide conflicts or silently select a subset | Correct request and revalidate the full selected package |
| Any native preparation | Error | resolve_mac_native_schema | Original task/target/release, physical schema or snapshot hash binding fails; any extra business attribute is requested | Apply the Native Field Mapping below through the task preparation CLI. Require identical current template/baseline releases and exact profile; a changed schema blocks that run for review | No metadata rewrite or cross-target package transplant |
| Multi-row execution and recovery | Error | resolve_mac_current_rules | Proposed input fails full-batch validation, or a prior submitted row is pending or uncertain | Validate the full selected request first. A native batch may have partial effects. Retain owner row diagnostics and reconcile every key against an independent export; retain verified successes and leave failed/unknown rows pending. Full rollback is never assumed | No automatic retry or whole-package replay; corrected remainder is a new validated request |
| Owner workflow availability | Error | | The declared exporter or Data Loader workflow cannot serve the selected task, release or stage | Report the exact capability gap and the supported owner's next action; retain task validation and bound-artifact checks | No undeclared alternate route |
| Any proposed execution | Error | resolve_mac_current_rules | Unrelated rules, delivered action definitions or native reference cells would change; original rule omitted from preservation expectations | Preserve the original and unrelated state. Absence from a submitted CSV implies no removal | No removal or out-of-scope change |
| Later saved-state verification | Error | resolve_mac_saved_state | Expected rule, To Date or protected baseline differs, result read is incomplete, or any row's effect is uncertain | Report exact verified and unverified rows separately; stop correction until reconciliation | Later corrected request through the owning workflow only |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_mac_source_application | Before selected preview | Exact source identity, complete match count, observed enabled/date state and target binding | ora_reference_lookups.md |
| resolve_mac_delivered_action | Before selected preview | Exact packaged delivered code/description and explicit native target-identity validation owner | ora_reference_lookups.md |
| resolve_mac_native_schema | Before native preparation | Matching current task/target/release and profile; original hashes, physical headers/types and declared native field mapping | ora_reference_lookups.md |
| resolve_mac_current_rules | Before matching, default preservation or interval checks | Complete same-source/action interval set, exact original rule, protected native cells and unrelated baseline | ora_reference_lookups.md |
| resolve_mac_saved_state | Later explicitly requested verification | Per-row saved key/end and unchanged original/unrelated/reference values from independent complete target state | ora_reference_lookups.md |

Integration ownership and bounded cutover periods are advisory recommendations. An unknown owner or a documented advisory deviation is not a new product blocker. It cannot waive references, required fields, ordering, uniqueness, overlap, native readiness or the owning workflow's approval.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MAC.DESIGN | step | 60 | design_enforcement | passed->MAC.HANDOFF;issues->MAC.ERROR | MAC.MATCH | stop | Evaluate business constraints, native profile checks, full preservation and supported owner boundary before original-package preparation and owner handoff |

## Native Field Mapping

Keep all 23 physical columns from references/native-contract.json and the original
template ASM bytes. Dates have native type date; write explicit calendar days as
YYYY/MM/DD. A native empty To Date cell represents the resolved clear/open-ended
intent; no literal null token is emitted. Submit only changed/new rows.

| Native Columns | New-row Value | Existing same-key To Date change |
|---|---|---|
| PmProductCode, Action | Exact resolved source code and packaged delivered Action code | Carry the saved exact identities |
| StartDateActive | Explicit From Date as YYYY/MM/DD; a changed From Date is an additional row | Carry the saved exact From Date |
| EndDateActive | Explicit finite To Date as YYYY/MM/DD, otherwise empty for resolved open-ended intent | Serialize the resolved set/clear result; omission at business level carries the saved end |
| Description, FieldValueAllowedFlag | Packaged delivered description and N; these are read-only Action reference attributes | Carry both original native cells verbatim |
| Remaining 17 plan-reference columns | Empty: these supported N actions have no requested FieldValueId/financial-plan selection | Carry all 17 original native cells verbatim, including StartDate/EndDate; never substitute rule dates |

The 19 reference columns belong to read-only Action and financial-plan joins;
they are not additional writable business inputs or prerequisites. New rows do
not introduce plan references. Preserve the original rule and all unrelated
rules when adding another From Date. Inspect original task/release/schema on
each run; reject mismatches before producing any output ZIP. Independent
post-import verification checks business outcomes and protected original cells.
