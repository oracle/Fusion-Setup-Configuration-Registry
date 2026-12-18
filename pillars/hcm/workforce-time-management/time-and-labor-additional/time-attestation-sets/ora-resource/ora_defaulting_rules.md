# Defaulting Rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Parent GroupingKey | Exact ItrSetName value; see Parent Grouping Key Mapping | Preparing an ORA_HWM_ATTESTATION_SET parent row for create or edit | No alternative value; preserve ItrSetName exactly | |
| Parent ViewInstanceName | InteractionSetsVO; see Authored FSM Field Mappings | Preparing an ORA_HWM_ATTESTATION_SET parent row | No | |
| Child ViewInstanceName | InteractSetLns; see Authored FSM Field Mappings | Preparing a new or explicitly changed ORA_HWM_ATTESTATION_SET_LNS row | No | |
| Child GroupingKey | Exact ItrSetName followed by a comma and ProcessingOrder; see Authored FSM Field Mappings | Preparing a new child row or changing its name or processing order within approved scope | No | |
| Child TriggerEventCs | Serialize the final selected events under Initiating Event Encoding | Preparing a new child row or explicitly changing its initiating events | No alternative encoding; honor explicit event selections and deselections | |
| Processing Sequence | Computed by the skill from attestation row order; see Processing Sequence Computation | New rows or an explicitly requested reorder; no user-supplied numbers required | No; preserve explicit valid ordering intent and unchanged saved rows | |
| Initiating Events: Submit | Selected | A new attestation row is created and no explicit selection is supplied for Submit | Yes | |
| Initiating Events: Resubmit | Selected | A new attestation row is created and no explicit selection is supplied for Resubmit | Yes | |

## Parent Grouping Key Mapping

Source: explicit user-authored rule for ORA_HWM_ATTESTATION_SET, 19 November 2026.

For business object ORA_HWM_ATTESTATION_SET, set GroupingKey to the exact value
of ItrSetName, preserving case, spaces (including leading and trailing spaces),
and punctuation. Do not trim, normalize, slugify, or otherwise transform the
value. For example, ItrSetName = Testt -TASet produces GroupingKey = Testt -TASet.

Apply this deterministic mapping before package validation, including when the
set has no attestation rows. This authored mapping requires no reference data
row or lookup. It applies only to the parent business object. The additional
explicit mappings below govern their named fields; retain the existing export
requirements for remaining fields, linkage and metadata.
When validating captured or approved source data, a different GroupingKey is a
conflict: emit cannot_apply and return the issue for correction and fresh
validation rather than changing retained data.

## Authored FSM Field Mappings

Source: user-approved authoring rules based on the populated environment export,
19 November 2026. These are reusable authored mappings, including for a target
environment with no existing attestation rows; they require no runtime reference
data rows or lookup for the named technical fields.

| Business Object | Field | Mapping |
|---|---|---|
| ORA_HWM_ATTESTATION_SET | ViewInstanceName | InteractionSetsVO |
| ORA_HWM_ATTESTATION_SET_LNS | ViewInstanceName | InteractSetLns |
| ORA_HWM_ATTESTATION_SET_LNS | GroupingKey | Concatenate the exact ItrSetName, a comma and the row's final ProcessingOrder, with no added spaces. Preserve the name's case, spaces and punctuation. Obtain ProcessingOrder under Processing Sequence Computation before constructing the key. |
| ORA_HWM_ATTESTATION_SET_LNS | TriggerEventCs | Encode the final selected event set under Initiating Event Encoding after applying applicable event defaults and explicit selections or deselections. |

For example, ItrSetName = Tesst- Time Attest and ProcessingOrder = 1 produce
the child GroupingKey = Tesst- Time Attest,1. Parent GroupingKey continues to
follow Parent Grouping Key Mapping.

Apply these derivations before package validation and preserve unchanged saved
rows and fields outside the approved change. Generate no child fields when there
are no child rows. A captured or approved source value that conflicts with an
applicable mapping emits cannot_apply: return the issue for correction and fresh
validation rather than silently modifying retained data. A requested reorder
must reconcile each affected child grouping key with its final processing order.

## Initiating Event Encoding

| Selected Event | Encoded Value |
|---|---|
| IN | ORA_HWM_ATTEST_EVT_WC_IN |
| OUT | ORA_HWM_ATTEST_EVT_WC_OUT |
| Save | ORA_HWM_ATTEST_EVT_TC_SAVE |
| Submit | ORA_HWM_ATTEST_EVT_TC_SUBMIT |
| Resubmit | ORA_HWM_ATTEST_EVT_TC_RESUBMIT |

For each new attestation row, retain the existing Submit and Resubmit defaults
unless explicitly selected or deselected. For an edit, preserve saved event
choices unless their change is requested. Serialize each event in the final
selected set exactly once in the order IN, OUT, Save, Submit, Resubmit. Join
the encoded values with commas and append one trailing comma when at least one
event is selected. Include no unselected events. For an empty selected set, emit
an empty value, never an invented event or a lone comma; retain any other existing
validation requirement. Unsupported event values fail field validation before
package preparation. Do not trim, case-fold or guess an unsupported event label.

For example, Submit and Resubmit alone produce
ORA_HWM_ATTEST_EVT_TC_SUBMIT,ORA_HWM_ATTEST_EVT_TC_RESUBMIT, while IN and Save
alone produce ORA_HWM_ATTEST_EVT_WC_IN,ORA_HWM_ATTEST_EVT_TC_SAVE, when Submit
and Resubmit were explicitly deselected.

## Processing Sequence Computation

| Situation | What Happens |
|---|---|
| New set with attestation rows | Compute ProcessingOrder as 1, 2, 3 and so on in the user's listed row order. A single row receives 1. Do not ask the user to supply numeric sequences. |
| New set without attestation rows | Generate no child rows and no Processing Sequence values or empty child summary. |
| Edit existing rows without reordering | Preserve each unchanged exported ProcessingOrder exactly. Editing other attributes or deleting a row does not renumber the remaining rows. Read-only reuse never computes or changes saved sequences. |
| Append new rows on edit | Retain existing sequences; in the listed order assign new rows consecutive integer values starting with the smallest positive integer greater than every retained sequence. If no rows remain, start at 1. Do not alter unchanged child rows to fill gaps. |
| Explicit insertion or reordering | Treat the requested relative row order as the change scope. Recompute 1 through the complete desired child count in that order, disclose every affected row's old and new sequence and obtain the existing final provider approval for those changes. Never renumber unrelated rows without a requested insertion or reorder. |
| User voluntarily supplies sequence numbers | They are optional ordering input, not required intake. Preserve valid numeric unique values if supplied as explicit ordering instructions; compute omitted values without collisions or changing the intended order. If supplied numbers conflict with listed or requested order, ask only which row order is intended, then compute consistent values. |
| Order or saved evidence is unresolved | Ask only the focused row-order clarification or obtain complete exported evidence through the existing route. Do not ask the user to calculate sequences. If computation cannot preserve intended order or unchanged rows, stop before package preparation. |
| Final source and review | Write the computed values to ProcessingOrder in the selected set's complete desired child collection before package validation. Validate that values are numeric, populated and unique. Include each computed Processing Sequence in its row's business summary and disclose actual generated values as skill-applied values in Defaults Applied; do not report preserved or user-supplied values as defaults. |

## Complete Business Summary Default Reporting

The Complete Business Summary must show each default actually applied after validation and lookup resolution. Present the applied default in the Defaults Applied section using its business label and business display value. Do not list a default that was not applied, and do not expose technical fields, identifiers, codes, or rule names.

## Explicit Display Level mapping

For an explicit user choice, apply the WTM-authored mappings `Day -> DAY`,
`Detail -> DETAIL`, and `Time Card -> TIMECARD` without requiring export
examples. Accept all choices case-insensitively after whitespace normalization;
TimeCard is also accepted. Show Day, Detail, or Time Card in the business
summary. These mappings are not omitted-field defaults. Require exactly one
choice, reject blank or unsupported values and preserve unrelated saved rows.
Use the task-local `display_level_csv_value` helper and follow
[reference verification](../references/reference-verification.md#display-level-and-events).
The parent and child technical mappings in this file also require no runtime
reference rows. Package shape, remaining fields, linkage and relationships retain
their fresh-export checks. Preserve sequence and Submit/Resubmit defaults above.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TAS_DEFAULT_EVENTS | step | 20 | apply_default | applied_or_not_needed->TAS_VALIDATE_LOVS;cannot_apply->RETURN_ISSUES | TAS_VALIDATE_FIELDS | stop | Create or Edit is prepared: apply Parent Grouping Key Mapping and Authored FSM Field Mappings within approved scope, including parent-only sets. Compute final Processing Sequence values before child keys, preserve unchanged saved rows and sequences, apply event defaults only to new rows and honor explicit event selections or deselections before Initiating Event Encoding. Conflicting captured or approved values emit cannot_apply without mutation; otherwise emit applied_or_not_needed. |
