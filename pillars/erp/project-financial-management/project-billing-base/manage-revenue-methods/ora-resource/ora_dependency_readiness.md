# Manage Revenue Methods — Dependency Readiness

Only direct upstream references belong here. No existing revenue plan, invoice method, contract line, budget, forecast, period profile or spread curve is required to create a revenue-method definition. Financial plan type is owned by the Percent Spent billing-extension definition. Usage protection is operation-specific: an event-only update preserves the assignment and does not require proof of no revenue-plan association.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Selected assignment mode | Determine which dependencies apply; ordinary Extension Based can have no optional assignment |
| 2 | Extension, configurator and event references | Verify only applicable existing identities; missing prerequisites are handed to their owning task, never auto-created |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| child_free_create | No optional assignment dependency | No | Ordinary Extension Based create without children | Satisfied | Retained request and complete current native baseline |  | No reference is supplied | Do not require a plan, invoice method, budget or forecast | No prerequisite object created |
| assigned_extension | Existing eligible revenue extension | Conditional | Any requested child, matching percentage child or process backing | Check required | Bundled product reference lookup for delivered names; current Billing Extensions export for custom names | find_revenue_extension | Revenue process, predefined and inclusive effective-date eligibility with explicit authority and qualified application-date context; ordinary no-assignment methods need no date context | Resolve the existing extension; do not create/change it here | Natural extension name and eligibility |
| assigned_configurator | Active revenue configurator | Conditional | Process-mode child | Check required | Complete current configurator REST collection | find_revenue_configurator | Native name matching alone does not test active/revenue ownership | Resolve an active PJB_REVENUE configurator | Exact native Name |
| assigned_event | Eligible revenue event | Conditional | Process BILLING_EVENT child | Check required | Current eventTypesLOV REST collection | find_revenue_event | Nonadjustable, revenue-only, nonreserved new-selection eligibility; migration flag is not excluded | Delivered or FSM-created is allowed if eligible | EventTypeName and derived EventAdjustFlag |

Create assignment dependencies are evaluated only after the user's per-method choice is captured; NONE introduces no optional extension/configurator/event dependency. Required percentage children follow the selected classification and are disclosed. Delivered extension export absence is expected; use the source-backed lookup. Event-only updates require the complete existing method state and newly selected eligible event; unchanged siblings/configurators/extensions are preserved, not reselected or recreated.

## Assignment dependencies

Only the applicable reference is required. Percentage creation resolves its predefined matching revenue extension and materializes its native child. Optional Current/ITD assignments resolve their own extensions. Process assignments resolve backing extension, configurator and event. A missing reference blocks the affected method; do not manufacture its definition or silently omit a child. Financial plan type remains part of the Percent Spent extension definition, not this method's dependency list.

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Exactly one eligible existing identity is proved | Read-only lookup only |
| Blocked | Missing, ambiguous, unavailable, incomplete or proven ineligible dependency | Stop affected method operation; another task requires its own workflow |


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJB.RM.DEPENDENCIES | step | 30 | resolve_dependency | satisfied->PJB.RM.DEFAULTS;issues->PJB.RM.ERROR | PJB.RM.REFERENCES | stop | Only selected assignment dependencies; no downstream calculation prerequisites |
