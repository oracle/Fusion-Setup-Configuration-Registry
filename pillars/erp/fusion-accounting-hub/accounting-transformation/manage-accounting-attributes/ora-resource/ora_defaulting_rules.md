# Accounting Attributes Defaults

These are explicit skill defaults for an approved customer-setup route, not a
claim that every UI create path or internal seed-data session uses them. The
developer's requested policy is to make a new eligible source the default when
none exists, including when existing assignments are all nondefault. Defaults
never override an explicit valid value or convert an existing-row no-op to PATCH.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| AssignmentOwnerCode | C | POST in this customer-setup skill, only when the live loader requires a value; otherwise allow the server to populate ownership | No; an explicitly supplied S or other owner is unsupported | |
| DefaultFlag | N in loader / false semantically | POST of ACCRUAL_REVERSAL_GL_DATE with omitted default | No; explicit true is invalid rather than silently corrected | resolve_accounting_attribute |
| DefaultFlag | Y in loader / true semantically | POST of an attribute other than ACCRUAL_REVERSAL_GL_DATE with resolved level EVT_CLASS_ONLY, omitted default, complete zero existing assignments and only one new source proposed for this attribute scope | No; an existing different source or multiple proposed sources blocks under design enforcement; never use N as a fallback | find_attribute_assignments |
| DefaultFlag | Y in loader / true semantically | POST of an attribute other than ACCRUAL_REVERSAL_GL_DATE with resolved level EVT_CLASS_JLT or EVT_CLASS_AAD, omitted default, zero persisted defaults and no explicit or earlier generated default reserved in the same request group | No; explicit Y/N takes precedence. Applies to empty scope and to existing all-N assignments alike | find_attribute_assignments |
| DefaultFlag | N in loader / false semantically | POST of an attribute other than ACCRUAL_REVERSAL_GL_DATE with resolved level EVT_CLASS_JLT or EVT_CLASS_AAD, omitted default, and exactly one persisted or planned default in its group | No; preserve explicit choices and the existing default; never silently switch it | find_attribute_assignments |
| SourceOriginCode | Null/omitted | New ordinary non-formula source assignment when the live contract allows absence | No; reject invented formula origin on an ordinary source | |
| Formula source tuple | Returned SourceApplicationId, SourceTypeCode F, SourceCode and SourceOriginCode | Explicit or omitted-category formula selection after unique scoped resolution; preserve returned null origin only when evidenced | No; reject conflicting input and never synthesize C/S origin | resolve_attribute_formula |
| EventClassAccountingAttributeId and audit/version fields | Omitted or blank according to current loader template | POST | No; never synthesize a server-generated value | |
| Replacement DefaultFlag | Preserve the exact old assignment flag unless explicitly changed | POST leg of a requested paired source replacement; evaluate before ordinary new-row default derivation | No; an old N stays N even if the group has no default. Validate preserved Y against the paired final state and ordered execution contract | find_attribute_assignments |
| Omitted PATCH attributes | Preserve exact current value; omit unchanged columns when the loader permits | PATCH | No | find_attribute_assignments |

## Default Selection Procedure

Apply the Automatic Source Mapping Procedure first for assignment-create
requests. The procedure below derives DefaultFlag for the resulting new rows;
it does not select additional sources.

1. Resolve attribute metadata and complete persisted sibling state before
   calculating a flag. Group by owning ApplicationId, EventClassCode and
   AccountingAttributeCode, not by SourceCode or source application. Resolve
   exact existing matches/no-ops first; preserve their returned flag when it
   was omitted, rather than treating them as new sources.
2. For paired source replacement, preserve the old flag before ordinary create defaulting; never derive Y merely because the old N row is being reinserted. A preserved Y requires ordered replacement, not a coexisting second default. Preserve explicit Y/N. For PATCH, omission preserves the existing flag even
   when no default exists. ACCRUAL_REVERSAL_GL_DATE always takes the N exception;
   explicit Y is a validation error. EVT_CLASS_ONLY follows its single-source
   gate and requires Y, not the additional-source N branch.
3. For EVT_CLASS_JLT/AAD, count persisted defaults across all sibling owners.
   More than one, unknown flags or incomplete state blocks automatic selection.
   Do not subtract a requested deletion/unset of an existing default to justify
   creating Y automatically: that is an explicit switch requiring the separate
   ordering/transaction gate, not the no-default case.
4. Inspect the whole request group for explicit Y choices before filling any
   omissions. A single explicit new/default-PATCH Y reserves the choice;
   conflicting explicit/persisted choices block under design enforcement.
   Otherwise, if no persisted default exists, give the first omitted-flag new
   row in stable caller/file order Y and the remaining omitted-flag new rows N.
   Explicit N rows stay N. If order is unavailable and multiple new candidates
   remain, ask which should be default; never use REST response order or sorting
   by source name. Do not skip an invalid earlier row to silently pick another.
5. Do not mark default validation passed with empty evidence or from exact-new-tuple absence. Retain a derivation receipt: group identity, resolved assignment level,
   persisted assignment/default counts and complete-scope evidence, explicit
   choices, selected row/order and generated values with reasons. Include these
   decisions in the preview and reconcile them against prepared archive rows.
   Final Task Hook validation must preserve explicit-versus-generated provenance
   and evaluate the same group against current preapproval evidence. If it
   changes the decision, return for regeneration/revalidation, not in-place
   editing or a silent switch. Do not refresh this decision after approval.

If an unrecognized assignment level or a target requirement conflicts with
these defaults, stop for the missing contract. Never guess an application,
event class, attribute, source kind, source code, formula origin, or server key.
An omitted event class may be filled only by the exact sole-class resolution
contract in resolve_attribute_event_class; it is not an arbitrary default.

## Automatic Source Mapping Procedure

This is the developer-requested assignment policy, not a claim that Oracle
automatically populates these mappings. Run it only for new-assignment intent
in the already selected application/event classes, including source-file
creation. Do not expand scope from one event class to all application classes.

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Entered Currency Amount / Entered Amount source | DEFAULT_AMOUNT in the owning application for ENTERED_CURRENCY_AMOUNT | New-assignment request; this canonical attribute is neither explicitly addressed nor already assigned | No | resolve_assignment_source |
| Entered Currency Code source | DEFAULT_CURRENCY in the owning application for ENTERED_CURRENCY_CODE | New-assignment request; this canonical attribute is neither explicitly addressed nor already assigned | No | resolve_assignment_source |
| Conversion Date source | One eligible existing source for the exact catalog attribute named Conversion Date | Same scope and precedence conditions; only when the complete eligible candidate set is nonempty | No | discover_attribute_source_candidates |
| Accrual Reversal Accounting Date Source | One eligible existing source for ACCRUAL_REVERSAL_GL_DATE; DefaultFlag remains N | Same scope and precedence conditions; only when the complete eligible candidate set is nonempty | No | discover_attribute_source_candidates |
| First Distribution Identifier source | One eligible existing source for DISTRIBUTION_IDENTIFIER_1 | Same scope and precedence conditions; only when the complete eligible candidate set is nonempty | No | discover_attribute_source_candidates |
| Conversion Rate source | One eligible existing source for EXCHANGE_RATE | Same scope and precedence conditions; only when the complete eligible candidate set is nonempty | No | discover_attribute_source_candidates |
| Conversion Rate Type source | One eligible existing source for the exact catalog attribute named Conversion Rate Type | Same scope and precedence conditions; only when the complete eligible candidate set is nonempty | No | discover_attribute_source_candidates |

| Required Value | Derivation Order | Readiness Rule |
|---|---|---|
| Canonical attribute scope | Normalize both entered-amount labels to ENTERED_CURRENCY_AMOUNT, then resolve current catalog metadata for each policy attribute and user input | Work once per ApplicationId, EventClassCode, AccountingAttributeCode. The Entered Amount entry is not another optional mapping and must not produce a second row or candidate search. Never invent codes for name-resolved attributes. |
| Explicit-user precedence | Inspect the entire normalized user request before applying any automatic mapping | Any explicit source choice, replacement, deletion, flag change, exclusion, or instruction to leave an attribute unassigned suppresses automatic mapping for that attribute/event class. Preserve every valid explicit choice and flag; conflicting or invalid explicit input follows normal validation, never a silent fallback. A mapping in one event class does not suppress defaults in another selected class. |
| Existing assignments | Read the complete persisted attribute scope before selecting a source | If already assigned and not explicitly addressed, preserve all existing rows and flags and generate no additional mapping, replacement, or default repair. Exact user-requested matches retain the existing no-op rules. Incomplete state cannot establish an unassigned attribute. |
| Fixed source mappings | For unassigned, unaddressed entered amount/currency scopes, resolve their exact policy SourceCode in the owning application and validate the source tuple and eligibility | Reuse one existing source; generate at most one new assignment per scope. Missing or ineligible fixed sources are dependency blockers, not permission to choose another source, create a source/EventSources, or borrow one from another application. |
| Conditional source selection | Only for skill-initiated source selection in an unaddressed, unassigned conditional scope; never for a user-specified mapping | Technical eligibility alone is insufficient. Use the business purposes below and existing reviewed source definitions or approved attribute-specific mappings; do not infer suitability from datatype, alphabetical order, or a similar name alone. Select the sole suitable source or sole evidenced preference. With no suitable source record skipped_no_eligible; with multiple equally suitable choices record skipped_ambiguous. In both cases generate no row, retain the reason, continue other scopes, and never ask a selection or inclusion question. Explicit instructions follow normal validation, never this skip policy. |
| Generated-row merge | Combine selected mappings with explicit rows by canonical attribute scope and full six-field assignment identity | Explicit input suppresses generation for its attribute before merging; never generate an extra default alongside it. Repeated automatic aliases collapse to one candidate; retain normal validation for conflicting or duplicate explicit rows. Validate final required fields and all source eligibility/design rules before DefaultFlag derivation. |
| Provenance and handoff | Retain explicit-versus-generated origin, candidate eligibility evidence, selection key, existing-state receipt, and zero-candidate outcomes | Include all generated mutations in archive-record validation, the normal Task Hook preview/approval, and later verification. If current preapproval evidence changes the chosen mapping, cancel and revalidate a fresh preflight and Task Hook validation; never edit the approved immutable archive or reselect during status/verification. No-op when all requested and automatic work is already satisfied. |

“By default” here means automatic source selection. It does not force
DefaultFlag Y or override the existing accrual-reversal exception. A skipped
conditional mapping does not certify overall accounting readiness. Do not run
this policy on browse/search, sample-only, standalone PATCH/DELETE/replacement,
export, or later status/verification requests.

## Mandatory Mapping Coverage Receipt

AA.APPLY_DEFAULTS must emit one outcome for every combination of selected owning
application/event class and each of the seven canonical policy attributes above.
Build this matrix before generating rows; do not reconstruct it from rows that
happened to reach the loader. Two selected event classes require fourteen
outcomes, not necessarily fourteen writes. Resolve name-only catalog codes
before recording their canonical scope; unresolved catalog identity blocks.

| Outcome | Required Evidence | Generated Mapping |
|---|---|---|
| explicit | Normalized user instruction for this exact attribute/event class, including exclusion, plus its independent validation result | None from the automatic policy; validate requested rows normally, and block invalid explicit input |
| existing | Complete persisted sibling receipt and preserved existing tuples/flags; no explicit instruction | None; do not repair or replace |
| generated_fixed | Complete empty sibling receipt and exact eligible owning-application DEFAULT_AMOUNT or DEFAULT_CURRENCY tuple | Exactly one matching generated assignment |
| generated_conditional | Complete empty sibling receipt, complete owning-application-only candidate review, business-fit reasons and evidence-backed unique selection | Exactly one matching generated assignment; never a 602/Y candidate |
| skipped_no_eligible | Complete empty sibling receipt and completed automatic conditional review with zero suitable candidates and definite exclusion reasons | None; no question; valid only for an unaddressed conditional policy attribute |
| skipped_ambiguous | Complete empty sibling receipt and completed automatic conditional review leaves multiple equally suitable choices with no unique evidenced preference | None; record the ambiguity and continue without asking; never apply to an explicit mapping |
| blocked | Failed, partial, conflicting or unresolved required evidence, or a missing/ineligible fixed source | No mutation readiness; identify the scope and missing evidence |

Each receipt carries canonical scope, policy attribute, outcome, evidence
references, explicit/generated provenance, and selected tuple if applicable.
An explicit or existing outcome needs no speculative candidate discovery.
For generated/skipped outcomes, candidate completeness is mandatory. The
mapping receipt is separate from the existing DefaultFlag derivation receipt;
neither a zero-row capture nor a generic passed flag proves policy coverage.
AA.ENFORCE_DESIGN owns the blocking reconciliation against the prepared archive data.

## Conditional Business Suitability

| Conditional Attribute | Required Business Meaning |
|---|---|
| Conversion Date | Date intended for exchange-rate conversion; an arbitrary transaction or accounting date is not automatically the conversion date |
| Accrual Reversal Accounting Date | Date intended for the reversal entry; do not reuse the original accounting date without an evidenced reversal-date design |
| First Distribution Identifier | Identifier of the distribution at the required granularity; an amount or unrelated application/event identifier is not a distribution identifier |
| Conversion Rate | Rate for converting the relevant amounts/currencies; an arbitrary number or amount is not an exchange rate |
| Conversion Rate Type | Conversion-rate type/category, not a currency code, arbitrary text, or an unproved numeric identifier |

Review the complete technically eligible set using already available source
definitions and approved design evidence. A reviewed source with no evidence
of the required meaning is unsuitable for automatic selection: explain that
exclusion, and skip if none remain. Do not ask whether to consider conditional
assignments, whether to include them, or for a source when none is suitable.
Missing technical identity, eligibility, or pagination evidence is still
blocked, not a suitability exclusion. Do not invent preferences or lookups.
The executable evidence contract is documented in
[Mapping evidence](../references/mapping-evidence.md).

## Regression scenarios

These are authoring review cases, not live execution receipts or an automated
rule evaluator. Review them after edits; do not invent passing runtime evidence.

| Scenario | Expected result |
|---|---|
| Two selected classes, explicit entered amount and 602 conversion-rate type in each, existing First Distribution Identifier, and eligible owning date/rate sources | Fourteen outcomes: four explicit, two existing, two generated fixed currency, and six generated conditional (Conversion Date, Accrual Reversal Accounting Date, Conversion Rate). All eight automatic rows are included with four explicit rows; reversal flags N. No 602 discovery for conditional mappings |
| Same two-class case but one conditional lookup is not performed or its outcome is absent | Block preview; thirteen outcomes or an unexplained skip cannot pass coverage |
| Only 602 contains a suitable conditional source; complete owning candidate set is empty | skipped_no_eligible; no cross-application fallback, even when another explicit mapping resolves 602/Y |
| Application sources or subledger application sources explicitly requested with exact code/name | Resolve identity within 602, derive Y, retain the owning application/event class; no ordinary EventSources membership lookup |
| Explicit 602 source has omitted type or explicit type S | Omitted type derives Y after exact identity proof; explicit S blocks instead of being corrected |
| Ordinary source outside 602 has omitted SourceTypeCode | After resolve_assignment_source establishes the ordinary branch, derive S without asking; use the source application even if it differs from the owning application |
| User-named mapping omits category/namespace; one same-application source is eligible | Select it without asking; do not query formulas or 602 |
| Same-application source stage completes with zero eligible matches; one same-application formula is eligible | Select F without asking and retain formula evidence; do not query 602 |
| User-named mapping omits category/namespace; same name exists as an eligible same-application source, formula and 602 source | Select the same-application source; lower-priority matches do not cause a selection question |
| Combined request has unique source and formula choices for different attributes | Resolve each independently without source/formula confirmation; keep one final loader approval |
| A visited stage fails or has incomplete evidence, even if a later category has one known candidate | Report the lookup failure; do not fall through or claim absence |
| First two stages complete with zero eligible matches; one exact eligible 602 source exists | Select 602/Y without an extra namespace question; preserve owning context and 602 eligibility checks |
| All three stages complete with zero eligible matches | Report no eligible match in the owning-source, owning-formula and 602-source scopes |
| A visited stage has multiple eligible exact matches | Ask only within that stage; do not select a later formula or 602 source |
| Formula finder returns only another application's formula after owning sources have no eligible match | Exclude it from same-application formula resolution; after complete zero eligible same-application formulas, check 602 sources |
| Explicit Formula/type F has no eligible formula, but an ordinary source shares the name | Report no eligible formula; never switch category |
| Ordinary source outside 602 supplies Y, F, D, or an unknown type | Block the conflicting input even if checks.kind is true; do not silently overwrite it |
| PASSTHRU_OFFSET_CCID (or either exchange CCID attribute) has an exact eligible attribute-scoped REST tuple; source L and attribute H | Accept the H/L exception with the scoped receipt and normal datatype checks; do not require hidden CCID metadata or a sample transaction CCID |
| Same source and L-to-H pairing targets an ordinary attribute | Retain ordinary level restrictions; the three-code exception does not apply |
| Source named Account Combination ID is numeric but absent from the completed exact CCID-attribute finder result | Do not infer eligibility from name or datatype; record a completed ineligible candidate under the existing selection policy |
| Existing formula assignment receives an unrelated DefaultFlag PATCH | Preserve the exact existing type and origin; do not run ordinary-source derivation |
| A 602 source and an owning source share the same display name | Explicit 602 namespace resolves only 602; unspecified namespace selects a unique eligible owning source first; never choose globally |
| New assignments omit entered amount and currency, both scopes are empty, and the fixed sources are eligible | Add one DEFAULT_AMOUNT mapping and one DEFAULT_CURRENCY mapping; derive their flags through the existing procedure |
| User explicitly maps Entered Amount to CUSTOM_AMOUNT, or explicitly excludes it | Suppress the fixed mapping and the Entered Currency Amount alias for that scope; honor the explicit instruction after normal validation |
| User supplies both entered-amount labels with conflicting sources or flags | Apply existing explicit-input validation; never resolve the conflict by injecting DEFAULT_AMOUNT |
| Three technically eligible sources returned in different page orders for Conversion Rate; only one is evidenced as the conversion rate | Choose that source regardless of page or alphabetical order; do not assign all three |
| Multiple equally suitable sources remain for an unaddressed conditional attribute | Record skipped_ambiguous, generate no row, and continue without a question; do not pick alphabetically |
| User explicitly supplies a source for that same conditional attribute | Honor the explicit mapping under normal validation; do not search alternatives or apply automatic missing/ambiguity skips, even if automatic candidates would be ambiguous |
| Technically eligible sources have no evidence of the required business meaning after completed review | Mark them unsuitable and skip the conditional assignment without a question |
| Conditional attribute has no eligible source after a complete successful lookup | Skip that automatic mapping and retain the zero-candidate reason; do not create a source or fail solely for zero candidates |
| Source/candidate/sibling lookup is incomplete, failed, or lacks required identity evidence | Block automatic selection; do not treat unavailable evidence as zero eligible sources |
| Existing automatic-policy attribute already has an assignment, including a nondefault one | Preserve it and generate no extra row or flag update; repeated runs remain no-ops |
| Eligible accrual-reversal source found | Generate one assignment with DefaultFlag N, never Y |
| Fixed DEFAULT_CURRENCY is absent or lacks valid event membership | Report the dependency blocker; no substitute source or automatic Manage Sources execution |
| User selects one event class, performs a read, or requests standalone replacement | Creation uses only the selected class; reads and standalone replacements add no automatic mappings |
| Same application/event class: LEDGER_AMOUNT has no default; GL_DATE already has TRANSACTION_DATE default Y; EXCHANGE_RATE already has CONVERSION_RATE default Y; three new sources omit flags | Derive LEDGER_AMOUNT Y, GL_DATE N, EXCHANGE_RATE N. Absence of the three exact new tuples does not mean absence of sibling defaults |
| Same three new rows explicitly request nondefault | N, N, N; never override explicit N |
| Replace GL_DATE PAYOFF_DATE N with MATURITY_DATE; TRANSACTION_DATE remains Y | Preserve replacement N and existing TRANSACTION_DATE Y; old tuple DELETE followed by new tuple POST; no downstream dependency precheck |
| Replace a customer default Y source, with no other default | Preserve Y; require ordered deletion before insertion; do not treat as two simultaneous defaults |
| Replace an N source when all siblings are N | Preserve N, not first-new-source Y |
| Multiple omitted new sources and no existing default | First eligible row in stable input order Y, remaining rows N; explicit Y reserves the choice before filling omissions |
| Partial sibling read or empty derivation receipt | Block automatic default selection and preview |
| Replacement DELETE fails or has unknown result | Do not initiate POST or replay DELETE |
| Replacement DELETE succeeds and POST fails | Report partial replacement, old assignment removed/new assignment not created; no automatic rollback or retry |
| Standalone deletion without dependent usage evidence | Existing standalone-delete restriction still blocks; replacement exception does not apply |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| AA.APPLY_DEFAULTS | step | 40 | apply_default | applied->AA.ENFORCE_DESIGN;blocked->AA.HANDLE_ERROR | AA.CHECK_DEPENDENCIES | stop | For assignment creation, emit the complete Mandatory Mapping Coverage Receipt for all seven policy attributes in each selected class, merge permitted automatic rows, then derive DefaultFlag; missing/blocked outcomes cannot yield applied. Other operations retain their existing defaults only; recheck final required-field shape |
