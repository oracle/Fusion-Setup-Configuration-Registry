# Maintenance Cloud Algorithm Dependency Readiness

## Scope

These rules support local Groovy authoring and its source-resolution handoff. Follow the primary `references/ora_maintenance_program_algorithm_workflow.md` (in the Algorithms skill) for attachment preflight, source discovery, Groovy-first approval, and optional approved local XML updates. Groovy output does not require an active subscription, a published mapping, an import endpoint, or scheduled-process results. Readiness here describes the authored rules, not supplied input validity, deployed configuration, or runtime integration success.

Live export, import, mutation, publication, subscription-state verification, and transfer validation are outside this workflow. Return such requests as unsupported; do not substitute another route. Publication or access prerequisites for a proposed new alias must be reported as manual follow-up, not as a global blocker on a clearly qualified draft.

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| source_evidence | Exact source names and types | Yes | Source selection | Local evidence | Current XML or companion record | resolve_source_evidence | Groovy must refer to evidenced sources | Resolve missing attributes or explicitly accept named assumptions | selected_sources, source_types, assumptions |
| target_shape | Documented target field shape | Yes | Target selection | Local evidence | Local target reference files | validate_target_fields | Source and target must match the intended business meaning and types | Resolve field, length, type and accepted-value gaps | target_fields, type_checks, value_gaps |
| source_handoff | Current source-to-target record | Conditional | Companion needed for source resolution | Local evidence | Companion result | validate_source_handoff | Unexposed or assumed aliases need explicit prerequisites | Return findings to primary Algorithms workflow | source_target_pairs, prerequisites, unresolved_items |
| groovy_approval | Approval of exact Groovy | Conditional | Optional local XML update only | Local evidence | Subsequent explicit user approval | validate_groovy_approval | Groovy drafting precedes XML generation | Present draft first and stop until approved | approval_status, approved_groovy |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MNTALG.CHECK_DEPENDENCIES | step | 30 | resolve_dependency | satisfied->MNTALG.ENFORCE_DESIGN;blocked->MNTALG.REPORT_ISSUES;draft_only->MNTALG.REPORT_ISSUES | MNTALG.RESOLVE_LOOKUPS | stop | Evaluate source evidence, target shape, handoff and optional exact Groovy approval; live runtime readiness is outside scope. |
