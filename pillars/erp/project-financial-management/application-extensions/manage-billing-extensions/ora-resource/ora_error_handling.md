# Billing extension execution and error gates

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MBE_GATE | decision | 60 | execution_gate | ready->MBE_READY;blocked->MBE_STOP | MBE_DESIGN | stop | Before any proposed live action |
| MBE_READY | terminal | 70 | terminal | none | MBE_GATE | stop | Read-only prerequisites passed; validated handoff only, not mutation success |
| MBE_STOP | terminal | 100 | terminal | none | none | stop | Request completed as an assessment, held or blocked; no live mutation |

## Error Situations

| Situation | What Should Happen |
|---|---|
| Runtime gate | MBE.EXECUTION_UNSUPPORTED for operations outside the implemented full-row route. Supported copies/updates require current source/target identity, verified references, editability/preservation, local native package and expected-state manifest, genuine Run Book and Data Loader preflight. Report a specific missing prerequisite; approval pending does not mean the executor is absent |
| Controlled full-row handoff | Use the task SKILL full-row workflow and scripts/billing_extension_package.py. Exact BillingExtensionName matching; unchanged copies alter only name and PredefinedFlag N; create_from_installed resolves only installed ProcedureName and initializes a new record from declared explicit values/defaults; updates change only the four declared columns. All 33 columns remain explicit; existing-record clearing and partial columns stay excluded. MBE_READY is a validated core.data-loader handoff, not approval or upload. Native terminal status plus separate fresh-export comparison establish acceptance; uncertainty never implies rollback or retry |
| New initialization failure | Missing required name/order/start is MBE.INPUT_REQUIRED; proven invalid dates/process/flags, duplicate identity or unsupported initial fields use the applicable MBE.FIELD_INVALID or MBE.EXECUTION_UNSUPPORTED rule. Separate unresolved source or selected-reference findings. Preserve requested optional blanks; native rejection of a UI-valid row is an observed capability/parity failure, not permission to insert a fabricated default or silently switch operation |
| Missing business input | MBE.INPUT_REQUIRED only when a required business choice is genuinely absent and cannot be resolved from authorized context. Name every independent missing business field and why it matters; ask once for those choices. Do not ask the user for an API, internal ID or implementation repair |
| Invalid supplied field | MBE.FIELD_INVALID only when the supplied value demonstrably fails an applicable field rule. Identify the field, supplied value and actual constraint. Keep an observed Oracle code/message separately; a failed lookup does not prove invalid input |
| Missing Event Type lookup or coverage | Use MBE.LOOKUP_UNAVAILABLE or MBE.LOOKUP_INCOMPLETE according to the actual observation. Preserve the supplied event name and mark dependent checks Not assessed; do not call the event invalid. If only Invoice prepayment classification is absent from REST, select the declared populated Manage Event Types export fallback before reporting an unresolved predicate. Revenue requires no prepayment check |
| Event Type not found, ambiguous, ineligible or unverified | Use the distinct Reference Outcome Rules and task codes below. REST omission of Invoice prepayment classification selects resolve_billing_event_prepayment, not an immediate terminal error. In its exact matched export row, PrepaymentRequest N and PrepaymentApplication N establish non-prepayment; a valid Y establishes prepayment, not eligibility. Missing/unreadable/stale/ambiguous export evidence retains the corresponding lookup finding; unknown flag values leave MBE.VERIFICATION_UNAVAILABLE. Never treat a header-only template or missing row as non-prepayment |
| Event without description | MBE.INPUT_REQUIRED only if the final Event Description cannot be obtained from authorized context: You must enter an event description when an event type is entered. Name the affected cases and request the missing business value once |
| Unresolved Cost Plan Type | Distinguish unavailable/incomplete lookup, verified no match, ambiguity, proven ineligibility and unverified eligibility through the catalog below. State separately any known original CostPlanTypeName and unresolved requested alternative. User action is None for a reader/coverage/eligibility-evidence gap; the implementation team must resolve it |
| Duplicate name | MBE.FIELD_INVALID when duplicate identity is established: The billing extension name must be unique. Reconcile identity instead of inserting another row; do not infer duplication from a failed lookup |
| Invalid order | MBE.FIELD_INVALID: ProcessingOrder must be a positive whole integer of at most 18 digits. Show the supplied value and affected case; request a whole integer without rounding or silently replacing it |
| Existing-value clear | MBE.EXECUTION_UNSUPPORTED for a requested nonempty-to-empty change in a supported optional update column. Name the field and affected record; the value is not malformed. The current native route has no qualified clear and restoration contract. Preserve the existing value and stop before package creation or submission. New optional blank initialization and an unchanged existing blank are different operations. Do not recommend another reference value or use a new-record default to hide the unsupported operation |
| Explicit null or wrong value type | MBE.FIELD_INVALID for JSON null or non-string change values. Explain the required string input and the difference between omission and an explicit clear; do not treat null as preservation or as a qualified clear token |
| Read-only field | MBE.FIELD_INVALID when the requested field change violates an established editability constraint. Preserve its original value; explain the applicable predefined, assignment, event-use or Process Configurator restriction and permissible business action |
| Lookup failure | Separate authentication, authorization, transport and incomplete acquisition from a successful query with no match |
| Unexpected import diagnostics | Whole-batch rollback and partial persistence are not established. Report uncertainty and reconcile each affected record through the owning workflow |
| Unknown submission outcome | Retain the owning workflow receipt and identifiers privately; reconcile before a retry. Do not blindly replay a mutation |
| Restoration cannot be verified | Report MBE.VERIFICATION_UNAVAILABLE with detail RESTORATION_UNVERIFIED, the affected cases and remaining mismatch. User action: None; implementation team completes independent readback. Do not report the test or restoration as passed |

## Task Error Catalog

For unresolved Event Types, the seeded selection fallback in
ora_reference_lookups.md takes precedence over returning a lookup or
classification blocker. Display the bundled seed table and request a choice
only if the user has not already selected a compatible listed event. Reuse a
prior compatible choice and record its SME-confirmed non-prepayment authority;
do not ask the user to repair REST/export coverage or resupply the same choice.
Retain the original lookup finding without claiming that lookup succeeded.
Proven conflicting target evidence or an actual native rejection is still a
finding; the seed list does not erase it.

These stable MBE codes are FSCR-authored reporting codes, not Oracle error
messages. Preserve an actual native code/message separately. Authoring categories
describe the cause; retain the repository governance failure class separately
(input validation, catalog mismatch, auth/authz, transport/environment, Fusion
API, process timeout, process failed, artifact persistence or approval blocker).
For example, denied lookup access is LOOKUP_UNAVAILABLE with auth/authz, not a
missing business input or a guessed missing role.

| Task Error Code | Authoring Category | Affected Fields and Cases | User Message | Owner | Next Action | User Action |
|---|---|---|---|---|---|---|
| MBE.INPUT_REQUIRED | MISSING_BUSINESS_INPUT | Only the actual missing required business fields and their dependent cases | A required business choice is missing: identify the field and why it is needed | User/SME | Ask once for the named choice after checking authorized context | Supply only that business choice; no technical IDs or implementation work |
| MBE.FIELD_INVALID | INPUT_CONSTRAINT | Supplied fields with a proven type, length, uniqueness, range or editability violation | The requested field value or change violates the stated constraint; show the actual rule and supplied value | Implementation/functional team | Explain the evidenced constraint and permissible correction; retain an actual native message separately | Correct the named business value only when it cannot be resolved under an existing authorized policy |
| MBE.LOOKUP_UNAVAILABLE | LOOKUP_UNAVAILABLE | BillingExtensionName, CostPlanTypeName or EventTypeName; affected lookup consumers only | The named lookup could not be completed; the supplied value has not been determined invalid | Implementation team | Identify the unavailable supported reader or observed access/service/transport failure; repair or route to its owner | None; implementation team resolves the reader/access issue |
| MBE.LOOKUP_INCOMPLETE | LOOKUP_INCOMPLETE | Reference or baseline fields with unverified scope, freshness, coverage, pagination, schema or contradictory rows | The named lookup is incomplete; the requested value cannot yet be assessed | Implementation team | Complete and verify the stated scope, pages and required fields. Preserve known originals and identify any unresolved alternative separately | None; implementation team resolves incomplete evidence |
| MBE.REFERENCE_NOT_FOUND | REFERENCE_NOT_FOUND | Supplied name absent from a fresh complete authoritative lookup in verified scope | The supplied name was not found in the verified scope; state that scope | Implementation team | Verify matching and scope, then identify permissible alternatives. Do not create setup implicitly or infer insert intent | None unless a genuinely missing business choice remains; then report MBE.INPUT_REQUIRED |
| MBE.REFERENCE_AMBIGUOUS | REFERENCE_AMBIGUOUS | Supplied name matching multiple distinct eligible business identities | More than one distinct reference matches the supplied name | Implementation team | Resolve complete business keys and scope. Present business-readable options only if a real discriminator remains missing | None for a technical matching gap; supply a named business discriminator only when required |
| MBE.REFERENCE_INELIGIBLE | REFERENCE_INELIGIBLE | Found EventTypeName or CostPlanTypeName with an evidenced failed selector rule | The selected reference does not meet the stated eligibility rule; name that proven rule | Implementation/functional team | Explain the observed rule and use an already authorized alternative-selection policy; otherwise obtain the required business choice | Choose an alternative only when no choice policy is already authorized |
| MBE.VERIFICATION_UNAVAILABLE | VERIFICATION_UNAVAILABLE | Found reference with unproved eligibility, or saved values without authoritative readback | The named eligibility or saved-state check cannot yet be verified; name the missing evidence | Implementation team | Obtain the authoritative evidence, including Invoice non-prepayment classification or full independent readback as applicable | None; implementation team completes verification |
| MBE.EXECUTION_UNSUPPORTED | EXECUTION_UNSUPPORTED | Every requested create/update/restore operation lacking a qualified supported executor | The requested operation has no supported executor in this scope; name the missing capability | Implementation team | Use the declared supported scope or resolve the missing owning capability; do not bypass validation or approval | None; another business value cannot repair a missing executor |

Apply each catalog row only to an observed condition or a source-established
implementation gap. Rows are possible outcomes, not a claim that every error
occurred. Include stage, exact field, affected operation/case IDs and sanitized
evidence reference in each actual finding. Do not place real tenant values or
private evidence in this reusable catalog.

## Consolidation and Stop Rules

| Situation | What Should Happen |
|---|---|
| More than one independent problem | Collect all established independent findings and show one concise Problem / Affected fields or cases / Owner / Next action / User action table. Preserve each distinct task code, cause and execution impact |
| One cause reported by several nodes/cases | Group only the same evidenced root cause in the same target/scope; list all affected nodes/cases. Multiple node citations for one missing capability are one finding, not multiple invalid-reference errors |
| A dependent check cannot run | Mark Not assessed - blocked by the named cause. Do not manufacture a second invalid-input error, no-match conclusion, eligibility failure or PASS |
| Planner stopped before graph execution | Explain the planner/source authoring failure and already established evidence gaps. Do not execute downstream nodes, extra lookups, imports or alternate interfaces to assemble the report |
| User already authorized any other eligible LOV value | Preserve that selection policy, resolve a different eligible value through the selected reader and record it in the eventual preview. Do not repeatedly ask the user to choose; unavailable choices remain an implementation-owned lookup finding |
| An error occurs after possible submission | State known changed/unchanged/unknown outcomes for each affected record and preserve the owning workflow receipt. Do not repeat the submission, claim rollback or automatically restore. Existing review-before-reversion instructions remain in force |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| MISSING | Required business input, reference authority or runtime capability is absent | Include the precise task error code and owner; only MBE.INPUT_REQUIRED asks for business input. Other missing capabilities stay implementation-owned |
| UNSUPPORTED | Requested operation is held or outside this task | Explain the boundary and preserve state |
| FAILED | Contract integrity, reference acquisition or verification fails | Preserve diagnostics and resolve the owning failure |
| ASSESSED_NOT_EXECUTED | Local assessment completed without Fusion mutation | Report validated facts separately from unknown target facts; do not claim saved-state success |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Local assessment | Exact task, operation, changed and preserved fields, consolidated task-coded findings, affected cases, owners, next actions, explicit user actions, dependent Not assessed checks, current node and safe resume stage |
| Future execution preview | Selected environment, exact identity, operation, complete intended delta, preserved settings, immutable artifact and owning runtime approval requirements |
| Submission recovery | Actual receipt state, known identifiers, last status and reconciliation path; never report initiation as terminal success |
| Result | Separate generated content, compiled registry, runtime readiness, not-run cases, actual terminal outcome and independently verified saved state |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Unavailable route | No direct REST, database, browser, legacy importer or alternate API substitution |
| Readiness blocker | No planner override to manufacture readiness; fixing a missing definition does not itself approve execution |
| Generic FSM route | Do not interpret a declared core.data-loader dependency or export/import flag as a task-qualified mutation path |
| Private material | Do not expose credentials, tokens, private evidence, internal source paths or actual tenant setup values in reusable skill content |
| Test request | No change to a source definition, no deletion of the two new FSCR-named records, and no claim of restoration without matching baseline readback |
