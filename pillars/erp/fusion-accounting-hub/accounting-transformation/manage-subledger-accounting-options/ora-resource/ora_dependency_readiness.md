# Manage Subledger Accounting Options Dependencies

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Project, target and task | Select the active implementation runbook and exact target task |
| 2 | FSM specification and evidence authority | Resolve the source contracts before evaluating target facts |
| 3 | Ledger/application registration | Resolve identity and initialized rows; select only capability producers required by changed fields; core enforces operation privileges |
| 4 | Current option state | Obtain the scoped baseline and identify exact proposed changes |
| 5 | Conditional references | Resolve event-class/category, transaction-definition, and release-sensitive domain evidence only where used |
| 6 | Core execution readiness | Pass the validated native FSM artifact to the owning loader preflight and its approval gates |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| MSAO.FSM_CONTRACT | Matching target-native task specification | Yes | Every load | unresolved until verified | Compatible retained target specification and/or authorized application-scoped native package contract plus catalog receipt | resolve_fsm_contract | Match current field/package support without a broad template export | Reuse matching contracts; report missing technical facts without broadening scope | Native member/field and common blank contract |
| MSAO.CONTEXT | Ledger/application, core binding and relevant business capabilities | Yes | Every affected pair | unresolved until verified | Scoped native rows, automatic reference receipts and core FSM validation/auth context | resolve_options_context | Prevent target drift; UI editability is not an FSM permission test | Resolve only relevant FSM facts automatically, never ask for UI confirmation | Exact identity, relevant business facts and provenance |
| MSAO.BASELINE | Existing option rows | Yes | Updates and clears | unresolved until verified | Authorized native export filtered to the canonical application | resolve_options_baseline | Preserve current storage and distinguish omission from explicit blank | Require application-scoped export and exact local row resolution; no task-wide retrieval | Stored values, nulls, scope completeness and row existence |
| MSAO.DOMAINS | UI value and context-filtered domain resolution | Conditional | Changed enum or Boolean fields | Lookup | Source Domain Mappings and UI Value Resolution, supplemented by verify_option_lookup_domain; only required capability receipts | resolve_option_domains | UI labels are valid input; source-defined meaning and target enablement are different evidence facts | Resolve labels automatically; report business ambiguity or target capability limits without requesting technical mappings | Canonical code, original input, evidence basis, target-domain outcome and restrictions |
| MSAO.LOOKUP_DOMAIN | Automatic target domain producer | Conditional | Target-domain validation is selected for a changed field | Lookup | genericLookups exact type/view and complete lookupCodes child retrieval | verify_option_lookup_domain | Native CSV metadata does not enumerate label/code domains | Follow source-domain fallback only for its expressly supported source-defined values; never override known target restrictions | Code/meaning/enablement/date/language and complete-scope receipt |
| MSAO.APP_CAPABILITY | Automatic application-capability producer | Conditional | Changed field needs simplified mode, valuation or historical-null display interpretation; not required solely for TAD's numeric-ID policy | Lookup | Exact accountingHubApplications row under its reviewed source predicate; Conditional Evidence Producers for absent fields | verify_application_capabilities | Identity-only LOV cannot prove every application capability | Retrieve applicable fields automatically; unavailable fields affect only dependent changes. TAD's ID threshold uses canonical application identity instead | Positive simplified-mode basis, explicit valuation/defaults or capability_not_exposed |
| MSAO.EVENTS | Initialized event-class options and conditional category mapping | Conditional | Child changes or clears | unresolved until verified | Unique application-scoped native full-key child row; category reference/mapping only for category changes | resolve_event_class_options | Do not require a separate event-model/category receipt for an initialized processing-only row | Route genuinely missing child initialization separately; preserve unrelated category fields | Full child key, override/null state and any requested category mapping |
| MSAO.TAD | Eligible transaction account definition or explicit removal | Conditional | Definition assignment or clear | unresolved until verified | Native FSM field contract/current ledger row; canonical numeric ApplicationId, definition receipt and ledger COA for a permitted nonblank assignment | resolve_transaction_definition | Apply FSCR TAD Assignment Policy before definition lookups; native field support does not override it | Reject nonblank assignment when ApplicationId > 30000; block missing/invalid identity. For ApplicationId <= 30000 resolve one compatible full definition identity without another FAH lookup, or validate a paired clear without a definition lookup | Numeric-ID policy disposition, assignment/clear pair, reference compatibility and native field mapping |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Verified | Exact identities and applicable facts established by the selected source | Only the declared next workflow step |
| Missing evidence | Source is unspecified, incomplete, stale, or inaccessible | No substitute lookup or creation |
| Missing prerequisite | Required ledger/application/option/event-class/category setup does not exist | Route the owning task; no implicit creation |
| Ambiguous | More than one identity or conflicting source values | Stop for a discriminator or corrected evidence |
| Unsupported | Target task flags or field capability do not support the request | Stop; no route substitution |
| Source-contract validated | Listed UI value uniquely resolves under UI Value Resolution while the generic target lookup is unavailable; native contract agrees and no target evidence conflicts | Continue only for the expressly allowed source-domain cases; retain target-domain limitation instead of manufacturing PASS |
| Unsupported conditional capability | An essential business fact has no supported selected producer, such as current journal-existence coverage for primary-ledger-amount editing | Stop that change with capability_not_exposed; name the owning support action, never invent a read route or ask for UI inspection |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MSAO.CHECK_DEPENDENCIES | step | 30 | resolve_dependency | ready->MSAO.APPLY_DEFAULTS;blocked->MSAO.HANDLE_ERROR | MSAO.VALIDATE_INPUT | stop | Classify applicable prerequisites using the resolved artifact facts; never create missing dependencies |
