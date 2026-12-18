# Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Type ownership | Preserve General and integration-owned types |
| 2 | Identity and conflict | Distinguish absent, existing, conflicting and unknown state |
| 3 | Requested field surface | Confirm every requested field is expressible in the selected route |
| 4 | Native create scope and release | Check each proposed new parent against the current native schema and the retained task load evidence |
| 5 | Package selection | Select the import plan for the complete validated request before Data Loader preview |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Existing class is GENERAL or another non-DOCUMENT class | Mandatory | find_deliverable_type_by_identity | Request would modify a protected or out-of-scope type | Preserve every existing field and report UNSUPPORTED | No |
| Create or supplied Name conflicts in the selected enterprise | Mandatory | find_deliverable_type_by_identity | Exact conflict or unresolved equality behavior | Do not suffix, merge or overwrite automatically; obtain a distinct intended name | No automatic correction |
| Distinct proposed create names differ only by case or surrounding whitespace | Mandatory | | The complete request contains possible identity conflicts between proposed rows, even when every name is absent from the target snapshot | Return BLOCKED for the whole request with the conflicting row positions; compare case-folded, surrounding-whitespace-stripped copies only to detect possible conflicts. Preserve the original names and require distinct intended names; do not infer product equality, deduplicate, suffix or prepare a subset | No automatic correction |
| Update omits a value | Mandatory | find_deliverable_type_by_identity | Existing value would be replaced by a creation default or implicit clear | Preserve the existing value and show only requested changes | No inferred change |
| Every requested value already matches | Mandatory | find_deliverable_type_by_identity | Comparison is incomplete, stale or failed | Return ALREADY_MATCHES only after full authoritative comparison of requested fields; ignore omitted creation defaults and perform no write | No |
| New create reaches package preparation | Mandatory | find_deliverable_type_by_identity | From Date is unresolved, date provenance is missing for a defaulted value, or effective-date validation failed | Permit only a validated supplied date or the eligible resolved creation default; otherwise return BLOCKED before preparing any package. Existing exact-match comparisons do not require creation defaults | No inferred correction |
| Disabled change is requested through FSM | Mandatory | verify_deliverable_type_task_schema | Neither native CSV has a Disabled column | Return UNSUPPORTED for that change; do not add a column or claim it applied | No |
| Rename, explicit optional clear or translation mutation is requested | Mandatory | find_deliverable_type_by_identity | The request exceeds the validated new-parent field surface | Return UNSUPPORTED for the affected operation; do not silently create another type or infer translation merge behavior | No |
| Existing values differ and operation is update | Mandatory | find_deliverable_type_by_identity | Existing-row import and translation-preservation behavior has not been exercised | Return UNSUPPORTED with the exact requested differences; do not apply creation defaults or issue a name-keyed upsert | No |
| Native package is for another release | Mandatory | verify_deliverable_type_task_schema | Target and schema compatibility is not established | Use the applicable current target template and verify behavior; no cross-release compatibility inference | No |
| Native task CSV package is selected for import | Mandatory | verify_deliverable_type_task_schema | Metadata is not for this exact TASK, or the selected import operation expects an offering, functional-area or implementation-project package instead | Return BLOCKED with observed package scope and selected operation. Keep the automated route through core.data-loader for this exact task. For separately requested manual import guidance, use the matching task's Import from CSV File action as described in ora_error_handling.md; another scope requires its own native export and a separately selected workflow | No metadata relabeling or route substitution |
| A request repeats a proposed row from an accepted or uncertain load on the same target | Mandatory | | The prior Data Loader request for that row has an unreconciled outcome | Return BLOCKED before package preparation and apply the uncertain-outcome rule in ora_error_handling.md to the original request | No redispatch |
| Retained native import evidence confirms an unresolved alternate-key failure for a proposed create | Mandatory | resolve_deliverable_type_enterprise | The owning workflow's terminal diagnostic meets the Native row-processing evidence rule in ora_error_handling.md and matches this target, release, task, class and enterprise | Return BLOCKED for the complete request before preparing a ZIP or requesting approval. Resume only after verified native create behavior for the affected key. Shared class and enterprise values, or an earlier failure from another target or release, are insufficient to establish this blocker | No retry or split for this failure |
| One or more new absent-name creates are eligible | Mandatory | verify_deliverable_type_task_schema | An eligible row is omitted, duplicated or changed, or the artifact includes an existing or protected row, unsupported field or incorrect native date | Prepare one native task ZIP with one parent row per eligible create in request order. Preserve DOCUMENT, the export-derived EnterpriseId, the exact native headers and YYYY/MM/DD dates. Retain native metadata and the header-only translation member. Use the one-row plan only under the verified batch limitation rule below. A request with any blocked row stays blocked before package preparation | No automatic expansion |
| A verified batch limitation requires ordered one-row imports | Mandatory | verify_deliverable_type_task_schema | A batch-only limitation is established, but same-target task, release and native contract evidence does not demonstrate successful one-row creates, or Data Loader cannot validate and bind every one-row ZIP before a single approval | Return BLOCKED when the one-row route cannot be established. When eligible, select it before approval and prepare a native ZIP for each eligible row in request order. Apply Approved create plan in ora_error_handling.md. Keep the one-package plan when no batch-only limitation is established | Only for a verified batch-only limitation |
| Native validation requires translation records for a new parent | Mandatory | verify_deliverable_type_task_schema | Header-only translation member is rejected by the current native workflow | Return BLOCKED with the actual diagnostic; do not synthesize language codes or copy another type's translations. Successful structural validation is not proof of saved translation behavior | No |
| Other requested fields depend on a held change | Mandatory | | Completing a subset would misrepresent the requested result | Return held_changes and obtain an explicit supported scope; do not report the entire request complete | No silent subset |
| Type is saved for later deliverable selection | Mandatory | find_deliverable_type_by_identity | Save success or exported dates are being used as proof of current availability | Use the LOV readback contract for current dates and DisabledFlag. Do not infer stored N or availability from CSV; report downstream selection and any state without an established expectation as unverified | No inferred availability |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_deliverable_type_by_identity | Identity, protection, conflicts, no-op and preservation checks | Complete existing identity and requested/current values | ora_reference_lookups.md |
| verify_deliverable_type_task_schema | Package-field applicability and release checks | Exact task, native headers, release and supported field surface | ora_reference_lookups.md |
| resolve_deliverable_type_enterprise | Apply a retained native alternate-key failure to a proposed create | Export-derived enterprise and same-target release | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJE.DT.DESIGN | decision | 50 | design_enforcement | eligible->PJE.DT.HANDOFF_GATE;already_matches->PJE.DT.ALREADY_MATCHES;blocked->PJE.DT.RETURN_ISSUES | PJE.DT.VALIDATE_EFFECTIVE_DATES | stop | Evaluate Design Rules for the complete request, including native package scope, an applicable unresolved alternate-key failure and the evidence required for ordered one-row imports. Send eligible create plans to the handoff gate and complete exact matches to the no-load terminal |
