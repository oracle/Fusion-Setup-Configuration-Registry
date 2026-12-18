# Journal Line Rule Defaults

These are inspected backend defaults plus the user-requested create naming
policy adapted from Account Rules, not the Accounting Attributes policy.
Retain known generated values and label deferred server defaults in the protected core preflight/preview artifacts. Explicit valid
choices win; contradictory choices are errors, not candidates for silent repair.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| NaturalSideCode | C | POST and omitted | No; expose Credit default in preview rather than infer Debit from an accounting class | |
| SwitchSideFlag | true / loader Y if required | POST and omitted | No; explicit false on G is invalid | |
| MergeDuplicateCode | N | POST and omitted | No; this is a lookup code, not a Boolean | |
| EnabledFlag | true / loader Y if required | POST and omitted; JLR REST enforces event-class enablement | No; do not ignore a known disabled event class | |
| BusinessMethodCode | NONE | POST and omitted | No | |
| GainOrLossFlag | false / loader N if required | POST and omitted | No | |
| MultiperiodOptionFlag | false / loader N if required | POST and omitted | No; insert-only after creation | |
| MpaOptionCode | NONE | POST and omitted | No; not a synonym for MultiperiodOptionFlag | |
| BalanceType | Source-backed server derivation: A when AllowActualsFlag is Y, otherwise E; omission has not been live POST-tested | POST and omitted; keep the REST property absent through the registered loader mapping | No; not mandatory business input. Do not guess A/E. Live describe marks inputRequired=true; disclose this default/metadata discrepancy instead of claiming omission acceptance. Continue preparation only when core can preserve omission; any actual missing-field rejection stops with its evidence, not an invented value or automatic retry | |
| RoundingClassCode | Same technical code as resolved or explicitly supplied AccountingClassCode | POST, rounding class omitted, accounting class present | No; send the derived value when registered, because live describe marks inputRequired=true. Carry the accounting class live_lookup, seed_mapped or caller_supplied_code provenance and deferred checks; do not claim omission was live-tested | resolve_jlr_lookup_code |
| MultiperiodClassCode | No automatic class choice; resolve a supplied label/code | POST or explicitly changed PATCH class | No; a catalog match is not a default class and does not enable MultiperiodOptionFlag. Preserve the existing class when omitted on PATCH | resolve_jlr_lookup_code |
| EntityCode | Server derives from application/event class | POST | No; read-only, not an input or numeric surrogate | resolve_jlr_event_class |
| AccountingLineTypeCode | Server user-profile default | POST | No; do not send C/S as body. Require customer setup context and verify resulting C; never claim unconditional server C | |
| AmbContextCode, GlTransferModeCode, CrossLedgerBalancingFlag | Server defaults DEFAULT, S, N respectively in inspected model | POST only; hidden REST fields | No; do not emit ordinary body fields to reproduce defaults | |
| AccountingAttributesAssignments | Server-generated base JLT_ONLY rows and event-class/mode-selected assignments | Parent POST | No; not a caller-owned child POST set. Retrieve actual generated children after the parent load succeeds | find_jlr_event_assignments |
| Child EventClassDefaultFlag | Server assigns false to base JLT_ONLY/reconciliation rows and true to selected event-derived rows | Parent-generated children | No; not DefaultFlag and not PATCHable. It is not proof that the current source is the upstream default; live examples retain true for a nondefault formula tuple. Never set first explicit source true | |
| Conditions | No conditions | POST with omitted/blank Conditions | No; an existing PATCH omission is preserve, not clear | |
| Every omitted PATCH field | Exact existing value retained; omit unchanged columns where the current template permits | PATCH | No; no create defaults on existing rows, even when blank/false | find_journal_line_rules |
| Name | Event-class label, accounting-class label, side label and JLR, separated by spaces; numeric collision suffix when needed | Parent POST omits Name; derive before final required-field validation | No; exclude application text and disclose generated values in normal preview | resolve_jlr_create_naming |
| AccountingLineCode | EventClassCode_AccountingClassCode_NaturalSideCode_JLR, normalized and shortened within limits; numeric collision suffix when needed | Parent POST omits AccountingLineCode; derive before final required-field validation | No; exclude application text and preserve explicit values | resolve_jlr_create_naming |
| Description | Blank or omitted | POST omits Description | No; never synthesize from naming, purpose or Conditions | |
| AccountingClassCode | No automatic business-value default; resolve supplied label/code | POST | No; ask only when missing or unresolved by the existing lookup contract | resolve_jlr_lookup_code |

## Create Naming Procedure

This is a skill policy for new parent definitions, not a Fusion server default.
Use resolve_jlr_create_naming after application/event class and accounting class
are resolved, and NaturalSideCode is explicit or defaulted to C. Missing naming
inputs are pending derivation during intake, not required-user-input blockers.

1. Preserve supplied Name and AccountingLineCode verbatim. Explicit blank, null
   or over-limit values are invalid inputs, not omissions to silently repair.
   Do not run naming on GET/PATCH/DELETE or change existing-row ownership.
2. Use the fixed user-selected convention for every omitted naming field:
   Name is EventClassName + AccountingClassMeaning + SideMeaning + JLR, joined
   with single spaces. Code is EventClassCode + AccountingClassCode +
   NaturalSideCode + JLR, joined with underscores. A missing resolved class
   label falls back to its exact code; never invent a label. Side uses the
   resolved choice or the existing C/Credit default. Generate each omitted
   field from this context even when its counterpart was supplied; preserve
   the explicit counterpart. Do not add application name/short name, purpose
   or a prefix copied from existing rules. Application is still lookup scope.
   Existing rows provide collision evidence, not an alternative naming pattern.
3. Normalize generated codes to uppercase ASCII letters/digits and underscores:
   replace other runs in each component with an underscore and collapse/trim
   underscores. Use EVENT or CLASS only if that component normalizes to empty.
   Code limit is the minimum of 30 and current REST/loader limits; Name limit
   is the minimum of 80 and current REST/loader limits. Reserve space first for
   the complete side, JLR, separators and any numeric suffix. If necessary,
   shorten only the generated event-class/accounting-class components from the
   right, reducing the longer component first (event class on ties), trimming
   trailing spaces/underscores and retaining at least one character in each.
   Recalculate for every suffix, including digit growth. Never truncate the
   complete assembled value, side, JLR or numeric suffix. If the effective limit
   cannot fit those reserved parts plus both minimal components, block on the
   limit conflict. Verify final character counts after assembly and again in
   core's prepared archive records. This generated-code convention adds no regex restriction on explicit codes.
4. Check code and Name independently through find_journal_line_rules in the
   exact application/event-class/customer-type scope and supported context.
   Include disabled rows and batch reservations; never narrow collision checks
   by accounting class, side or balance. If context is hidden, check the wider
   application/event-class/customer-type scope rather than inventing context.
   A code/name in another event class is not by itself a collision in this scope.
5. Try the unsuffixed base first, then JLR_2, JLR_3, etc. for codes and JLR 2,
   JLR 3, etc. for names. When both fields are generated, use the same suffix
   number for the pair and advance if either collides. When only one is
   generated, increment only that field. Select the first pair/candidate proved
   unused, recomputing shortening from the original components for each attempt.
   Never change an explicit field or ask the
   user to resolve ordinary generated collisions. Identical existing rule details
   do not convert a requested create into a no-op or update. An explicit value
   collision retains the existing conflict gate.
6. Reserve accepted pairs in stable batch input order. Record explicit/generated/
   omitted provenance, fixed convention and label/code fallbacks, raw components, effective limits,
   shortening/suffixes, final lengths and generated-code format, lookup scope,
   terminal absence evidence and batch reservations. Failed/incomplete reads
   block availability claims. Show final values in the protected core preflight/preview artifacts
   without separate naming confirmation. Description stays supplied or omitted.

Before preview, reconcile the receipt with the session's prepared archive records as required
by SKILL.md. A generated identity becoming occupied before upload requires a new
unused candidate and a fresh core preflight and Task Hook validation and approval.
Never alter an approved immutable archive or automatically retry a live create under a different
identity after rejection.

## Naming Review Scenarios

These are authoring review cases, not live execution or observed model results.

| Input or Existing State | Expected Create Behavior |
|---|---|
| Neither Name nor code; existing rules use application prefixes | Generate event class + accounting class + side + JLR; exclude application text regardless of existing patterns; leave Description omitted |
| Event class Loans/LOANS, accounting class Receivable/RECEIVABLE, side Credit/C | Generate Loans Receivable Credit JLR and LOANS_RECEIVABLE_C_JLR; if either collides, try Loans Receivable Credit JLR 2 and LOANS_RECEIVABLE_C_JLR_2 |
| Name only; context-derived code and its _2 variant exist, including a disabled row | Preserve Name and test code _3, continuing until unused in the proper scope |
| Explicit code only; generated readable Name collides | Preserve code and suffix only the generated Name |
| Explicit code or Name collides | Keep explicit values and return the normal conflict; do not rename them |
| Generated 30-character code needs _10 | Reserve complete side_JLR_10 and separators, shorten only event/class components until the final code fits 30 or the smaller live limit, then recheck availability |
| Generated name exceeds 80 or code exceeds a smaller live limit | Apply component shortening with reserved side/JLR/suffix; verify assembled and archive-record lengths; explicit over-limit values are rejected, never truncated |
| Two unnamed creates produce the same base | Reserve the first pair and disambiguate the second in stable input order |
| Same code exists only in another event class | Evaluate the requested class/type/context; do not copy Account Rules application-wide collision scope |
| Failed or incomplete candidate query | Block availability claims; do not turn this into a request to supply a code |
| Generated candidate exists with identical accounting details | Continue to an unused candidate for explicit create; no implicit no-op or update |
| PATCH omits Name/code or create omits accounting class | PATCH preserves identity; missing accounting class still requires business input |
| Prepared name/code differs from naming receipt, or candidate becomes occupied | Correct through a fresh core preflight and Task Hook validation; the final retained archive and matching digest are required before Task Hook preview and no automatic retry of a live write is allowed |

## Defaulting Safeguards

| Situation | What Happens |
|---|---|
| Source inheritance | EVT_CLASS_JLT mappings originate in event-class assignments; a nondefault source may be an eligible explicit override. Do not change that upstream DefaultFlag while preparing JLR |
| New source tuple | Keep returned or explicit source kind and formula origin distinct from application identity. For a new ordinary/system tuple with no origin, omit/null the non-formula origin only through the registered mapping; a prior formula origin must not leak into a changed non-formula tuple. Missing formula origin/code after resolve_jlr_assignment_source needs clarification, not a guessed C |
| Gain/loss creation | The backend still creates base JLT_ONLY rows and applies gain/loss source selection. Do not promise an empty child set merely because older UI guidance says attributes are not populated |
| Missing inherited flags | Hidden InheritedFlag and source selection criteria prevent exact child-set prediction from the public attribute catalog alone. Record source-derived expectations and verify actual rows; no fabricated child payload |
| Conflict with explicit input | Report the final-state incompatibility before preview. Do not rely on setter ordering to erase business flow, gain/loss or MPA selections silently |
| Bulk preparation | Calculate defaults per parent using its exact class; retain supplied-versus-generated provenance. Do not transfer defaults between applications or use REST ordering |
| Deferred BalanceType | Missing capability metadata alone does not block server defaulting. Known incompatible class/mode evidence still blocks. Explicit choices pass the design-policy gate; never replace a rejected Budget request with Actual or Encumbrance. On PATCH omission preserves existing BalanceType, never reruns the create default |
| Nullable existing gain/loss side | Sampled side G rows returned SwitchSideFlag null although the task's gain/loss restriction requires true for G. Preserve the response as null, report the current-state discrepancy and apply design enforcement; do not backfill a create default on PATCH or silently relax the task rule |
| Post-approval | Do not recalculate defaults or rebuild approved bytes; follow core integrity/resume policy |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| JLR.APPLY_DEFAULTS | step | 40 | apply_default | applied->JLR.ENFORCE_DESIGN;blocked->JLR.HANDLE_ERROR | JLR.CHECK_DEPENDENCIES | stop | Apply supported omitted POST defaults and preserve deferred server defaults; retain PATCH values; GET and DELETE do not acquire create defaults |
