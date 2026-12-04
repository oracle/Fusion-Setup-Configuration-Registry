# AutoCash Rule Set Input Validation

Scope: author new AutoCash rule sets from user intent. This task does not create
receipt application exceptions, apply receipts or change consumer assignments.
Plain-language, tabular and bulk inputs normalize to one header and its ordered
children per rule set. The caller owns normalization and package construction.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Target | Selected initialized project, exact Fusion environment, CREATE operation and task identity | Pending during local intake; stop before external work | Follow the manifest's project selection and resumable intake; resolve existing project state before deciding whether new-project prevalidation applies | Before external work and at final handoff | |
| Identity | Name and user-selected reference set code or display name | Request the missing business identity; do not assume Common Set | Accept the business selection during intake; resolve its canonical set before deriving child links | Each header; authoritative set evidence before child construction and final handoff | resolve_autocash_reference_set |
| Open balance choice | Discount: Earned only, Earned and unearned, or None | Ask; the new UI leaves this blank and required | Obtain the business choice | Every header | |
| Residual disposition | Remaining Remittance Amount: On account, Claim Investigation, or Unapplied | Ask; the new UI leaves this blank and required | Obtain the business choice | Every header | |
| Ordered rules | An ordered list of the six supported rules, or an explicit header-only request | Ask for the intended rule sequence or explicit header-only scope | Do not copy another environment's rule list | Every header | |
| Candidate contract | Reviewed target package format and immutable candidate when constructed | Pending during initial business-input validation; block construction or handoff at its applicable stage | Obtain the target format before construction and validate the exact candidate before final handoff | Before candidate construction and final Task Hook validation | verify_autocash_package_shape |

Local intake collects missing user choices before the task graph starts. Resume
the retained request after answers; do not report an unanswered intake question
as an attempted REST failure or select FSM fallback because of it. Initial
validation checks business input; lookup-derived evidence and the immutable
package remain required at their declared later stages.

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Name | Require a nonblank string of at most 30 characters; reject case-insensitive ORA_ prefix for user-created setup; preserve spelling and case | Every header | |
| Description | Optional; at most 80 characters; no copying an existing rule's description | Supplied | |
| Active | Normalize Yes/No or boolean to Status A/I; these are not Y/N status codes | Every header | |
| Discount | Normalize only the documented label/code pairs below; never use HTML option indexes as import codes | Every header | |
| Include items in dispute | Normalize boolean to IncludeDisputeItems Y/N | Every header | |
| Include late charges | Normalize boolean to IncludeFinanceCharges Y/N | Every header | |
| Apply partial receipts | New UI inputs normalize to ApplyPartialPayments Y/N; historical I values are reference evidence, not a third user-selectable checkbox state | Every new header | |
| Tolerance | Normalize boolean to IncludeToleranceFlag Y/N; no numeric tolerance amount field exists on this task | Every new header | |
| Rule sequence | Require distinct positive integers up to 999 for new authored rows; use ordered-list ordinals only when omitted; do not silently sort or renumber explicit input; positive-only is an FSCR authoring safeguard, not a claimed tested Oracle zero-range validator | Child rows supplied | |
| Rule identity | Each of the six codes may occur at most once per header; consequently at most six child rows; validate parent/sequence and parent/rule uniqueness | Child rows supplied | verify_autocash_candidate_links |
| Child set and parent reference | Require exact parent HierarchyName and resolved SetCode; SetCode exists on each child although only the name appears in the parent-link column | Constructed candidate children; defer set-derived links during initial ordered-rule intake | verify_autocash_candidate_links |
| DFF values | AttributeCategory and Attribute1..15 are optional and independent for each object; require selected-target deployed context, enabled segment, type, value-set and length evidence before accepting populated values; otherwise stop the requested DFF scope | Flexfields supplied | |
| Unsupported fields | Reject effective dates, business unit as a header key, exception Amount/Percentage/Action, tolerance currency/amount, customer IDs and audit/physical IDs as task business inputs; route requested related setup separately | Unsupported input supplied | |

## Label and Code Mapping

| UI Business Value | CSV Field | CSV Code |
|---|---|---|
| Earned only | IncludeDiscounts | EARNED |
| Earned and unearned | IncludeDiscounts | EARNED_UNEARNED |
| None | IncludeDiscounts | NONE |
| On account | RemainingAmount | ACC |
| Claim Investigation | RemainingAmount | CLAIM |
| Unapplied | RemainingAmount | UNAPP |
| Match payment with invoice | AutocashRule | MTCHPAY |
| Clear the account | AutocashRule | CLRACCT |
| Clear past due invoices | AutocashRule | PASTDUE |
| Clear past due invoices grouped by payment terms | AutocashRule | CLRPDPT |
| Apply to the oldest invoice first | AutocashRule | OLDFRST |
| Combo Rule | AutocashRule | COMBO |

Mappings are corroborated by the supplied full CSV and the observed six-item
UI rule list. Names and code spellings are not inferred from dropdown positions.
The reference export's blank tolerance flags and legacy partial-payment I values
must not be filled into newly authored records as defaults.

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Set unresolved before deriving child links or at final validation | Blocked | Resolve the parent; a supplied business set selection may remain pending during initial input validation | resolve_autocash_reference_set |
| Name existence unknown after the selected duplicate path or before preview/handoff | Blocked | Obtain current authoritative coverage; do not require duplicate evidence before its lookup stage or assume CREATE | verify_autocash_duplicate_decision |
| Header-only intent explicit and candidate being constructed or validated | Validate | Retain the child CSV with its projected header and zero records; disclose that no receipt-selection rules are configured | verify_autocash_package_shape |
| Multiple constructed candidate parents | Validate | Reject repeated names across sets and cross-linked children before preview | verify_autocash_candidate_links |

UI and entity evidence, reviewed package columns and physical tables are linked
in ora_reference_lookups.md. Tested save acceptance is not proof of successful
receipt processing or FSM import acceptance.

## UI Research Evidence

Observed and tested on 2026-11-19 using synthetic, inactive, unassigned rule
sets. Existing customer configuration was not edited. This is bounded coverage
of the available UI branches, not every possible name, sequence permutation,
DFF deployment or receipt-processing scenario.

| Scenario | Evidence and Conclusion |
|---|---|
| New form | Name, Set, Discount and Remaining Remittance Amount required; Discount and remaining amount initially blank; Active, disputed items, late charges and partial receipts initially checked; tolerance initially unchecked and disabled |
| Header option matrix | 96 successful save/close/reopen checks on one synthetic set: four permitted discount/tolerance pairs (NONE/N, NONE/Y, EARNED/N, EARNED_UNEARNED/N), three remaining-amount values, and both values for each of dispute, late-charge and partial-receipt flags; Active held false; every persisted choice and flag checked after reopening |
| Discount transition | Tolerance can be selected with None; switching to either discount selection disables it and clears it; preserve the business conflict instead of silently claiming tolerance remains enabled |
| Six rule types | Each rule choice individually saved and reopened successfully with one child; this establishes selectable setup values, not transaction-application outcomes |
| Multiple rules and gaps | Two distinct rules saved and reopened at sequences 1 and 10; do not impose contiguous numbering or renumber explicit user sequences |
| Duplicate header name | Creating with the primary synthetic set's existing name rejected with AR-856322: enter a different name; cross-set uniqueness additionally confirmed by source and physical indexes |
| Duplicate sequence | A second distinct rule with sequence 1 rejected with AR-856255: enter a unique sequence number for each rule |
| Duplicate rule | Repeating Combo Rule under a distinct sequence rejected with AR-855247: each rule can be used only once |
| Header-only | A separate inactive synthetic set saved and reopened with zero child rows; retain this ability only for explicit header-only intent |
| Parent-first entry | A child created before reference-set resolution produced missing Sequence/Rule/SetId errors on save; derive child references only after successful parent set resolution |
| Early sequence-zero probe | An incomplete child-row probe raised a generic application incident; cause was not isolated and this is not evidence of an Oracle positive-sequence range validator; incomplete edits were discarded |
| Untested boundaries | No populated tenant DFF context, every ordering permutation, concurrent writer race or Data Loader import round trip was tested |

Two synthetic sets remain inactive and unassigned for inspection: the primary
option/rule test and a separate header-only test. No dependent profile, system
option, receipt or accounting transaction was created by these tests. Synthetic
names are evidence only and must never become user defaults.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ACASH.VALIDATE_INPUT | decision | 20 | validate_input | valid->ACASH.CHECK_REST_DUPLICATE;invalid->ACASH.HANDLE_ERROR | ACASH.APPLY_DEFAULTS | stop | Validate normalized headers and child rows after omission-only defaults |
