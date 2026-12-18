# Manage Subledger Accounting Options Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Authoring and evidence readiness | Compile a complete task plan; every conditional requirement has a named producer or an explicit unsupported-capability result, not an assumed future operator receipt |
| 2 | Target and native package | Match target, task, scope, native FSM specification, and intended operation |
| 3 | Final-state validation | Apply object-specific keys, fields, domain, application, and ledger checks |
| 4 | Change effects | Preserve unrelated state and distinguish null, inheritance, explicit clear, and explicit override |
| 5 | Core handoff | Bind exact validated source and material warnings to core's current runbook/loader preflight |
| 6 | Later requested verification | After a later explicit verification request and core-confirmed terminal success for the accepted import, reconcile requested rows and values through the selected export workflow; pending, unknown, failed or partial status returns and stops |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every request | Error | resolve_options_context | Target or an essential FSM business fact is unresolved | Resolve automatically or report the exact technical gap; never ask to confirm UI behavior/visibility/editability | No guessed values or UI fallback |
| FSM preparation | Error | resolve_fsm_contract | Target contract, supported fields or application scope is missing/mismatched | Use a matching retained/native scoped contract and the common blank policy; never start an unfiltered export | Correct before core preview |
| Existing-state changes | Error | resolve_options_baseline | Missing current state, stale evidence, or unintended overwrites | Build a narrow final-state change set and retain existing state | Only with explicit intended changes |
| FAH transfer mode and ledger constraints | Error | resolve_option_domains | Changed value violates context restrictions, or its necessary application/daily-balancing producer cannot establish applicability | Resolve only the capability required for the requested mode through Conditional Evidence Producers; preserve the desired value on failure | No silent mode substitution or origin-to-mode inference |
| Balance-maintenance changes | Error | resolve_options_baseline | Cost Management disabling or N to Y/Z reverse transition without an existing approved target exception receipt | Permit supported Y/Z changes and requested disabling for eligible applications; preserve historical null storage. Application default interpretation is not a prerequisite to setting an explicit allowed value | Never enable an internal feature switch |
| Capture-event or primary-amount change | Error | resolve_options_context | Primary capture disabled, secondary lacks proven valuation support, or a requested primary-amount change has existing journals or lacks a complete current journal-existence receipt | Use Conditional Evidence Producers. Missing journal adapter is disclosed as capability_not_exposed for this control; it must not block rounding, reversal, posting or numeric changes | No direct database/REST bypass, guessed journal absence, or CaptureEventFlag alias used to evade the same requested business change |
| Category/event override changes | Error | resolve_event_class_options | Requested child key is unresolved, or a requested category change lacks its required portable mapping | Use the unique initialized native full-key row for a processing-only change/clear; require category identity only for a category change. Preserve any existing category and never invent an absent column | No automatic dependency creation |
| Transaction definition change | Error | resolve_transaction_definition | Requested nonblank assignment when canonical ApplicationId > 30000, missing/invalid application ID, unresolved full identity, inactive/ineligible status, incompatible/missing COA, unsupported FSM fields or an incomplete final code/type pair | Apply the numeric FSCR TAD Assignment Policy before definition lookups: reject ApplicationId > 30000; for ApplicationId <= 30000 combine TAD and ledger receipts without a separate FAH lookup. Validate paired clears separately; preserve omitted assignments during unrelated updates | No native-field or source-domain override of the FAH policy, invented identity, activation, UI confirmation or direct REST assignment |
| Disabling accounting, changing posting, or disabling maintenance | Warning | resolve_options_baseline | Material effect is absent from core's preview | Include the effect in the same approval flow | Rebuild preview before approval |
| Worker/unit sizing | Warning | resolve_fsm_contract | Values are copied from another environment or a UI performance warning is hidden | Use target workload evidence and show applicable warnings | No arbitrary defaults or invented maxima |
| Any load | Error | resolve_fsm_contract | Source changes after validation or current core runbook binding/approval is missing | Repeat core preflight, Task Hook validation and preview | No mismatched or changed-artifact approval replay |
| UI-label acceptance | Error | resolve_option_domains | A valid UI label is rejected merely for not being a technical code, or normalization is performed by naive uppercasing/fuzzy matching | Resolve automatically using UI Value Resolution before constructing the native change; retain the selected validation basis | Deterministic documented normalization only |
| Known target-domain restrictions | Error | resolve_option_domains | Source fallback is used to override a successful target read showing disabled/expired/context-invalid value or conflicting semantics | Keep the restriction and report the precise affected business value | No fallback around positive target evidence |
| Conditional evidence scope | Error | resolve_options_context | A request is blocked on an unrelated capability, or a required fact is silently marked true because its field/adapter is absent | Record every applicable producer outcome and explicit not_required outcomes; stop only dependent unsupported operations | No assumed negative/positive capability facts |
| Numeric presentation | Error | resolve_fsm_contract | Locale ambiguity, malformed grouping, non-integral values or a lost explicit-clear intent is silently coerced | Apply Numeric and Intent Normalization before capture; ask only for intended business number/locale when needed | No punctuation stripping, truncation or guessed locale |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_fsm_contract | Package and field validation | Target specification, packaging, domains and clear semantics | ora_reference_lookups.md |
| resolve_options_context | Context-sensitive decisions | Canonical ledger/application, core FSM context and relevant implementation/valuation/history facts; no UI editability attestation | ora_reference_lookups.md |
| resolve_options_baseline | State-dependent updates and preview | Stored target rows, requested differences and transition facts | ora_reference_lookups.md |
| resolve_option_domains | Lookup-backed options | Context-filtered technical codes and applicability | ora_reference_lookups.md |
| resolve_event_class_options | Child rows | Unique initialized native full child key; target category mapping only for category changes | ora_reference_lookups.md |
| resolve_transaction_definition | Definition assignment or clear | Native supported fields and complete final pair; nonblank assignment requires canonical numeric ApplicationId <= 30000, then application/context/code/type, current-edition/non-inactive status and null-or-matching ledger COA receipts | ora_reference_lookups.md |
| verify_option_lookup_domain | Selected changed-field target-domain checks | Exact XLA lookup type/view, complete codes and meanings, enablement/dates/language, and explicit unavailable result when needed | ora_reference_lookups.md |
| verify_application_capabilities | Relevant application-context changes only | Exact positive simplified-application predicate and explicit exposed valuation/default fields; scoped missing-capability disposition | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MSAO.ENFORCE_DESIGN | step | 50 | design_enforcement | ready->MSAO.CORE_GATE;blocked->MSAO.HANDLE_ERROR | MSAO.APPLY_DEFAULTS | stop | Enforce source-backed context restrictions and the native FSM boundary, and prepare material warnings for core's preview |
