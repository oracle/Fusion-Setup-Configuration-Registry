# Shipping Method Schedules Dependency Readiness

Authority: UI-PDF pages 3-5 and SERVICE-PDF pages 1-7, indexed in ora_input_validation.md, plus the developer's authorized read-only REST route, retained Data Loader mutation ownership and exact-target requirements. The two supplied PDF exports were reviewed on 2026-10-22. Reference facts remain authoritative in Fusion, not in the source examples or caller values. Lookup mechanics belong only to ora_reference_lookups.md.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Object, operation access and read route | Verify the described schedule contract and core REST read executor; mutations additionally require the loader's retained registration/schema preflight |
| 2 | Current schedule | Obtain the applicable current target or complete requested collection |
| 3 | Carrier and configured method | Obtain applicable carrier and carrier-specific method evidence |
| 4 | UOM role | Obtain Time or Length UOM evidence when needed |
| 5 | Design and loader handoff | Return dependency outcomes to design enforcement; create no related setup |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| schedule_access | Described object, operation access and selected executor | Yes | Every request | Verify | SERVICE-PDF pages 6-7 establish service privileges; METADATA-26D supplies resource-specific describe; the existing core REST client performs reads and the owning loader session supplies mutation registration | verify_shipping_schedule_access | The source-backed read contract must pass at runtime; reads do not establish write privileges | Use the described core REST read route and loader mutation preflight; keep core and common files unchanged | Verified contract and operation-access evidence |
| current_schedule | Exact current target or requested collection | Conditional | PATCH, DELETE or GET; not required for POST | Lookup | SERVICE-PDF pages 2-3 and 5: current schedule item or complete collection through the selected core REST reader | resolve_existing_shipping_schedule | Existing-record operations need the intended target or full collection | Supply a current identifier when selection is ambiguous; do not use replacement values as selectors | Current-target, concurrency or complete-collection evidence only |
| schedule_carrier | Existing carrier | Conditional | POST or changing carrier on PATCH | Lookup | UI-PDF pages 3-5 and SERVICE-PDF page 5: Service Logistics carrier evidence through the selected core REST reader | resolve_shipping_schedule_carrier | The chosen carrier must resolve before its method can be checked | Provide a reviewed carrier selection and the applicable explicit runtime bindings; the owning resolver verifies actual response fields | Verified carrier evidence |
| schedule_method | Configured method belonging to the carrier | Conditional | POST or changing carrier, mode or service on PATCH | Lookup | UI-PDF pages 3-5 and SERVICE-PDF pages 2 and 5: configured-method evidence through the selected core REST reader | resolve_shipping_schedule_method | The selected method must belong to the chosen carrier | Select a configured method for the carrier and provide applicable explicit runtime bindings; do not invent a carrier or method | Verified method evidence |
| schedule_units | Time or Length unit | Conditional | UOM supplied, or a changed dependent value needs its existing UOM | Lookup | UI-PDF pages 3 and 5: Time/Length unit evidence through the selected core REST reader | resolve_shipping_schedule_units | Lead time and distance use distinct measurement classes | Supply a unit for the requested measurement role and applicable explicit runtime bindings | Verified UOM evidence |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Every applicable dependency has authoritative evidence and current contracts | Only declared supported reads; no related setup creation |
| Blocked | Required input, applicable reviewed binding or authoritative response evidence is absent, denied, conflicting or ambiguous | No external-route substitution or mutation |
| Not Applicable | Operation or supplied fields make a dependency unnecessary | Return not_required without a call; no inferred success for another dependency |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SMS.DEPENDENCIES | decision | 30 | resolve_dependency | satisfied->SMS.DESIGN;blocked->SMS.ERROR | SMS.LOOKUP_UNITS | stop | Consume the completed lookup chain; applicable dependencies require authoritative evidence and inapplicable dependencies require explicit not_required outcomes |
