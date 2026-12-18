# Event Type Design Enforcement

Source: supplied functional review sections 3, 5–7 and 9–11, reconciled entity
validators and task migration service. These are business gates, not write APIs.
The developer explicitly requires the thirteen shipped seed names below to be
hardcoded as an immutable denylist. They were confirmed in
fusionapps/prj/pjf/db/data/PjfAllSetup/EventTypeSD.xml from exact source labels
FUSIONAPPS_11.13.27.01.0_LINUX.X64_261119.1523 and
FUSIONAPPS_11.13.26.10.0_LINUX.X64_261123.1200. Both files have SHA-256
d3fb8d9002bc9557e78d82d4aa0b833218dc4911b7df71848993951b84d228e6;
all thirteen rows declare PredefinedFlag=Y. This is a developer-selected
protection policy, not a claim that Oracle prevents every such edit.
An unmatched name is not proof of customer ownership. Do not hardcode source
numeric IDs: target IDs can differ. Existing identity, coverage and readiness
gates continue to apply. Read-only discovery remains allowed.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| EVT.DESIGN.CHILD_ADDITION | step | 22 | design_enforcement | valid->EVT.REF.CATEGORY;issues->EVT.ERROR | EVT.REF.BASELINE | stop | After baseline, evaluate only these design rules in order: Hardcoded seeded event-type protection, Create name collision, Explicit addition of an existing tax-association key. Evaluate each only when its Applies When condition holds, using existing identity/baseline facts without another lookup; defer all remaining rules to EVT.DESIGN |
| EVT.DESIGN | step | 51 | design_enforcement | valid->EVT.GATE;issues->EVT.ERROR | EVT.DEPENDENCIES | stop | All proposed configuration changes: evaluate only the remaining design rules; seed protection, create collision and explicit existing-child addition were already evaluated by EVT.DESIGN.CHILD_ADDITION |

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Early seed protection | At EVT.DESIGN.CHILD_ADDITION, evaluate the single hardcoded seed-protection rule first using the requested/resolved identity |
| 2 | Early identity and explicit child-addition policy | At EVT.DESIGN.CHILD_ADDITION, evaluate the single Create name collision rule and then Explicit addition of an existing tax-association key, using the completed identity/baseline facts; return issues for a failed rule |
| 3 | Remaining references and restrictions | After the early design stage, follow the declared category, tax and applicable usage nodes; resolve dependencies without re-evaluating early design rules |
| 4 | Remaining design and preservation policy | At EVT.DESIGN, evaluate every remaining applicable design rule; never silently correct conflicting intent |
| 5 | Qualification and handoff gate | Reach EVT.GATE only after every selected-operation rule passes; block while any applicable contract is incomplete |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Hardcoded seeded event-type protection; every single-row or bulk mutation proposal | Error | | A requested or resolved parent EventTypeName equals any of: Fee; Invoice Fee; Revenue Fee; Milestone; Invoice Milestone; Revenue Milestone; Invoice Progress; Revenue Progress; Other; Other Invoice; Other Revenue; Satisfaction Percent Rebooking; Satisfaction Percent Reversal. Block every serialized parent row and every linked tax or translation row targeting these names, including Description/date/flag changes, child-only additions or changes, and create requests that could upsert an existing seed. Treat case-only or leading/trailing-whitespace variants as protected for this guard without altering the native identity. A positively mapped translated or renamed alias of a protected parent is also blocked; an ambiguous mapping stays held | Reject before import-ready package, preview or submission. Report every affected input row and protected name; do not silently drop rows, rename, switch create to update, or offer a readiness waiver. A mixed proposal remains blocked until the caller explicitly revises its scope. Read-only inspection is allowed | No |
| Create name collision | Error | find_event_type_by_exact_name | An exact requested name matches a current parent or translation in either the REST identity evidence or the complete native snapshot; missing or conflicting coverage cannot establish absence | At EVT.DESIGN.CHILD_ADDITION, reject a duplicate create even for a customer-created type using both identity and complete-baseline facts; seed protection was evaluated first. Resolve the matched parent; never silently change operation, rename input or ignore an FSM-only collision | No |
| Ordinary event type | Error | | Revenue=N and Invoice=N | Require at least one Y; both Y is allowed unless a more specific restriction applies | No silent choice |
| To Date supplied | Error | | From Date is later than To Date | Equal dates are allowed; correct the intended dates | No silent date shift |
| Adjustments and Migration | Error | | Both are Y | Obtain a valid business choice; native input is not normalized by assuming a UI callback | No |
| Prepayment requested | Error | | Both request/application Y, Invoice not Y, Revenue not N, adjustments Y or items Y | Reject every conflict without silently rewriting supplied choices. Passing this combination check does not qualify an existing-type update or a create outside the separate bounded prepayment-create shape | No |
| New parent with a prepayment option selected | Error | read_event_type_complete_state | Proposed prepayment creation is not a collision-free non-protected new parent with exactly one option Y, RevenueFlag=N, InvoiceFlag=Y, AllowAdjustmentFlag=N, AllowItemFlag=N, a category resolved through the declared live lookup, an explicit valid From Date and optional valid To Date, blank native seed/reclassification cells, blank DFF storage and header-only tax/translation input | Permit complete-row request or application creation with MigrationFlag=N or explicit MigrationFlag=Y. Preserve explicit MigrationFlag=Y for either mode. Native import and complete readback cover both modes with MigrationFlag=N and request creation with MigrationFlag=Y. Product validators and a saved, independently reopened UI application type support application creation with MigrationFlag=Y; its FSM import/readback has not yet been executed and must not be reported as qualified native evidence. This application/Migration combination is explicitly supported by this create rule and follows the ordinary preview, approval and complete independent readback workflow without an additional qualification waiver. Every other applicable rule must pass; this does not expand existing-type maintenance. The DIRECT category and populated To Date used by historical fixtures are not runtime requirements. Keep other flag combinations, tax or DFF input combined with prepayment, sparse cells and supplied translation writes held until separately qualified. Require full native readback for the selected run; a successful test grants no execution approval | No |
| Existing parent | Error | read_event_type_complete_state | Rename, category replacement, protected seed/reclassification change, unqualified clearing or replacement of children/languages | Preserve identity and unrelated fields. Do not silently turn a create into an update | No |
| Existing processing flags or Migration change | Error | verify_event_type_usage | Billing events exist for protected flags/Migration; process-configurator usage protects Revenue/Invoice | Preserve protected settings; business-event existence is sufficient even before invoicing/recognition | No |
| Existing AllowAdjustmentFlag N to Y | Error | verify_event_type_usage | Type is assigned in invoice/revenue process configurators | Reject enabling; Y to N still needs all other checks | No |
| Existing AllowItemFlag Y to N | Error | verify_event_type_usage | Matching item-based billing events exist | Preserve Allow Item | No |
| Existing-parent extension compatibility | Error | verify_event_type_usage | A known referring extension conflicts with the resulting flags, known mixed I/R references exist, or neither qualified complete evidence nor the bounded normal-operation native_enforced decision covers this request | R requires revenue-only and I requires invoice-only. Evaluate this entity-level condition for every existing-parent update, including Description/date maintenance. Accept normal supported maintenance under the invariant contract below without demanding a complete global extension reader or seed-lineage certificate. Inspect all available positive references and reject every known conflict or mixed pair regardless of ordering. Already-inconsistent state and corruption repair remain outside delegation | No |
| Reserved satisfaction reversal/rebooking type | Error | read_event_type_complete_state | Existing protected type is targeted for editing | Keep reserved type read-only; a message mentioning name does not make rename a remedy | No |
| Explicit addition of an existing tax-association key | Error | read_event_type_complete_state | An explicit add-new request targets the same exact parent/business-unit pair already present in the fresh complete baseline | Reject at EVT.DESIGN.CHILD_ADDITION before unrelated usage checks. Do not reinterpret addition as an update or no-op. This rule does not reject legitimate existing-child reuse, comparison or a separately supported update intent | No |
| Tax association | Error | verify_event_type_tax_references | Ineligible or ambiguous BU/code, or existing child BU change | Require one exact implemented BU; validate a classification only when nonblank. New blank and verified nonblank associations are qualified in bounded native cases. A verified nonblank-to-nonblank code change under the unchanged parent/BU identity passed bulk maintenance; clearing an existing code is permitted only under Qualified existing tax-code clearing. Child BU is insert-only | No |
| Explicit stored-value clearing | Error | read_event_type_complete_state | The requested clear is outside Qualified Description/To Date clearing and Qualified existing tax-code clearing, lacks captured explicit intent, would clear a DFF cell, required field or language/child identity, or introduces an unrequested native empty cell | Permit only the separately qualified Description/EndDateActive or existing tax code profile below. Otherwise hold before import-ready preparation and name the exact field and clear request. Nullable entity metadata alone is not qualification. Do not copy Billing Cycles partial-column/header-only-translation mapping: this task retains its complete-row and synchronized-source-group contract. Omission preserves the fresh baseline; do not silently reinterpret a clear as preserve or a blank as permission. Optional blanks on a new record and explicit supported checkbox N transitions are separate operations. This is a current task-channel support boundary, not a claim that Fusion forbids other clearing | No |
| Qualified Description/To Date clearing | Error | read_event_type_complete_state | The request is not exactly one explicit Description or EndDateActive clear per ordinary customer-owned parent; combines it with another business-field delta; lacks a fresh complete acquired baseline; targets selected prepayment, populated DFF/context, nonblank seed/reclassification cells or target tax associations; lacks the synchronized source-group conditions; changes identity, category, dates other than the selected EndDateActive, flags, children or language keys; or any separate reference/usage/design check fails | Permit an explicit Description clear on the parent and all existing synchronized-group Description cells, or an explicit To Date clear on the parent only. Require one SourceLang, a unique Language=SourceLang row and equal baseline parent/group Descriptions; preserve all keys and every other value. Input validation owns exact complete-row empty-cell mapping. Never clear From Date, code, DFF or child identity. Evaluate existing-parent extension compatibility normally; unchanged protected flags need no unrelated global-usage absence proof. Distinct eligible parents may share one bulk package with per-row intent. Require independent complete native readback of every intended blank and every untouched parent/tax/language row. Already blank is no_change only after complete exact comparison. No temporary waiver or additional SME confirmation is required for this qualified profile | No |
| Qualified existing tax-code clearing | Error | read_event_type_complete_state | The submission is not exactly one explicit existing tax code clear on one ordinary customer-owned parent with exactly one existing tax association; includes another business-field delta or another changed parent; lacks a fresh complete acquired baseline; targets selected prepayment, populated DFF/context or nonblank seed/reclassification cells; changes parent/BU identity, parent values, translation rows or any unrelated row; or any applicable identity, reference, usage or design check fails | Permit clearing only OutputTaxClassificationCode while retaining the same existing parent and BU association. Preserve the complete parent, child keys and every existing translation row exactly, including the synchronized source-language group; input validation owns complete-row empty-cell serialization. Omitted tax input preserves the baseline; ambiguous blank/null input requires clarification. Verify the BU through the existing reference resolver; a blank resulting code has no tax-code membership to resolve. Evaluate existing-parent extension compatibility normally; unchanged flags require no unrelated global-usage absence proof. Require independent complete native readback showing the same child retained with blank code and all other values unchanged. Already blank is no_change only after complete exact comparison. Multiple-child or bulk clear submissions, combined field changes, child deletion, BU replacement and populated-DFF/prepayment combinations remain outside this profile. No temporary waiver or additional SME confirmation is required for this qualified profile | No |
| Delete or native rename/clear/child replacement | Error | | Rename, deletion, child replacement or a clear outside Qualified Description/To Date clearing and Qualified existing tax-code clearing is requested | Hold; deletion must never remove business usage to make a type eligible. The bounded qualified clear profile does not authorize other clears or sparse-column updates | No |
| Existing synchronized-source-group Description maintenance | Error | read_event_type_complete_state | Baseline has no translation rows, multiple SourceLang values, divergent parent/translation Descriptions, no unique row whose Language equals SourceLang, omitted/changed language identities, or unequal proposed parent/group Descriptions | The bounded qualified pattern explicitly supplies one new Description on the parent and every existing row in its synchronized source-language group; preserve every other parent/child field and verify the complete native readback. Other maintenance patterns stay held | No |
| New/replaced language identities, independent translations or implicit Description propagation | Error | | Selected native semantics/readback are unqualified | Hold these extensions until their selected operation is qualified | No |
| Existing-type prepayment maintenance outside the qualified checkbox-only profile | Error | read_event_type_complete_state | Existing-type prepayment changes do not satisfy the complete-row checkbox-only profile below, or a selected-prepayment parent has another requested delta | Hold before preview. Enabling, disabling and switching passed only for the explicit invoice-only N/N, Y/N and N/Y prepayment-mode transitions with adjustment/migration/item N. Other maintenance of selected-prepayment types remains held; new-create evidence alone grants no update support | No |
| Existing ordinary-cycle or prepayment checkbox serialization profile | Error | read_event_type_complete_state | The requested checkbox transition is not one of the qualified profiles, targets a protected or unverified owner, changes any other parent/child/language value, has populated DFF storage or target tax associations, changes category, has a missing/invalid From Date or an invalid supplied To Date, or has issues or an uncovered coverage_unknown restriction in any applicable usage family | Require a fresh complete baseline, unchanged existing revenue category, blank DFF and native seed/reclassification cells, no target tax rows, unchanged synchronized translations and every applicable identity/usage/design gate, accepting only the restriction-specific native_enforced decisions below. In field order Revenue, Invoice, Allow Adjustments, Migration, Allow Item, Prepayment Request, Prepayment Application, the ordinary cycle Y/Y/Y/N/N/N/N to N/Y/N/Y/Y/N/N to Y/N/Y/N/N/N/N to Y/Y/Y/N/N/N/N passed. For invoice-only Revenue N, Invoice Y and adjustment/migration/item N, all directions among prepayment modes N/N, Y/N and N/Y passed. Only the requested flags change; preserve the baseline category and dates, including a blank To Date, serialize all remaining cells from the fresh baseline and require complete independent readback. Untested combinations or target child/DFF preservation patterns remain held. These successful updates do not waive any usage restriction | No |
| DFF configuration or value changes | Error | | Any request to populate, edit or clear a global or context-sensitive DFF value, select/change/clear a context, supply raw Attribute values, create segment/context/value-set definitions or deploy flexfields | DFF value creation, editing and clearing are unsupported by this skill, for new and existing event types and both global and context-sensitive segments. Stop before import-ready preparation; do not silently drop the requested change or use the UI, a metadata export, archive download or a direct API as a fallback. Segment/context/value-set definition and deployment belong to their owning tasks. Preserve all unrequested stored values only within Existing populated DFF storage | No |
| Existing populated DFF storage | Error | read_event_type_complete_state | Complete baseline or untouched-cell preservation is missing, or the request exceeds the existing opaque end-date-only preservation case | The end-date-only opaque profile preserves all existing string Attribute cells and its qualified blank context without interpretation. Permit only an ordinary customer-owned existing parent, unchanged identity/category/flags/Description/tax/translations and seed/reclassification cells, with only EndDateActive changed and all normal date, ownership and extension checks satisfied. Copy every Attribute1 through Attribute15 cell and AttributeCategory exactly from the fresh complete baseline; require complete independent native readback. Do not populate, edit or clear DFF values, activate/switch contexts, or interpret a segment mapping. No DFF metadata export, deployment proof, UI action or archive download is required for this opaque preservation profile | No |
| Native create/update qualification | Error | read_event_type_complete_state | The selected serialization or preservation pattern falls outside ora_input_validation.md and the bounded maintenance rules in this file; the current acquired contract has a material incompatibility affecting the selected operation, or required baseline/evidence is missing, stale or incomplete; or any applicable identity, reference, usage, dependency or design result is issues, or a required usage restriction remains coverage_unknown without the declared native_enforced decision | Reject before import-ready preparation, preview approval or configuration submission. Require the current complete acquired baseline and all applicable rule results for the exact requested delta. Supported full-row ordinary creation, the separate bounded prepayment-create shape, the qualified checkbox-only profiles and bounded date, synchronized-source-group Description, Qualified Description/To Date clearing, Qualified existing tax-code clearing and tax maintenance retain their separate conditions, including the limited populated-string date-only preservation case. The separate standalone AllowItem profile below also permits its explicit single-cell maintenance shape. The qualified-operation matrix removes additional SME confirmation for proved behavior. Selected native method adjustment/Revenue/Invoice and billing-event Revenue/Invoice/Migration/item restrictions may use the bounded native_enforced contract; normal-operation extension compatibility may use its separate qualified invariant contract without asserting complete reader coverage. Never submit a known incompatible proposal | No |
| Evidence-scoped native validation | Error | verify_event_type_usage | A native_enforced decision exceeds the explicit qualified restriction matrix, lacks verified supporting evidence, has an observed material schema/validator incompatibility affecting that restriction, conceals a known positive conflict, or leaves another applicable restriction uncovered | No additional SME confirmation is required for the qualified restrictions below. Accept only the matched component decision; retain unknown reader coverage and disclose reliance on native rejection. All remaining component/design/identity/preservation gates still apply. An unproved operation requires technical qualification or authoritative coverage, not a blanket SME exception | No |

## Fixture Choices and Qualification Boundaries

DIRECT and a populated To Date were values in the qualification fixtures, not
business requirements. A new parent uses the current category lookup; an
existing parent preserves its category. From Date remains required, To Date is
optional, and date ordering is checked when To Date is supplied. Preserve a
blank existing To Date without inventing one; an explicit request to clear a
stored nonblank date is permitted only under Qualified Description/To Date clearing; other clear requests must satisfy their own separately qualified profile.

This source-backed removal of independent value restrictions does not claim
new live test cases. The existing checkbox-transition families, full-row
preservation limits and current schema/validator compatibility checks remain
safety boundaries. A newer release/build alone is not an incompatibility or
reason to require qualification. Do not remove them simply
because they were described alongside fixture values. In particular, each
applicable usage restriction needs its own declared enforcement/coverage result;
one valid checkbox combination cannot waive another protected field's check.

## Qualified Operations Without Additional SME Confirmation

The following evidence is accepted for its stated scope. Do not ask for a
separate SME endorsement of these completed qualifications. This does not waive
execution approval, seed protection, current reference validation, known-conflict
checks, preservation checks, or the repository's ordinary human merge reviews.
No row grants general certification of every checkbox combination. Historical
test-release references are provenance, not a maximum supported release.

| Qualified Operation or Restriction | Accepted Evidence and Scope | Remaining Technical Conditions |
|---|---|---|
| Ordinary single and bulk creation | Complete native readback of explicit ordinary rows, materialized defaults, generated translations and bounded blank/nonblank tax additions | Exact collision/ownership, current schema/category and any requested BU/tax checks; no usage lookup for a genuinely new parent |
| Bounded date and synchronized-source-group Description maintenance; qualified bulk tax maintenance | Exact intended deltas and complete untouched parent/tax/translation comparisons | Preserve the existing bounded design profiles, fresh complete state and applicable extension coverage; existing-code clearing uses its separate profile, while BU replacement and independent translation writes remain held |
| Explicit synchronized Description and To Date clearing | Separate ordinary-parent clear requests succeeded in one two-parent native import and independent full-task readback: parent plus both synchronized language Descriptions became blank for one parent, and only EndDateActive became blank for the other; every other parent, tax and language value matched the pre-clear snapshot | Only Qualified Description/To Date clearing; explicit intent, complete rows/current metadata, blank DFF/seed/reclassification cells, no target tax rows, unchanged synchronized language identities and all normal protection/reference checks. No implicit clear, sparse update, tax-code clear or wider combined-delta inference |
| Explicit existing tax-code clearing | Separate new UI and FSM fixtures retained their BU association after populated-code removal. UI Save and Reopen showed blank code; independent full native FSM readback showed exactly the requested tax-code cell changed with parent and translations preserved and all pre-run configuration unchanged | Only Qualified existing tax-code clearing; one ordinary parent with one existing BU association, explicit intent, full current rows/metadata, unchanged identities and values, blank DFF/seed/reclassification cells and all normal protection/reference/extension gates. No fixture name, BU name, literal code, date or runtime is a customer requirement |
| Existing populated-string DFF preservation | Existing string Attribute cells preserved by complete-baseline end-date-only updates under blank context, including a separately verified one-deployed-segment case | Opaque carry-through only; no new DFF values, nonblank context, typed variant or checkbox-with-populated-DFF support |
| Separate request/application prepayment creation | Both original invoice-only prepayment-create vectors and separate PrepaymentRequest=Y with MigrationFlag=Y creation passed complete readback. Source validators and UI Save/reopen additionally support PrepaymentApplication=Y with MigrationFlag=Y; FSM import/readback for that application combination is not yet executed | Permit either prepayment mode with MigrationFlag=N or explicit MigrationFlag=Y only under the complete-row create profile above. Retain ordinary approval and independent native readback; do not infer omitted-column defaults, existing-type update support or other combinations from this create support |
| Complete-row checkbox maintenance | All seven flag directions and both direct prepayment switches passed complete readback and restoration | Only the stated checkbox profiles; other preservation and usage requirements remain independent |
| Invoice/revenue configurator protected flag restrictions | Native adjustment activation and all four Revenue/Invoice-by-method-kind rejection branches passed with exact row-bound diagnostics and independent readback | The matched method component may return native_enforced for each qualified flag restriction; no method population-completeness claim |
| Billing-event Revenue/Invoice/Migration and item-disable restrictions | Native Revenue, Invoice and Migration rejections passed. A separate standalone AllowItem Y-to-N request directly reached PJF_EVENT_TYPE_ITEM_CHK with an unchanged used parent. Two adjacent standalone disables succeeded and changed only their selected cell; a distinct validated restoration and full original-state comparison passed | The matched billing-event component may return native_enforced for the qualified restriction and serialization profile; retain unknown reader coverage. The item predicate uses the exact unchanged event code and parent ID. No additional SME endorsement; no global unused or atomic rollback claim |
| Extension compatibility | All three selected-parent native incompatibility branches with unchanged readback; opposite-process extension association rejected both directions; both reviewed release SD pairs have ten compatible/null defaults and no shared I/R seed target; dependent extension validation reviewed | Normal supported maintenance may return native_enforced under the invariant contract below, retaining unknown reader coverage. No additional SME execution gate or mandatory complete extension export. No live already-populated mixed-state, source-to-target lineage or all-reference inspection claim |

Support applies to Fusion release 26.10 and all later releases.
Native enforcement is not pinned to the historical
11.13.27.01.0 test runtime or a thirty-column count. Retain integrity-checked
qualification evidence and evaluate the current task's compatible field,
identity and preservation contract through the existing workflow. No fresh
source lookup, qualification or SME endorsement is required solely for a later
release/build or different SD label/hash. An observed breaking change to the
specific field mapping, required attributes, preservation or relied-on validator
behavior blocks only the affected operation with a concrete diagnostic.
Compatible metadata additions and field reordering do not constitute a break.
Use the authored source-backed contracts and recorded qualification facts as
the reusable baseline. The customer need not obtain the author's private raw
qualification artifacts, re-fetch SD files or rerun historical tests for release
eligibility. Current-run identity, baseline, approval and readback evidence
remain required through the existing workflows.
Evaluate every requested delta independently: a covered Revenue/Invoice check
does not automatically cover a simultaneous Migration or item-use restriction.
Migration and item disable each need their own qualified decision or complete
authoritative reader evidence; one covered restriction does not waive another. Reject every
known positive conflict before preview, even when its rejection is qualified.
An authorized preview must disclose each native_enforced component and unknown
coverage. Submit through the public owner once, preserve original per-row native
errors and partial successes, and reconcile every attempted and untouched
parent/tax/translation through independent complete readback. Never assume
atomic rollback, replay an uncertain load, remove usage or automatically repair
references. An unresolved earlier outcome blocks further submission.

## Normal-Operation Extension Enforcement

The supported task maintains ordinary customer-owned setup through Fusion's
standard business layer; it does not repair known inconsistent extension data.
The reviewed source establishes the normal-state compatibility invariant:
DefaultEventTypeId validation uses the CallingProcess-bound event-type list and
declares CallingProcess as a dependency. Normal invoice associations require
invoice-only flags and normal revenue associations require revenue-only flags.
Live opposite-process association attempts were rejected in both directions.

Both exact 26.10 and 27.01 BillingExtensionSD and EventTypeSD pairs are identical:
ten extension roots, eight compatible defaults to Invoice Fee, Revenue Fee,
Invoice Progress or Revenue Progress, and two blank Process Configurator defaults.
No shipped event-type identity is shared by I and R extension defaults. The seed
files establish shipped compatibility; they are not a current tenant snapshot
or a source-to-target identity map. DefaultEventTypeId seed-data search found
only this owning SD in both reviewed release series.

The existing-parent validator checks one referring extension. Under this
normal-state invariant, referring extensions have the same compatible calling
process, so that check preserves compatibility. Its combined, I-only and R-only
incompatibility branches passed isolated native tests with independent unchanged
readback. This is the explicit basis for normal-operation delegation; it does
not claim that the implementation iterates every reference or that an existing
mixed-state repair test ran. Hypothetical prior corruption alone does not impose
a complete-reader or separate SME execution gate on normal supported maintenance.

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Normal existing-parent extension compatibility | Error | verify_event_type_usage | The requested update is outside the qualified serialization/preservation scope, required invariant evidence is unavailable or an observed material contract/validator incompatibility affects this request, business validation is bypassed, a prior outcome is unresolved, or any known reference is incompatible or mixed | Accept the extension component's native_enforced outcome only for normal supported maintenance with exact parent and proposed flags, integrity-checked qualification/invariant evidence and no known contradictory state. Preserve coverage_unknown, disclose native enforcement before the owner executes, retain row-level native diagnostics and require full independent readback. A complete export or independent seed-lineage map is not required solely for this decision. Do not infer that any reader is complete or that the parent is unused | No |
| Known inconsistent or mixed extension state | Error | verify_event_type_usage | Evidence shows incompatible or mixed I/R references, nonstandard seed-mode reference changes, suppressed normal business validation or a reported data-integrity issue affecting this parent | Reject before preview in either reference order, even if the first extension would accept the proposed flags. Do not automatically remove references, change their calling process, infer safety from another row's error or use an alternate route. Diagnosis/repair belongs to the owning workflow; no ordinary native_enforced decision covers it | No |

## Standalone Item-Setting Qualification

A standalone AllowItemFlag Y-to-N native request reached PJF_EVENT_TYPE_ITEM_CHK
on a parent whose Revenue/Invoice flags were unchanged at N/Y. Independent
readback confirmed that parent was unchanged. Two other candidates with Y/N and
Y/Y flags changed only AllowItemFlag to N; a separate validated N-to-Y restoration
preserved all other state and returned the complete export to its original state.
The native item predicate is one parameterized query for exact EventTypeId,
resulting I/R/B EventTypeCode and ItemEventFlag Y. Direct live rejection was
observed for I; source review establishes the same predicate for R/B bindings,
without claiming additional live used-item cases. No REST absence was inferred.

The previous paired Revenue/item rejection remains separate stronger-guard
evidence for its exact same-parent profile. It is not the direct item test and
is no longer required as a companion change for standalone item enforcement.
For the already qualified ordinary cycle, the Revenue/Invoice code changes along
with item disable. Direct unchanged-code evidence cannot replace its stronger
guard: require the qualified Revenue/Invoice/Migration view reading every
PJB_BILLING_EVENTS row for that same EventTypeId, without item or event-code
filters. This is a superset of matching item usage and was separately reached in
the paired native test. Record covered_by_stronger_billing_guard only for that
same parent, immutable request and supported cycle; a guard on another row or an
extra change added only to manufacture eligibility cannot satisfy it.

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Standalone AllowItemFlag maintenance | Error | read_event_type_complete_state | Any other parent/child/language cell changes, identity or ownership is unresolved/protected, the baseline or current native schema is incomplete, DFF storage is populated, target tax associations exist, a native seed/reclassification cell is changed, or another applicable usage/extension restriction is uncovered | Permit only the explicit single-cell Y-to-N or N-to-Y change on a complete fresh baseline with blank DFF storage, no target tax rows and all existing translation identities/values preserved. Keep Revenue/Invoice and resulting event code unchanged, preserve category/dates/all remaining cells, and require full independent readback. Apply every separate design gate; do not extend this storage profile to clears, DFF, tax or translation changes | No |
| Standalone item disable or item disable in another qualified checkbox profile | Error | verify_event_type_usage | The matched item restriction lacks complete authoritative reader evidence or its exact qualified native_enforced decision, its bound parent/code differs or an observed material contract/validator incompatibility invalidates this restriction, a known matching item event conflicts, or another requested restriction is uncovered | Accept the exact direct item predicate only with unchanged event code, or the explicit stronger same-parent guard for its already qualified ordinary cycle. Otherwise hold. Known positive usage rejects before normal preview. A native error in another batch row or an unrelated earlier error never qualifies this parent. No extra Revenue/Invoice/Migration change is needed or may be added merely to manufacture eligibility | No |
| Qualified source-profile seed exclusions | Error | verify_event_type_usage | Any target parent or linked tax/translation row resolves to a conservatively excluded seed identity or alias supplied by an independently qualified target-bound map | Reject the write. Preserve the thirteen-name guard and every positively mapped or conservatively qualified alias; candidate source-ID matches add protection but do not prove target lineage | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_event_type_by_exact_name | Every create collision check or existing-parent discovery | Positive identities and coverage from the selected response-language GET | ora_reference_lookups.md |
| read_event_type_complete_state | Every create collision check, existing state or post-change verification | Exact parent, children, languages and preservation coverage | ora_reference_lookups.md |
| verify_event_type_usage | Every existing-parent update for extension compatibility, including description/date maintenance; additional billing, method and item families only when the protected delta requires them | Every applicable usage family and extension calling process; retain separate component-node evidence | ora_reference_lookups.md |
| verify_event_type_tax_references | Tax association | Unique implemented BU and eligible code | ora_reference_lookups.md |

## Review Scenarios

| Scenario | Expected result |
|---|---|
| Revenue Y / Invoice Y, no special restriction | Do not invent a universal combined-use prohibition |
| New request/application type with the qualified explicit vector and no extra input | Both separate create shapes may pass after applicable identity/category/baseline checks; native checkbox omission or existing-type update is not implied |
| Existing type requests a prepayment toggle or switch | Evaluate the qualified complete-row checkbox-only profile and all applicable usage gates; accept a declared native_enforced restriction, but hold other combinations and every uncovered unknown restriction |
| To Date equals From Date | Pass the date comparison |
| Category exists but is disabled/end-dated | Do not invent an enabled/date membership filter for this task |
| Used type asks for a protected setting change | Reject that change; do not remove references automatically |
| Mixed batch with invalid adjacent tax references | Preflight rejects invalid references. If a native load partially succeeds, preserve every row outcome and independently reconcile attempted and untouched state; never infer rollback from one error |
| Current native parent is missing from the REST identity list | Reject a same-name create from the positive native snapshot; a REST zero is not proof of absence |

## Seed Protection Review Scenarios

| Scenario | Expected result |
|---|---|
| Update Description or To Date for any of the thirteen hardcoded names | Reject, even if a complete baseline is available and no usage exists |
| Add or change a tax association under a protected name without changing parent fields | Reject the linked-child mutation |
| Change a translation under a protected name | Reject the linked translation mutation |
| Create using a protected name, including when a task export omits the seed | Reject; absence from an export never overrides the hardcoded protection |
| Target a protected name using a different target EventTypeId | Reject by the protected name; never use source numeric IDs as a bypass |
| Case-only or surrounding-whitespace variant of a protected name | Reject conservatively; do not normalize the submitted identifier and proceed |
| Mixed proposal with one protected name and one customer-owned candidate | Report the protected row and block the proposal; require explicit revised scope before preparing a reduced package |
| Unlisted name or translated identity with unresolved ownership | Do not infer customer ownership or readiness from this denylist; apply existing identity and coverage gates |
| Read-only discovery of a protected name | Allow the selected read workflow; no mutation is authorized |

## Native Presence Qualification Evidence

The following records the historical qualification basis for the design-owned
serialization profiles; it adds no independent input-validation rule.

Require the complete acquired headers. For updates fill every unrequested value from a fresh complete baseline; never turn missing user input into an empty cell. Included empty cells follow native null assignment, not a leave-unchanged convention. Sparse columns, clears outside Qualified Description/To Date clearing and Qualified existing tax-code clearing, and whitespace normalization remain outside scope. Explicit ordinary-create values and a new blank-code tax child passed native readback on 11.13.27.01.0. A separate end-date-only update passed with all other 29 parent columns, existing tax and both translation rows unchanged. A separate explicit Description update passed with the parent and every existing synchronized source-language row supplied the same new Description; all other parent fields, tax rows, language identities and unrelated rows were unchanged. Two-parent bulk create with explicit invoice-only and combined Revenue/Invoice flags and a new nonblank tax association also passed. Subsequent two-parent bulk maintenance passed a verified nonblank-to-nonblank tax-code change, a new nonblank tax association on an existing parent, and explicit date/Description changes while preserving every other field and unrelated row. A separate complete-baseline end-date-only update also preserved all fifteen existing nonblank string Attribute cells under a blank AttributeCategory, both translations and every unrelated exported row on runtime 11.13.27.01.0. This qualifies opaque storage carry-through for that bounded pattern, without interpreting segment meanings; DFF value creation and editing remain unsupported. A separate two-parent create passed full native readback for PrepaymentRequest/PrepaymentApplication Y/N and N/Y, with explicit RevenueFlag=N, InvoiceFlag=Y, AllowAdjustmentFlag=N, MigrationFlag=N and AllowItemFlag=N, DIRECT category, explicit From/To dates, blank DFF storage and header-only tax/translation input; both parents matched all thirty requested cells, generated translations matched, and all prior parent/tax/translation rows were unchanged. This adds only the bounded prepayment-create shape specified in design enforcement; existing-type prepayment maintenance follows the separately qualified checkbox-only profiles in design enforcement; other maintenance and combinations remain outside qualification. Automatic propagation, independent translations, mixed source groups, DFF value changes or preservation variants outside the existing opaque end-date-only profile are outside this qualified presence/preservation contract and must be rejected. Complete native checkbox-only updates passed on runtime 11.13.27.01.0 with all seven Y-to-N and N-to-Y directions, both prepayment disable/enable paths and both direct request/application switches. Each batch matched all thirty resulting parent cells and preserved the complete tax/translation snapshots and unrelated parents. This qualifies only the complete-row checkbox profiles in design enforcement; it does not qualify omitted fields, new defaults, populated-DFF checkbox editing, complete usage readers or native all-reference delegation. Separate complete-baseline standalone AllowItemFlag Y-to-N and N-to-Y maintenance also passed exact single-cell and full-state readback. A used invoice-only candidate reached the direct item-specific native rejection and stayed unchanged. This adds only the standalone profile in design enforcement, with unchanged Revenue/Invoice code, blank DFF storage, no target tax rows and unchanged complete translations; it does not add arbitrary combinations or reader completeness. Accept only the explicit full-row serialization and preservation patterns described here, subject to every separate design and usage gate; schema discovery or a successful negative test does not qualify another mutation pattern

## Native Clearing Qualification

A separate live FSM qualification on 25 November 2026 used two newly created
ordinary customer-owned parents with populated Description and To Date, blank
DFF/context and seed/reclassification cells, no target tax associations and two
synchronized language rows each. Both parent updates succeeded. Independent
complete native export verified exactly four changed cells: three Description
cells (one parent and two translations) and the other parent EndDateActive. All
other selected and pre-run parent/tax/translation cells were unchanged. The
temporary authoring-test waiver remains historical test evidence; normal use of
the qualified profile needs no waiver. This is FSM saved-state qualification,
not UI parity for those parent fields, DFF clearing or arbitrary update certification.
Tax-code clearing has its own separate qualification below.
No fixture name, category, literal date or exact runtime becomes a customer
restriction; apply current-contract compatibility under the existing release policy.

## Existing Tax-Code Clearing Qualification

Independent UI Save and Reopen and native FSM import/export verification on
25 November 2026 established explicit nonblank-to-blank classification on
one existing implemented-BU association of an ordinary customer-owned parent.
The same child remained; complete FSM comparison found only the intended
OutputTaxClassificationCode cell changed, with all parent values, both existing
translations and all pre-run rows preserved. The tested scope uses blank
DFF/context and seed/reclassification cells and no selected prepayment.
The temporary qualification waiver is historical evidence, not a normal-use
requirement. Apply Qualified existing tax-code clearing without that waiver
or additional SME endorsement. This adds no child deletion, BU replacement,
multiple-child/bulk clearing or combined business-field changes. Preserve the
26.10-and-later compatibility policy; qualification fixture choices and exact
header counts are not runtime restrictions.
