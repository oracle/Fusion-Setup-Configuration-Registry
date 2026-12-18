# Grants Personnel Preservation and Defaults

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Unrequested existing fields | Carry forward verified saved native values, including existing nulls, before immutable source preparation. Omission in desired input is not an instruction to generate a blank cell | Existing parent with a verified preservation baseline | No | read_grants_personnel_state |
| Principal Investigator and Review Completed | Optional business choices. For a verified absent Grants subset, serialize omitted fields as native blanks and allow native defaults; do not invent Yes/No. For an existing row, carry forward verified saved values when omitted | New or existing desired configuration after completed state assessment | No | read_grants_personnel_state |
| Certified Date | No automatic-today value; optional when review is true. Review explicitly set false clears the date; disclose the side effect. Do not silently discard a supplied nonempty date with contrary review intent | Requested review/date change | No | |
| Existing keyword associations | Preserve unrequested pairs. Keep the child member/header even when no keyword rows are supplied; omitted rows and supplied subsets preserve existing associations | Personnel-only or addition request | No | |
| Person reference precedence | EmailAddress, then PersonNumber, then DisplayName. Do not populate an unrequested higher-priority identifier from a different person or fall back after its failed resolution | Native source preparation | No | |

Unquoted and quoted empty date cells clear existing Certified Date. Blank PI
clears to null. Blank review resets to false and clears the date. These are
qualified native outcomes, not no-change markers. A clear must be explicit in
the desired business input or an approved complete native-row preview; do not
reinterpret an accidental spreadsheet blank as permission to clear.

Before preparing omitted fields, resolve a name-only identity through the
declared conditional HCM resolver, then complete the stable-key Grants state
read. HCM identity alone does not prove Grants absence. A verified absent subset
permits native blank/default cells for omitted PI, review and date; an existing
row requires its complete saved values and association baseline. A failed,
incomplete, ambiguous or deferred read never authorizes blank/default cells:
retain the actual lookup issue or MGP.PRESERVATION_UNASSESSED and let the
implementation owner resolve it. Do not ask for mandatory Yes/No choices as a
substitute for state assessment. Fully specified singleton requests may retain
deferred native name resolution when no baseline-dependent decision is needed.
An existing saved null may be carried forward without claiming a new default.

Business omission is not native CSV column omission. Keep every required native
column. On existing rows, a blank clear still requires explicit business intent;
on verified new rows, blank/default serialization records the omitted input
without treating it as an explicit No choice. A supplied nonempty date with
omitted review requires resolving its business meaning before import; do not
silently clear that date through a blank review cell.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MGP.PRESERVE | decision | 60 | apply_default | preserved->MGP.DESIGN;issues->MGP.ISSUES | MGP.DEPENDENCIES | stop | Apply optional-input defaults and explicit presence/clear semantics. Before owner preparation, establish the complete intended native row: verified absent subset permits native blanks for omitted fields; an existing row carries forward every omitted saved value and association. Unknown/deferred state does not authorize defaults or clears. Within Task Hook, compare the final immutable artifact with the intended row and verified baseline; report a mismatch instead of modifying prepared data. Missing preservation evidence is MGP.PRESERVATION_UNASSESSED; omitted PI/review choices are not MGP.INPUT_MISSING |
