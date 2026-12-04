# Scoring Data Points design enforcement

Sources resolve in ora_input_validation.md. These are the approved deliverable boundaries. SDP-DESIGN corroborates the enabled-only product scope; SDP-CODE does not establish generic importer rejection of other fields. Export visibility and UI editability never expand this task's mutation contract.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Scope and identity | Accept only existing-record ActiveFlag changes with one resolved existing target |
| 2 | Preservation | Preserve other primary fields, translations, consumers and unrelated rows |
| 3 | Runtime readiness | Keep unresolved source authority, resolver/import semantics and selected-route bulk support blocked |
| 4 | Governed preview | Route the validated package through active Run Book and core.data-loader; changed context invalidates approval |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every request | Error |  | Request includes creation, insert, clone, upsert, delete, rename, new translations or another business-field change | Explain supported enabled-state update; reject before candidate construction | No silent correction or operation override |
| Existing target | Error | find_existing_scoring_data_point | Missing, ambiguous, stale or wrong-environment identity/baseline | Obtain fresh exact-task evidence; no insert fallback | No guessed name or ID |
| Preserved executable definitions | Error |  | SQL, expression, function, level, description, metric/order or language edits requested | Reject this task request; retain unchanged opaque transport cells | No SQL execution or definition authoring |
| Candidate preparation | Error |  | Missing explicit state, changed nonallowed values or altered translation topology | Clarify state or reconstruct from approved baseline | No clearing or fabricated child |
| Multiple targets | Error |  | Selected-route bulk update/preservation support has not been established | Keep bulk capability blocked; preflight does not imply transactional rollback | No arbitrary size limit or partial submission |
| Execution readiness | Error |  | Import/preservation semantics or required resolver authority remain TBD | Disclose capability blocker; source and offline checks are not live qualification | No readiness override to claim supported behavior |
| Restoration | Error |  | Reverse update lacks observed baseline or separate exact-candidate approval | Restore only ActiveFlag on the same existing identity through Core | No deletion or new test record |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_existing_scoring_data_point | Every requested update | Existing target state and complete preservation baseline | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SDP_DESIGN | step | 5 | design_enforcement | success->SDP_GATE;failure->SDP_ISSUES | SDP_DEFAULTS | stop | Every design; SDP-SCOPE, SDP-DESIGN, SDP-TRANSPORT |

<!-- fscr-supported-operations: update -->
<!-- fscr-update-fields: ORA_IEX_SCORE_COMP_TYPE::ActiveFlag -->
