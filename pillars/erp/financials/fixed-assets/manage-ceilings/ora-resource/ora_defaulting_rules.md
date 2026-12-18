# Defaulting Rules

## Default Sources

Apply proposals only to omitted fields on new records. Supplied values take
precedence, including zero. An explicit blank in a required field is an input
error. Do not use an exported ceiling as a donor or apply defaults to an
existing immutable ZIP.

Expense is a reviewed UI default. Disclose it as a proposal and serialize its
verified code explicitly; FSM does not apply that UI default automatically.
Use the parent's existing design review without adding an approval gate.

## Standard Defaults

Apply the documented proposal before asking for missing inputs. Resolve internal
values without asking the customer for package codes or mapping positions.
Preserve supplied values and unchanged update state. Internal means a value the
workflow resolves; it does not authorize a guessed value when its contract is
incomplete.

| Field | Internal | Default Value | Applies When | Replace Explicit Client Value? | Resolver |
|---|---|---|---|---|---|
| Reference data set | No | Enterprise Set | Omitted during create preparation; preserve the existing selection on updates | No; keep an explicit selection | resolve_ceiling_set |
| Description | No | Readable form of the ceiling name, proposed | Omitted on a new ceiling with a valid name; apply before required-input questions | No; keep a supplied description | |
| Ceiling type | No | Expense, proposed | Omitted on a new ceiling; serialize the verified package code | No | resolve_ceiling_type |
| To date placed in service | No | Blank/open-ended | Omitted on a new amount row; apply schedule checks | No | |
| Reference data set code (SetCode) | Yes | Resolve from the selected business set | Every parent identity and child reference | No | resolve_ceiling_set |
| Stored ceiling type (CeilingType) | Yes | Resolve the exact code for the selected Cost or Expense choice | New ceiling | No | resolve_ceiling_type |
| Child ceiling name reference | Yes | Exact verified owning parent CeilingName | Each FA_CEILING row | No; reject a conflicting reference | resolve_ceiling_identity |
| Child set reference | Yes | Exact verified owning parent SetCode | Each FA_CEILING row | No; reject a conflicting reference | resolve_ceiling_identity |
| Additional-information storage fields | Yes | Map supplied business values to their current scoped columns | Applicable additional information | No | resolve_ceiling_dff |
| Additional-information context | Yes | Resolve the applicable context; no guessed context | Context-dependent additional information | No | resolve_ceiling_dff |
| Omitted mutable update values | No | Preserve verified current values | Supported update | No | resolve_ceiling_identity |

For the proposed description, replace underscores and hyphens in the valid
ceiling name with spaces and collapse repeated whitespace. Preserve word case
and the original ceiling name. Do not add a type, amount, date range or tax
interpretation. Validate the proposal against Input Validation before use. If
the name is missing or invalid, resolve that input first. This is an FSCR
implementation proposal, not a Fusion UI or import default. An omitted update
description preserves the verified existing value.

## CSV Field Default and Missing-Value Behavior

Preserve every valid supplied business value. Required values without a default
must be requested; optional values may remain blank only where their contract
permits. Exported instance values do not establish defaults.

| Functional field | CSV Field | Default or Missing-Value Behavior |
|---|---|---|
| Ceiling name | CeilingName | No default; required on create and as update identity. |
| Reference data set code | SetCode | No literal code default; resolve the supplied business set or proposed Enterprise Set internally. |
| Description | Description | Supplied text or the Standard Defaults name-based proposal on create; preserve verified current text when omitted on update. |
| Currency | CurrencyCode | No default; require the selected monetary currency on create. |
| From date placed in service | StartDate | No generated date; required for each new amount row. |
| Year of life | YearOfLife | No generated year; required for Expense. An omitted Cost year is a true empty CSV field, never a sentinel. |
| Ceiling amount | Limit | No default; require a supplied amount. Do not use zero for missing input. |
| Header additional information | ORA_FA_CEILING_TYPE.Attribute1 through Attribute15; AttributeCategoryCode | No assumed values or context. Header business ownership must be established before mapping affected fields. |
| Amount additional information | FA_CEILING.Attribute1 through Attribute15; AttributeCategoryCode | Optional applicable segments blank on create; request required values after definition discovery. Preserve verified unchanged update values. |

## Default Safety Rules

Apply the Enterprise Set proposal before required-input validation. Do not ask
for a reference data set when this create default applies. Verify the exact
business name and resolve its code through Reference Lookups; never hardcode a
code or substitute another set after a failed lookup. An explicit blank is
invalid, not an omitted selection. Updates preserve the existing set and do
not acquire the create default.

| Situation | What Happens |
|---|---|
| A client supplies a value | Preserve it and validate it; do not replace invalid input with a default. |
| A required business value remains missing | Ask only for that value after applying supported proposals and internal resolution. |
| An internal mapping is unresolved | Report the technical contract gap; do not ask the customer to invent a code, identifier or storage mapping. |
| An unchanged row is outside the requested changes | Preserve verified state; do not apply new-create defaults to it. |
| A type or context changes during intake | Re-evaluate only affected requirements and proposals. Retain unrelated supplied values. |
| A proposal changes after review | Refresh the affected preview and follow the parent's existing approval rules. |
| An existing immutable ZIP is supplied | Validate it as supplied; do not silently apply defaults or rewrite it. |

## Blank Serialization

For a creation field whose contract permits blank, write a true empty CSV field.
Preserve ordered headers and trailing empty fields. Never substitute spaces,
null, None or zero. For updates, omission preserves the current value; a request
to clear requires a qualified field contract.

## Definition Proposal Preview

Show a Field/Value table for each ceiling. Mark defaults as Proposed, missing
required values as Required, and pending checks as Needs verification. This
preview uses the parent's design review and introduces no additional approval.

| Field | Value |
|---|---|
| Module | Fixed Assets |
| Ceiling name | Supplied name or Required |
| Reference data set | Supplied business set or Enterprise Set (Proposed on create); existing selection on update |
| Description | Supplied description or name-based description (Proposed on create); existing description on update |
| Ceiling type | Supplied choice or Expense (Proposed) |
| Currency | Supplied currency or Required |
| Amount schedule | Supplied scope or Required |
| Additional information | Supplied values; Needs verification before definition discovery |

Follow with From date placed in service, To date placed in service, Year of life
when applicable, and Ceiling amount. Show amounts in currency units. Keep each
ceiling separate and do not reorder import rows merely to sort the preview.
For updates, show changed and preserved effects.

After discovery, show required or supplied additional information with configured
business labels, separately for the ceiling when supported and each amount row.
Show Required for missing mandatory values. Omit optional blanks; show None
required or supplied when appropriate. Keep storage columns and technical
identifiers out of the preview. Input Conversation owns collecting answers.
For NO_CONFIGURED_DFF, omit unconfigured additional-information fields and
their supplied values from user-facing previews and results. Retain unapplied
input only in internal evidence; do not import it or claim it was saved or verified.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CEIL.APPLY_DEFAULTS | step | 30 | apply_default | applied->CEIL.CHECK_DEPENDENCIES;blocked->CEIL.HANDLE_DEFAULTS | CEIL.RESOLVE_REFERENCES | stop | Apply Standard Defaults only after reference evidence is verified; preserve supplied values and disclose any accepted proposal. |
