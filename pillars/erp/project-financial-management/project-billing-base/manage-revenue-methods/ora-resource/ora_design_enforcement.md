# Manage Revenue Methods — Design Enforcement

Mandatory method-design gates. Downstream contract selection and revenue generation are excluded from method-creation readiness. Technical operation gaps remain implementation-owned.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Scope | Only reviewed method and assignment operations; hold destructive/percentage replay paths |
| 2 | Identity and eligibility | Use current scoped complete evidence; validate all applicable references |
| 3 | Materialization | Preserve unrelated fields/children/languages, apply defaults per parent, include correct percentage child in native context |
| 4 | Execution ownership | Use only core.data-loader for FSM import and retain its Task Hook, immutable preflight and exact approval controls |
| 5 | Business completion | A completed job or existing parent ID is insufficient; compare complete independently read state |

Before create assignment preparation, require a captured user choice per parent. Missing choice or selected details returns MISSING_INPUT with a prompt. Do not derive optional associations from mode defaults, delivered reference availability or an empty assignments list. Validate chosen assignments only; NONE must not gain optional children. Event-only maintenance instead identifies the existing assignment and preserves its current level/mode without create-intake questions.

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Before graph evaluation | Blocker |  | An intended operation is neither supported creation nor an existing custom configurator event-only update, or requests a held mutation | Evaluate the create matrix or event-only preservation contract. Never reframe a mutation as create or omit an unresolved record | No silent downgrade or omission |
| Existing configurator event update | Blocker | find_revenue_method_state | Missing/ambiguous baseline or assignment, unqualified custom origin, changed parent/translation/assignment key or unrelated value, or mixed create/update intent | Copy complete current native state. Allow only selected EventTypeName and its derived transient EventAdjustFlag to differ. Existing plan association alone does not block this field change. Preserve every sibling including inactive rows. No remove/recreate | Event-only delta, no other maintenance |
| Existing configurator event update | Blocker | find_revenue_event | New event missing, ambiguous, incomplete, adjustable, not revenue-only or reserved | Resolve exact current event and derive adjustment flag using the same eligibility as new selection. An unchanged event is a local no-op, not a reason to replay an import | No event substitution or prerequisite creation |
| Every create identity | Blocker | find_revenue_method_state | Complete current baseline is unavailable, wrong-scope or ambiguous; or requested R/name already exists | Require fresh complete native data and zero exact matches; never merge an explicit create | No first-match or already-matches substitution |
| RATE_BASED create | Blocker |  | Either rate source is missing or invalid, or TRANSFER_PRICE is supplied with intercompany N | Require both independently selected eligible rate-source codes; preserve exact explicit choices | Correct input before preparation |
| Any supported create with assignments | Blocker | find_revenue_extension | An applicable reference is missing, ambiguous, incomplete or ineligible; percentage child mismatches; duplicate assignment/order; more than ten configurators; or multiple active predefined extension assignments | Apply only relevant resolvers and the assignment preparation rules. No invoice method, plan, budget or forecast prerequisite is introduced | No downstream or prerequisite configuration writes |
| Any supported create with assignments | Blocker | find_revenue_configurator | An applicable reference is missing, ambiguous, incomplete or ineligible; percentage child mismatches; duplicate assignment/order; more than ten configurators; or multiple active predefined extension assignments | Apply only relevant resolvers and the assignment preparation rules. No invoice method, plan, budget or forecast prerequisite is introduced | No downstream or prerequisite configuration writes |
| Any supported create with assignments | Blocker | find_revenue_event | An applicable reference is missing, ambiguous, incomplete or ineligible; percentage child mismatches; duplicate assignment/order; more than ten configurators; or multiple active predefined extension assignments | Apply only relevant resolvers and the assignment preparation rules. No invoice method, plan, budget or forecast prerequisite is introduced | No downstream or prerequisite configuration writes |
| Each included native parent | Blocker |  | BillMethodFlag is not R; name/required fields fail; type is omitted/blank in final CSV; or requested status/intercompany/type/calculation values differ from frozen intent | Materialize explicit type per parent and use the reviewed defaults only on new records. Preserve values and reject package drift | Reprepare before approval |
| Immutable native ZIP | Blocker |  | Wrong task/scope/headers/member set, missing or additional intended parent, duplicate requested R/name identity, unexpected child or translation, invalid metadata or missing exact preflight binding | Retain all three target-native CSV members and unchanged ASM metadata. Populate exactly the retained intended parent set, with one row per distinct R/name. One or more parents may share the ZIP; each must pass all applicable checks before handoff | No override or hand-built core envelope |
| Controlled sandbox qualification | Blocker |  | No active Run Book, owning Data Loader preflight, declared fresh-export readback plan or mandatory owner approval route | Permit task validation and preview preparation for authorized single or bulk creation within the supported profile. Require passed task rules and exact-artifact approval before submission; neither is a prerequisite to evaluating this rule | Use only core.data-loader |
| Completion | Blocker | find_revenue_method_state | After-state is unavailable; intended values mismatch; children are missing/extra; unrelated state changes; or translations mismatch | Compare every parent, full assignment key/value group and language row. For event-only updates permit only the approved selected event delta; every other persistent value must match before-state. EventAdjustFlag and AsmFlag are transient controls. Require terminal native result and independent fresh data export; reconcile actual survivors after errors | No business PASS from initiation or a parent ID |

## Held operations

Only existing custom ordinary configurator event-only updates are added to maintenance scope. Other existing-state updates/additions, processing-order changes, clearing, rename/delete, delivered mutation, percentage replay, mode/classification transitions and explicit translation maintenance remain held. No deletion or configurator/extension replacement is introduced. Live native acceptance is recorded separately from local tests and graph readiness.

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_revenue_method_state | Before create/update/no-op and verification | Exact full parent/assignment/translation state, including inactive rows | ora_reference_lookups.md |
| find_revenue_extension | Each included extension | Delivered reference definition or current custom identity; R process, active dates, predefined flag and provenance | ora_reference_lookups.md |
| find_revenue_configurator | Process assignments | Exact name, active status, PJB_REVENUE process | ora_reference_lookups.md |
| find_revenue_event | Process BILLING_EVENT assignments | Exact name and complete new-selection eligibility | ora_reference_lookups.md |


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJB.RM.DESIGN | step | 50 | design_enforcement | passed->PJB.RM.HANDOFF;issues->PJB.RM.ERROR | PJB.RM.DEFAULTS | stop | Apply business rules and supported-operation limits; incomplete runtime contracts block handoff |
