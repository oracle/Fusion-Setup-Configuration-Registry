# Manage Bonus Rules: Defaulting Rules

## Default Sources

Apply these implementation proposals only to omitted fields on new records.
Supplied values take precedence, including zero and intentional blanks. An
explicit blank in a required field is an input error, not permission to default.
Do not use another rule as a donor. Validate an existing immutable package as
supplied; do not apply defaults to it.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Bonus rule name | No default | Every definition | No | |
| Reference data set | Enterprise Set | Omitted on create; apply before required-input checks | No | validate_reference_data_set_name |
| Description | Readable form of the rule name | Omitted on create | No | |
| One-Time | No | Omitted on create | No | |
| Calculation basis | Basis used by depreciation method | Omitted on create | No | |
| Rate type | Year | Omitted on create | No | |
| Calendar and periods | Not applicable | Omitted on a new Year definition | No | |
| Recapture years | Blank | Omitted with Basis used by depreciation method | No | |
| Starting and ending year | No generated range | Requested rates | No | |
| Bonus rate | No default | Requested rates | No | |
| Depreciation factors | Blank | Omitted on new ordinary-rate rows | No | |
| Additional rule and rate information | Optional fields blank; required fields have no task default | Omitted on new records after definition discovery | No; never invent values or copy another rule or rate row | resolve_bonus_dff_segments |

For the proposed description, replace underscores and hyphens with spaces and
collapse repeated whitespace. Preserve word case and the original rule name.
Do not add a rate, year range or tax interpretation. If the name is missing,
show Required. Validate the proposed description before use.

Apply conditional defaults only to fields exposed by the target, following
Reference Lookups: Import Contract. Do not show absent optional fields as
selectable, required, or written. Before target discovery, label those proposals
as subject to availability; after discovery omit unavailable options.

If the customer changes a choice, recalculate only the affected proposals.
Never carry a now-inapplicable default into the revised design.

## Blank Serialization

For a field whose creation contract permits an intentional blank, write a true
empty CSV field. Do not write spaces, null, None or zero. Use the optional-field applicability in Input Validation. Omitted depreciation
factors on an ordinary new rate remain empty; no factor-setter investigation
or sample import is a preparation prerequisite. Do not invent numeric factors.

## Definition Proposal Preview

Before lookup or package preparation, show a Field/Value table for the new rule.
Mark defaults as proposed, missing required input as Required, and pending
checks as Needs verification. This preview uses the parent's design review;
it does not introduce another approval.

| Field | Value |
|---|---|
| Module | Fixed Assets |
| Bonus rule name | Supplied name or Required |
| Reference Data Set | Supplied name or default proposal |
| Description | Supplied text or name-based proposal |
| One-Time | Supplied choice or default proposal |
| Calculation basis | Supplied choice or default proposal |
| Rate type | Supplied choice or default proposal |
| Calendar | Applicable selection or Not applicable |
| Recapture years | Supplied value, applicable proposal or Required |
| Rate schedule | Supplied scope or Required |
| Additional information | Supplied values; Needs verification before definition discovery |

Follow with the requested rate schedule. Show only applicable business columns,
retain supplied business values and display rates as percentages using Input
Validation: Rate Units. Invite changes to
proposals and request only the missing business inputs. Keep import codes,
identifiers, source investigations and documentation links out of the preview.

After discovery, show additional information separately for the rule and for
each rate range, using Field/Value columns and the configured business labels.
Show supplied values or Required for missing mandatory values. If no values
or requirements apply, show None required or supplied. Keep optional blank
fields out of the preview. Never display storage columns or value-set codes
as customer input fields. Input Conversation owns collecting the answers.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BONUS.APPLY_DEFAULTS | step | 40 | apply_default | checked->BONUS.SELECT_PACKAGE_SOURCE | BONUS.CLASSIFY_CHANGE | stop | Rule absence is established. Apply proposals only to the new rule and its new rate rows. |
