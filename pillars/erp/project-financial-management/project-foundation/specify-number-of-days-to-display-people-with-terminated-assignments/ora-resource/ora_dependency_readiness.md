# Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Target and declared read contract | Resolve the selected environment and schema-confirmed provider reads |
| 2 | Profile and Site baseline | Consume exact definition, complete level and Site collection evidence, and matching Site item |
| 3 | Request classification | Distinguish view, exact no-op and changed-value request before requiring write capability or authorization |
| 4 | Changed-value preflight | Both routes require active definition and Site-only writable capability. REST alone requires advertised PATCH support and Profile Options write authorization. FSM requires the fresh-export comparison and captured-package gates in design enforcement |
| 5 | Write approval and verification | Use the selected Core workflow's exact preview and final approval; FSM approval follows task-rule validation. Independently read back after confirmed completion |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| PJFTERM.SCHEMA | Supported provider read contract | Yes | Every request | Lookup | Core service metadata | resolve_terminated_assignment_profile_schema | Prevent guessed child paths or fields | Resolve the exact unsupported capability if discovery fails | Schema mapping and observed method/field capabilities |
| PJFTERM.BASELINE | Exact profile definition | Yes | Every request | Lookup | Core profile definition | resolve_terminated_assignment_days_profile | Prevent wrong profile or target | Resolve target/profile identity | Identity and activation facts |
| PJFTERM.CAPABILITY | Profile level capability | Yes | Every request; writable Site-only capability for a changed update | Verify | Core profile levels | resolve_terminated_assignment_profile_levels | Capability flags do not establish user authorization | Report observed restrictions; resolve them before a changed update | Complete level baseline and Site flags |
| PJFTERM.SITE_ROWS | One existing Site row | Yes | Every request | Lookup | Core Site collection | resolve_terminated_assignment_site_rows | Never create a missing row or select among duplicates | Resolve missing or ambiguous Site state | Cardinality, key and raw stored value |
| PJFTERM.SITE_ITEM | Exact matching Site item | Yes | Every request and update verification | Verify | Core Site item and prior collection evidence | resolve_terminated_assignment_site_value | Bind baseline and readback to the exact existing row | Reconcile disagreement before continuing | Exact current or verified value |

The Core Workflow Handoff in the task manifest owns mutation approval and
execution. Approval is not obtained by a profile lookup. These dependency rows
consume the named read evidence; lookup mechanics have one owner in
ora_reference_lookups.md.

For REST update only, authorization handling belongs to the defined Profile Options provider workflow.
This task adds no independent role or privilege lookup. Preserve provider
prerequisites; if a changed-value request requires an authorization check with
no supported workflow, return an unresolved REST prerequisite and stop before writing.
Do not replace it with administrator attestation or schema capability. Use
documented workflows or commands through Codex directives, without importing
framework internals. Read-only views and exact no-ops require no mutation approval
or write-privilege evidence; they must not reach the update handoff.

For FSM import, the separate Profile Options write-privilege check and REST PATCH
support are not prerequisites. Require fresh-export comparison evidence from the
manifest's preparation workflow and the exact final prepared native archive. Do not
require final import approval during this read-only task hook. Core Data Loader
owns its runtime authentication, authorization, validation and final approval;
do not skip its gates or infer permission from a successful REST read.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFTERM.CHECK_READINESS | step | 7 | resolve_dependency | ready->PJFTERM.APPLY_DEFAULTS;blocked->PJFTERM.HANDLE_ERROR | PJFTERM.READ_SITE_VALUE | stop | Consume completed lookup evidence; distinguish read-only/no-op readiness from changed-value write prerequisites |
