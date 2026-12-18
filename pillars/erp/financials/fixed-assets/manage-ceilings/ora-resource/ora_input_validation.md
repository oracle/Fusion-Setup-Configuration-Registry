# Input Validation

## Operation Scope

Create a new ceiling with one or more amount rows, compare an existing ceiling,
or validate an existing package. Updates may change the description. Amount and
ending-date changes remain blocked by the usage-contract restriction in Design
Enforcement; this includes end-dating an open amount row. Preserve omitted values.
Name, reference data set, type, currency, starting date and year of life cannot
be changed in place. Additional-information updates require their field contract.

End-dating is an update. Physical deletion and clearing values have no verified
package contract; stop those requests before package preparation. Keep the
requested operation and identity rather than changing them silently.

## Required Client Inputs

Validate business values required by the requested ceiling scope. Defaulting
Rules owns proposals, Reference Lookups owns target resolution and import
mapping, and Design Enforcement owns change-scope safeguards. Reuse values
already supplied in the request or attachments before asking for them again.

| Input | Required When | Validation |
|---|---|---|
| Ceiling name | Every create, update or existence check | Require one nonblank name; resolve it with the selected reference data set. |
| Reference data set | Every identity check | Accept the business selection; apply Defaulting Rules before asking about an omitted create selection. Resolve its code internally. Preserve the existing selection on update; do not ask for SetId or a duplicate child reference. |
| Description | New ceiling header | Require nonblank supplied text or the Defaulting Rules create proposal; preserve verified current description when omitted on update. |
| Ceiling type | New ceiling header | Accept Cost or Expense; apply an omitted-field proposal only through Defaulting Rules. |
| Currency | New ceiling header | Require the intended monetary currency; resolve eligibility internally. Preserve the existing currency for updates. |
| Amount schedule | New ceiling, new amount row or requested amount change | Require one or more rows with from date placed in service and amount; Expense also requires year of life. Do not request unchanged rows again when verified current state can preserve them. |
| Additional information | Current scoped definition requires a value, or the request supplies one | Use the current business label and owning ceiling/amount row. Do not ask for Attribute column names. |

## Allowed Client Choices

| Field | Allowed Client Choices | Applies When |
|---|---|---|
| Ceiling type | Cost, Expense | New ceiling; resolve the exact stored value through Reference Lookups |
| Year of life | Whole number with four-digit precision | Expense; no minimum or contiguous sequence is established |
| Ceiling amount | Finite decimal greater than or equal to zero | Each requested amount row; zero is a valid supplied amount |
| From/To date placed in service | Unambiguous real calendar dates | Starting date required; ending date optional on create |

Validate supplied business choices before reference retrieval when their
invalidity is already known. Do not replace invalid input with a default.
A valid business label still requires the documented import mapping.

## Optional Inputs

Do not prompt for an omitted ending date or optional additional-information
segments. Validate them when supplied; otherwise apply Defaulting Rules.
Required segments on in-scope rows remain required even if the request omitted
additional information. Header and amount values have separate scope; repeated
labels never authorize copying values between them.

## Technical Field Handling

Resolve SetCode, package type values, parent references and flexfield storage
mapping internally through Reference Lookups. The customer supplies each
ceiling identity once. Derive both child parent-reference columns from that
verified identity and reject conflicts. Never request generated database IDs,
metadata XML values or generic Attribute column positions as business inputs.

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Name and description | Both are required on create; an omitted description uses Defaulting Rules before required-input questions. Name precision is 30 and description precision is 80, including proposed text. Preserve supplied text; do not truncate. | Create or changed description | |
| Reference data set | Resolve the supplied business set to its exact code. Set is part of the ceiling identity; do not use a numeric identifier or a display name as its code. | Identity | resolve_ceiling_set |
| Ceiling type | Accept Cost or Expense business intent and verify its package value. Do not expose ITC from table or extract metadata alone. | Create | resolve_ceiling_type |
| Currency | Require an eligible monetary currency; code precision is 15. | Create | resolve_ceiling_currency |
| Amount | Require a finite decimal greater than or equal to zero. Use currency units without percentage conversion, guessed rounding or an undocumented upper bound. | Each affected row | |
| Starting date | Require a real calendar date placed in service. Resolve an ambiguous date before serialization. | Each amount row | |
| Ending date | Optional on create; if supplied, it must be a real calendar date on or after the starting date. | Each affected row | |
| Year of life | Expense requires an integer with four-digit precision. Do not invent a minimum or contiguous sequence. An omitted Cost year remains null/blank under the nullable service attribute; do not substitute zero. | Expense; Cost package mapping | |
| Amount schedule | Require at least one amount row. For Expense, date intervals must not overlap within a year of life. For Cost, date intervals must not overlap across its ranges. An earlier open-ended interval cannot precede another interval in the checked group. Compare changed and retained rows together. | Create/update | |
| Duplicate rows | Reject duplicate name/set definitions, duplicate amount parent/start/year keys, conflicting duplicate input and orphan rows. Reference Lookups owns exact matching. | Requested schedule/package | resolve_ceiling_identity |
| Additional information | Validate current required segments, contexts and value sets. Detail information belongs to FA_CEILINGS; header business mapping remains unresolved. Storage precision is 150 for Attribute1–15 and 30 for AttributeCategoryCode; column presence does not make a field a business input. | Applicable supplied or required fields | resolve_ceiling_dff |

## Input Conversation

Show the Definition Proposal Preview from Defaulting Rules. Apply permitted
create proposals before required-input questions. Ask for remaining missing
name, currency or amount details in one focused question. Do not ask for an
omitted create description when the valid name-based proposal applies. Do not
ask for an omitted create set when its documented default applies; on update resolve
the existing selected identity without changing its set.
The user supplies the ceiling once; child parent-reference columns are filled
from that verified identity.

After flexfield discovery, ask for missing required additional information using
configured business labels. Identify the ceiling and amount date/year for each
value. Apply a common value to several rows only when the user gives that scope.
Keep optional blank fields out of the question. A missing metadata contract is
a technical issue, not a request for the customer to guess storage columns.

Retain valid answers and resolved context. On correction, merge changed input
and revalidate affected facts. Keep each ceiling and its schedule separate in
bulk requests. A reply supplies input; it does not approve an import.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CEIL.VALIDATE_INPUT | decision | 10 | validate_input | valid->CEIL.RESOLVE_REFERENCES;missing->CEIL.HANDLE_INPUT;invalid->CEIL.HANDLE_INPUT | none | stop | Apply Operation Scope, Required Client Inputs and Field Validation to the selected task only. Apply eligible local create proposals from Defaulting Rules before missing-input questions, including description from a valid ceiling name. Return the Design Enforcement blocker for amount/end-date updates before reference retrieval; do not infer usage eligibility. |
