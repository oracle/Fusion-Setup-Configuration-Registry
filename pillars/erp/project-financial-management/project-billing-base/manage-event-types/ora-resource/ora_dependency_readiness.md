# Event Type Dependency Readiness

Source: supplied functional review sections 5–7. These are task-local gates;
cross-task sequencing and prerequisite creation remain with their owners.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| EVT.DEPENDENCIES | step | 41 | resolve_dependency | ready->EVT.DESIGN;issues->EVT.ERROR | EVT.DEFAULTS | stop | Before a configuration proposal can reach preview |

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Identity and complete current state | Resolve intended create versus maintenance; preserve current identity and state |
| 2 | Category and conditional tax references | Resolve every reference applicable to the selected operation |
| 3 | Existing usage | Establish all applicable restrictions before any change proposal |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| EVT.CATEGORY | Existing revenue category | Yes | Parent creation | Verify | Fusion revenue-category membership | resolve_event_type_revenue_category | Category must exist before this task | Use the category owner's workflow if missing; do not create it here | RevenueCategoryCode |
| EVT.TAX | Implemented BU and optional enabled tax classification | Conditional | Tax addition or classification-code change | Verify | Fusion project BU implementation and tax references | verify_event_type_tax_references | Child identity and eligibility require authoritative evidence | Resolve the exact BU and, only when nonblank, its code membership; do not accept first-match ambiguity | Verified BU Name and OutputTaxClassificationCode |
| EVT.USAGE | Existing billing and setup usage | Conditional | Every existing-parent update for extension compatibility; protected flag changes for additional usage families; separately qualified deletion | Verify | Fusion usage families | verify_event_type_usage | Existing references protect processing settings | Preserve protected configuration; changes to methods, extensions or business events belong to their owners | Per-family usage facts and restriction-specific enforcement decisions |
| EVT.LANGUAGES | Installed native translation language codes | Conditional | Explicit new or changed translation language input; unchanged full-baseline pass-through does not invoke this lookup | Verify | Fusion installed-language BOSS view | verify_event_type_languages | New language input needs installed native-code membership; byte-equivalent baseline preservation adds no language choice | Preserve language keys and source language; translation write qualification is a separate gate | Language and SourceLang |
| EVT.BASELINE | Complete current parent and children | Yes | Every create collision check, update or compare-first | Verify | Independent Fusion state | read_event_type_complete_state | Positive collisions can exist in native state but be missing from the REST LOV; preservation and no-op claims also need complete state | Combine positive identities from REST and native parent/translation names; hold when required coverage is unproved | Parent, tax and language baseline and identity matches |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Exact eligible authoritative evidence is complete, or an applicable usage restriction has the explicit design-approved native_enforced decision with unknown coverage retained | Selected read-only lookup only when needed; an enforcement decision initiates no read or write |
| Blocked | Reference absent, ambiguous, inaccessible or contract incomplete | No create in this task; return owning-workflow next action |
