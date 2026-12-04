# Manage Conversion Rate Types design enforcement

Authoring source: manage-conversion-rate-types-fscr-resource-analysis.xlsx,
FSCR Decision!A7:C15, Parent Child!A6:C13, User Inputs!A12:D14 and
Experiments!A12:D12. Preserve the existing supported create/update scope.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CRT.DESIGN | step | 50 | design_enforcement | valid->CRT.GATE;blocked->CRT.ISSUES | CRT.DEPENDENCIES | stop | Proposed parent/child state is available |

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Intent and existing state | Classify create, identical ensure/no-op, or explicitly requested update |
| 2 | Cross-rate consistency | Validate pivot, contra membership and feature flags |
| 3 | Mutation scope | Keep only intended parent groups; preserve complete child membership for explicitly updated parents |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Create or ensure finds existing name | Blocker on conflict | find_conversion_type_baseline | Existing values differ from requested values; generic create does not authorize overwrite | Identical requested state returns ALREADY_EXISTS without import; otherwise request explicit update intent | No silent overwrite or rename |
| Update requested | Blocker | find_conversion_type_baseline | Parent absent, original name changed, or request attempts to remove existing contra membership | Require exact existing name. Support scalar changes and additive contra membership only; preserve existing membership rows | Only requested changes, with full target-parent state in preview |
| Any request targets Spot, Corporate, User or Fixed | Blocker for mutation | find_conversion_type_baseline | Request attempts to create or change a predefined type | An identical ensure may return ALREADY_EXISTS; otherwise select a distinct custom name. This skill does not alter predefined types | No |
| Cross rates Y | Blocker | resolve_conversion_currencies | Pivot missing/ineligible or any contra equals pivot | Supply a verified pivot and distinct eligible contra currencies | No guessed currencies |
| New cross rates N | Blocker | | Pivot or contra inputs supplied, or override Y | Clarify whether cross rates should be enabled. Do not silently discard supplied cross-rate instructions | No |
| Disabling cross rates on existing parent | Blocker on contradiction | find_conversion_type_baseline | Request also explicitly enables override or adds contra currencies | Preserve existing membership and pivot; disable overrides explicitly if required. Explain that existing daily rates remain | No implied deletion |
| Zero or one contra with cross rates Y | Warning | | None; a pair requires at least two distinct contras | Allow the setup but disclose that it cannot yet generate a cross pair | No invented second contra |
| Child serialization | Blocker | | Payload includes generated nonself Y pairs, parentless rows, duplicate memberships or unrelated exported parents | Author only self N memberships; Fusion generates directional pairs | Regenerate the unsubmitted artifact from resolved inputs |
| New DFF, FEM or definition access security configuration requested | Blocker | | Request supplies new advanced configuration or changes an existing advanced value without a separately supported source-grounded contract | Return UNSUPPORTED with the requested fields. Ordinary creation uses the documented empty/N values; supported updates preserve existing advanced values | No dropped input or guessed context |
| Global default type requested | Blocker | | Request includes making this the application's default conversion type | The UI writes GL_SYSTEM_USAGES; this task's FSM export contains no such field. Report unsupported scope rather than pretending the parent CSV covers it | No |
| Daily rate amounts, ledger assignment, ESS calculation or deletion requested | Blocker for this task | | Work falls outside conversion-type setup or attempts deletion of a conversion type | Route separately; conversion types cannot be deleted through the documented task | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_conversion_type_baseline | Existence, update and preservation checks | Exact parent and complete child membership set | ora_reference_lookups.md |
| resolve_conversion_currencies | Cross-rate currency consistency | Canonical eligible currency codes | ora_reference_lookups.md |
