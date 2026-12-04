# Input Validation

PJCEID.VALIDATE_REQUEST checks action, target, fixed identity and supplied input
shape before reference reads. PJCEID.CLASSIFY_REQUEST evaluates the completed
context after defaults. Do not treat not-yet-read evidence as a failed lookup.

## Field Roles

Profile Level is marked required in the UI and LevelValue is mandatory in the
Site REST schema with default SITE. Codex supplies SITE explicitly on creation.
ProfileOptionValue is not mandatory in the native schema. This skill requires a
nonblank explicit choice for its currently verified mutation surface. Clearing
is held because native save behavior and preservation of the Site row have not
been verified. This is an unresolved parity gap, not an Oracle required-field
rule or an established repository-wide FSCR policy.

| Field or UI Label | Consultant Input | Contract Treatment |
|---|---|---|
| Target environment | Required configured target | Exactly one target; never choose production implicitly |
| Operation | View, Set or Create intent | Normalize only unambiguous intent |
| Execution phase | Preview by default; execute only with exact prior approval | Preview is read-only; reject unknown modes and unapproved execute requests |
| Profile Option Code, Application | No input needed | Fixed PJC_DEFAULT_EI_DATE / 10036; reject supplied conflicts |
| Profile Level | No input needed | Fixed SITE / SITE; satisfy the required key without asking for internal IDs |
| Profile Value / date_source | Explicit choice for a mutation | Exact code, unique target meaning or explicit shipped-default intent; no literal date |
| Product Name, User Name | Not applicable | Never resolve or populate another scope |
| Definition and audit fields | No maintenance input | Preserve definition; server manages audit fields even when describe marks them mandatory |

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Action and target | operation=View, Set or Create; one fusion_environment_context | Hold | Resolve unambiguous intent and configured target | Every request | |
| Fixed identity | Exact task/profile/application/SITE identities | Derive omitted constants only; supplied blank/null/conflict fails | Use the enclosing task's constants | Every request | |
| Mutation choice | Exact expected code, unique target meaning or explicit shipped-default intent | Set with an existing row preserves current value; missing-row Set and Create require a choice | Ask for one choice; never infer it from an empty export or native nullable field | Set or Create | resolve_pjc_supplier_date_context |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Supported action | Accept View, Set and Create; an explicit Create never becomes an update | Before reads | |
| Phase and approval input | Default omitted execution_options.mode to preview. Accept preview or execute only; supplied blank/null/unknown mode is invalid. A Set/Create execute invocation requires the prior immutable preview and exact current approval binding before the unchanged Core pre-start check | Before reads | |
| Fixed-identity types | Task/profile/level identifiers must be exact strings. ApplicationId accepts integer 10036 or exact decimal string 10036, normalizing only that string to integer 10036; reject booleans, floating-point values, whitespace and any other representation | Supplied internal identity | |
| Presence and type | Distinguish omitted, empty, whitespace-only and JSON null. Reject supplied blank/null, numbers, arrays and objects; do not coerce or trim | Supplied date_source | |
| Enumeration | Accept POTRNSDT, INVGLDT, INVSYSDT and INVTRNSDT, or a unique exact target meaning; reject date literals, TODAY, misspellings, approximate labels and lowercase code variants | Supplied choice | resolve_pjc_supplier_date_context |
| Conflicting representations | Supplied code, meaning and default intent must resolve to one code | Multiple representations | resolve_pjc_supplier_date_context |
| View with a choice | Reject ambiguous requested change with View; ask for the correct action | View | |
| Field surface | Only ProfileOptionValue is mutable on an existing row. Creation also supplies fixed LevelValue=SITE. Reject all other proposed fields and alternate keys | Proposed mutation | |
| Serialization | Store the exact uppercase code, never the meaning or a calendar date; native maxLength 1000 does not expand the four-code domain | Before preview | |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Complete exact parent, levels, choices and Site collection with zero or one row | Resolved | Preserve row presence and raw value separately; classify the request | resolve_pjc_supplier_date_context |
| Failed/incomplete reads, wrong parent/application, duplicate Site identity or unsafe links | Blocked | Return the exact issue; no mutation | resolve_pjc_supplier_date_context |
| Inactive profile, disabled Site or blank/unknown existing value | Diagnostic state | View can report it; mutation eligibility is enforced by the design gate | resolve_pjc_supplier_date_context |

## Request Classification

| Situation | What Happens |
|---|---|
| View with complete context | view: return observed presence, raw value, choices, capabilities and diagnostics; no write |
| Set omits choice and one row exists | no_op: preserve the raw existing value, including blank/null; disclose an ineligible value without silently fixing it |
| Set omits choice and no row exists | invalid: a choice is required to create; do not turn absence into POTRNSDT |
| Set has an exact mapped choice equal to the existing value | no_op: preserve state without a mutation |
| Set has an explicit choice and no Site row | create: proceed to the creation design gate |
| Create has an explicit choice and no Site row | create: proceed to the creation design gate |
| Create finds an existing Site row | invalid: report that Site exists; ask for Set if a change is intended |
| Set has an explicit mapped choice different from one existing value | update: proceed to the update design gate; an existing null/unknown value may be replaced by the valid explicit choice |
| Anything else | invalid: return the precise missing or conflicting fact |

A no-op proves only that this run needs no mutation. It does not certify an
unresolved earlier dispatch or receipt. Return that outstanding issue alongside
the observed state and continue only read-only reconciliation of the prior run.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJCEID.VALIDATE_REQUEST | step | 1 | validate_input | valid->PJCEID.READ_CONTEXT;invalid->PJCEID.ERROR | none | stop | Validate action, target, fixed identities, choice presence/type and request shape |
| PJCEID.CLASSIFY_REQUEST | decision | 5 | evaluate_result | view->PJCEID.VIEW_VERIFIED;no_op->PJCEID.NOOP_VERIFIED;create->PJCEID.CREATE_DESIGN_GATE;update->PJCEID.DESIGN_GATE;invalid->PJCEID.ERROR | PJCEID.APPLY_DEFAULTS | stop | Apply Request Classification after complete context and defaults; select one outcome |
