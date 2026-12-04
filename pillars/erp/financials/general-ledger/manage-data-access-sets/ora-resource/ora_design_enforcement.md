# Manage Data Access Sets Design Enforcement

Authoring source: the derived Manage Data Access Sets FSCR resource analysis workbook, Validations!A18:E29, FSCRDecision!A5:C16 and TBDRegister!A5:E15. The workbook supplies authoring evidence; these canonical tables own runtime rules.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Existing-state decision | Resolve collision, semantic comparison and pending lifecycle state before considering a new definition |
| 2 | Assignment and default scope | Evaluate ledger eligibility, dimensions, ADB compatibility and intentional default-ledger access |
| 3 | Restrictions and branch eligibility | Evaluate applicable segment, hierarchy, management and implicit-mode gates |
| 4 | Optional and bulk scope | Evaluate populated DFF, future scheduling, overlapping access and selected-row policy |
| 5 | Package contract | Evaluate current populated export contract and minimal requested parent/child scope before the execution gate |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Explicit create or known existing implicit definition | Error | compare_existing_das | Explicit name availability is unknown, an explicit name collides with a ledger/set, a known definition conflicts, or an earlier accepted import remains unresolved | Verified identical state is a no-op; reconcile accepted prior operations. Fresh implicit creation uses its manifest contract without an absence gate | No silent overwrite or uncertain replay |
| Explicit assignments | Error | resolve_coa_calendar | Mixed CoA, calendar name or period type | Split into separate DAS requests with intentional names and scopes | Only with reviewed new input |
| Explicit assignments | Error | read_ledger_readiness | BOSS completeFlag is not true for explicit L, required membership is unresolved, or multiple distinct leaves have conflicting income-statement ADB treatment | Complete prerequisites or choose a compatible assignment group | No |
| Explicit default ledger supplied | Error | resolve_ledgers | Default is absent from requested assignments, is a set or is incompatible | Include the intended default ledger assignment and its explicit privilege, or omit default | No automatic all-values read/write assignment |
| Restricted values | Error | verify_segment_values | Wrong segment/value set, invalid single value, unverified hierarchy node or unsupported date scope | Correct exact restrictions; preserve leading zeros | No broadening to all values |
| Management segment selected | Error | resolve_segment_context | No GL_MANAGEMENT label/value set or current FSM metadata/qualified field contract does not support M | Use the supported requested scope; do not reinterpret management as primary balancing | No |
| Parent hierarchy selected | Error | resolve_segment_context | Wrong segment-associated tree, inactive/expired version, ambiguous version or missing node | Select one valid intended version; explain future-effective scope | No |
| Primary balancing DAS and segment-value security by business function coexist | Warning | resolve_segment_context | No additional blocker solely for coexistence; different security controls can yield different effective results | Explain Oracle's recommendation to choose one primary-balancing control approach; never disable other security from this task | No automatic changes |
| Implicit-for-ledger | Error | read_ledger_readiness | Missing implicit intent, wrong category/dimensions, known conflicting definition or uncertain earlier import | Build the fixed header-only request and verify the successful import log. Null linkage and empty secured results are not blockers | No ledger export/re-import mutation here |
| New create package | Error | verify_new_das_rows_only | Captured rows exceed selected explicit-new groups or requested implicit headers, contain known existing/unrelated rows, duplicates/orphans or manual implicit children | Include only selected requested rows and preserve metadata; implicit_create_requested does not require global absence proof | Regenerate before capture; otherwise cancel and re-preview |
| Packaging | Error | read_das_template | Wrong source mode/task/environment, changed metadata/headers, missing member, unrelated generated data or duplicate members | Use the one selected template-only implicit source or populated explicit source and the exact minimal delta | Local regeneration only |
| DFF data requested | Error | | Missing target context validation evidence | Validate the requested DFF fields before packaging; ordinary creates leave all DFF values empty | No guessed values |
| Future-dated access | Error | | Future dates lack explicit scheduling intent or the applicable value/tree evidence does not cover the requested access date | Obtain intended schedule and matching evidence through the already applicable restriction resolvers; report scheduled scope without claiming immediate access | No invented dates |
| Overlapping assignments | Error | | Overlapping restrictions or R/B on the same scope do not have one unambiguous intended result | Resolve the intended privilege and scope before packaging; never silently combine access | Only reviewed new input |
| Multiple DAS requests | Error | | Any requested DAS or assignment remains invalid and no valid subset was explicitly selected | Retain row-level diagnostics; block the package by default or prepare the explicitly selected valid subset with each complete parent/child group | Only an explicitly selected subset |
| Existing child changes | Error | compare_existing_das | User expects changed privilege/value/tree on an existing persisted assignment | Child fields are insert-only in the observed entity; route a separately reviewed update/removal workflow | No create-as-update |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| compare_existing_das | Every request | Current exact comparison, collision result and coverage | ora_reference_lookups.md |
| resolve_coa_calendar | Every request | Compatible CoA/calendar/type tuple | ora_reference_lookups.md |
| resolve_boss_ledger | Explicit ledger readiness or optional existing linked implicit evidence | Exact current ID/name/type, Boolean completion and implicit reference | ora_reference_lookups.md |
| read_ledger_readiness | Every request | Applicable ledger eligibility, members, ADB and implicit state | ora_reference_lookups.md |
| resolve_ledgers | Every assignment/default/implicit target | Canonical identity and object type | ora_reference_lookups.md |
| verify_segment_values | Restricted B/M rows | Exact eligible values or nodes | ora_reference_lookups.md |
| resolve_segment_context | B/M rows | Correct label/value set and applicable tree/version | ora_reference_lookups.md |
| read_das_template | Create delta | Verified template shape and provenance | ora_reference_lookups.md |
| verify_new_das_rows_only | Final package and captured content before preview | Exact selected new parent/assignment row sets, excluded identical groups, counts and metadata/header preservation | ora_reference_lookups.md |
| verify_implicit_import_log | After implicit import | Successful business/detail statuses, exact processed definitions, zero failures/warnings and captured package identity | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DAS.DESIGN | decision | 50 | design_enforcement | pass->DAS.EXECUTION_GATE;blocked->DAS.RETURN_ISSUES | DAS.DEFAULTS | stop | Final values ready for package/preview |
