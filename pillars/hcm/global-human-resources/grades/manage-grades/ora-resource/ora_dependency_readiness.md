# Manage Grades Dependency Readiness

## Purpose

Defines the conditional references required by Manage Grades. This task never creates or infers dependencies.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Reference-data set | Resolve the explicit Set, or the declared COMMON default when omitted, before any Grade identity or duplicate-name lookup |
| 2 | Action Reason | Resolve a supplied Action Reason |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| grade_set | Effective reference-data Set | Yes | create | Verify | Explicit Set input or declared COMMON default, then Reference-data validator | resolve_grade_set | Places the Grade in one verified Set before uniqueness checks | Provide one exact Set, or omit both Set fields to use the verified COMMON default | SetId and SetCode |
| action_reason | Action Reason | Conditional | A mutation supplies ActionReasonCode | Verify | Current loader contract | resolve_grade_action_reason | Preserves one supported reason | Provide one exact code | ActionReasonCode |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Every applicable dependency has exact evidence | No |
| Lookup | A declared resolver can resolve the dependency | Read-only lookup only |
| Verify | Existing evidence must be confirmed | No |
| Not Applicable | The dependency condition is false | No |
| Needs Input | A required selector is missing | No |
| Unresolved | Resolution is absent, ambiguous, or incompatible | No |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| GRD.DEPENDENCIES | decision | 2 | resolve_dependency | ready->GRD.READ;not_required->GRD.READ;needs_input->GRD.ERROR;unresolved->GRD.ERROR | GRD.VALIDATE | stop | After input validation and before every Grade identity, availability, duplicate-name, or history lookup; for create, resolve and retain the exact SetId and SetCode from the explicit Set or the declared COMMON default first |
