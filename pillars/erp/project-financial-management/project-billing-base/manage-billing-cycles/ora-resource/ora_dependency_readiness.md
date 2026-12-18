# Billing Cycle Dependency Readiness

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJB.BC.DEPENDENCIES | step | 30 | resolve_dependency | resolved->PJB.BC.DEFAULTS;issues->PJB.BC.ERROR | PJB.BC.LOOKUPS | stop | Apply task-local readiness; do not orchestrate unrelated setup tasks |

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Exact target and applicable language scope | Resolve project/environment, English (US) operation and approved read scope. Obtain English scope from the explicit user/project decision; explicit translation data rows are unsupported. Preserve all returned language facts for the design gate |
| 2 | Current state and choices | Require a newly completed unfiltered populated FSM export bound to the current execution run before applicable resolvers classify absence, duplicate, no-op or change; cached/prior-run data is not sufficient. Complete current choice lookups. A whole unchanged batch may share its new export |
| 3 | Native-route qualification | Before import establish schema, date representation, permitted fields, status/log retrieval and the readback plan. Operational execution requires applicable prior qualification; an explicitly approved eligible controlled test may establish missing qualification. Never require that test's future saved-state export or label expected outcomes as observed before its import |
| 4 | Downstream bill-plan use | Billing-cycle definition and bill-plan assignment are separate tasks; do not assign plans or submit invoice jobs here |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| PJB.BC.CHOICES | Current type/interval/weekday choices | Conditional | Create or changed Type/interval/weekday proposal | Lookup | Fusion reference definitions | read_billing_cycle_choices | Labels and hard-coded historical lists do not establish current availability | Select a currently permitted code; no lookup maintenance is included | Exact accepted codes and read evidence |
| PJB.BC.ACTIVE | Server-verified active choices | Conditional | Create or changed Type/interval/weekday choice | Lookup | Same-target Fusion enabled standard lookup view and its default active date | verify_billing_cycle_active_choice | Unfiltered code metadata and a client clock do not establish target-date eligibility | Require current server-filtered evidence through the declared BOSS GET route; missing access or support blocks | Exact active-choice match and target-bound evidence |
| PJB.BC.CURRENT | Complete existing-state evidence | Conditional | Create collision check, exact update identity, preservation or reconciliation | Verify | Current same-task Fusion baseline | read_billing_cycle_baseline | Failed reads must not become absence or a preservation promise | Provide the owning workflow's approved read scope; missing state holds the operation | Matching identity, full relevant before-state and language rows |
| PJB.BC.SEEDS | Seed-name protection | Yes | Every create and update | Verify | Reviewed eight-name catalogue and known seeded-origin evidence | read_billing_cycle_seed_catalog | Seeded records must not be overwritten even if exported | Stop any seed match; consume the seed resolver forward-compatibility policy for 26D and later. A newer release/environment alone is not a seed blocker or an end-user source-verification requirement; concrete contrary evidence goes to skill maintainers | Catalogue validity, known seed collision and provenance |
| PJB.BC.COLLISIONS | Combined seed/export collision inventory | Conditional | Every create including controlled tests | Verify | Maintained Oracle seed catalogue plus fresh complete unfiltered target parent/translation export | read_billing_cycle_collision_inventory | FSM can match by Name and update; export-zero alone is unsafe | Require all combined-policy checks; no test/name-prefix exception | coverage_policy_verified, per-row absence_verified_under_policy/collision and freshness evidence |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Required current evidence is complete, exact and sufficiently fresh for the selected operation | Declared read-only lookup only; no implicit create |
| Missing | Required input, baseline, target identity or authorization unavailable | Ask for the missing fact or owning workflow handoff; no execution |
| Blocked | Conflicting identity, unsupported operation, unqualified native semantics or incomplete readback | No substitute endpoint, browser, neighboring task or loader |

Independent translation setup is not a prerequisite for this English-only
scope. The affected-language baseline and design guard still apply.

No direct prerequisite on financial plan types, period profiles or spread curves
is established for defining a billing cycle. Creating lookups, billing extensions,
translations, custom fields, prerequisite cycles or bill plans is not an implicit
repair. A cycle chosen by the consuming bill-plan task must have From Date on
or before the application date and To Date blank or on/after it; future/expired
cycles must not be silently substituted. This task does not run invoice eligibility.
