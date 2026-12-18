# Learning Catalog Events baseline and requirements

## Selected sources

Selected by the user and read on 2026-10-06 for branch
`csardar_learning_catalog_events`.

| Source | Role | Verified revision or scope |
|---|---|---|
| Learning guide skill baseline | Product ownership, catalog scope, business-object mapping and foundation ownership | Learning Catalog Setup Skill, P1, owned by Learning Management; Events mapping confirmed in the published baseline |
| Learning Catalog Setup Skill requirements, section 2.0 Events | Functional requirements, validation, simulations and acceptance criteria | Version 10, updated 2026-09-28 11:59:50 |

The baseline maps Events to `/learningEvents` and the Redwood page
`redwood/learning-catalog/main/manage-learning-catalog-items`. Its BC REST
registration mapping describes product capability and registration ownership;
it does not replace this repository's mandatory Data Loader import workflow or
prove that a particular deployment supports combined parent/activity creation.

## How to apply the sources

- Use the baseline for scope, ownership and dependencies, and requirements section 2.0
  for intended Events behavior. Keep other Catalog objects outside this task.
- Preserve the user's explicit intake defaults: generate event numbers
  automatically, default omitted visibility to Public, and retain explicit
  alternatives. Validate generated identity and the target visibility value.
- Apply the [create contract](create-contract.md) and current target evidence
  before execution. Record differences from the requirements as gaps; do not interpret a
  functional requirement as proof of a supported API or deployed implementation.
- The requirements permit an incomplete Draft proposal. Its title-only simulation does
  not override the source-confirmed requirement for a scheduled activity in the
  actual parent create operation. Never invent a schedule to close this gap.
- The requirements separate Draft creation and activation approvals. Its combined
  simulation does not remove the applicable route's approval gates.

## Acceptance traceability

These are review targets, not claims that live acceptance tests passed.

| Requirements test | Implementation reference | Remaining verification |
|---|---|---|
| EVT-AT-01: identity | `ora_input_validation.md`; title and exact-target lookup rules | Missing/ambiguous identity must produce no write |
| EVT-AT-02: create and activate | `create-contract.md`; `validate_create_contract.py`; lifecycle and dependency rules | Validate core preflight and linked parent/activity rows; independently verify creation, activation and parent/activity readback |
| EVT-AT-03: invalid schedule and references | Input validation, resource lookups and foundation contract | Target resource availability, capacity/waitlist and delivery compatibility |
| EVT-AT-04: active-event changes | Design enforcement, current-state and preview rules | Before/after values, rescheduling and enrollment impact, affected learners, notification impact and persisted readback |
| EVT-AT-05: lifecycle and deletion | Supported Operations and error handling | Finalize and parent deletion remain unsupported in the inspected contract; close/reactivate require their exact state/action contract and learner outcomes |
| EVT-AT-06: duplicate | Copy scope and Draft lifecycle rules | New title, disclosed copied activities/fields, no copied enrollments or source state |
| EVT-AT-07: mixed input rows | Row-scoped input, graph, execution and error rules | Preserve activity grouping, corrections, excluded rows and independent outcomes |
| EVT-AT-08: state changes | Current-state checks and exact-artifact approval rules | Reconcile requirements stale-state expectations with core approval ownership; never silently rebuild an approved artifact |

## Dependency scope

The published Catalog baseline identifies nine foundation owners: application
profile options, lookups, value sets, flexfields, HCM security profiles,
questionnaires, Redwood extensions, filtered lists and HCM data roles. Apply
them conditionally under the requirements and the existing foundation contract; their
presence in the baseline does not require creating all nine kinds of setup data.
Classroom, instructor and supplier setup stays with Learning Resources.

## Execution evidence

The supplied template and previous metadata comparison established parent-key
linkage. Current creation uses core Data Loader as the authority for mapping,
archive integrity, serialization and submission. The Events activity validator
consumes its final artifact facts and applies Events business rules. It does not
require Java source or a separate backend-trace assertion. Core load status and
Event/activity readback establish actual target acceptance; offline tests do not.

## Current requirements and execution reconciliation — 2026-10-27

The current page is version 14, updated 2026-10-14, and Events remains implementation requirement.
Its six grouped acceptance criteria supersede the historical v10 eight-row table
above. Follow `session-create-and-activate.md` for the current coverage mapping.
Core uses a retained in-memory Data Loader session; old saved-preflight and ZIP
approval handoffs are retired. Event creation and activity creation use Data Loader
only. Draft creation and activation are verified and approved as separate loads.
No live success is implied by this implementation or its offline tests.
