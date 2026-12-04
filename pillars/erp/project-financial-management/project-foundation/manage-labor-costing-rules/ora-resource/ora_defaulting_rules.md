# Labor Costing Rule Defaults

The completed proposal and native FSM parent must contain an explicit start
date. The user may omit it from a new-rule request: the client default below
supplies that value during preparation, before final immutable artifact preparation. This is a
user-approved workflow default, not the entity-layer database default. A
verified native import with a blank StartDateActive cell was rejected with
FND_CMN_REQ_ATTRIB_API_SERV; do not expect FSM to supply the date.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| CostingMethod | Declared create-only client UI-alignment policy lcr-rates-create-v1: Rates, resolved dynamically through resolve_labor_costing_method to the intended target's enabled/effective meaning/code tuple before native preparation | Method omitted on new-rule request only. This versioned client policy is not an automatic FSM blank-method default or a universal target default. Record policy ID, skill version, target, response language, matched meaning/code and effective eligibility provenance. If the target response language cannot uniquely match the policy meaning or a declared authoritative localized binding, hold and request an explicit method; no inferred translation | Never override supplied method. Explicit blank/null needs clarification; missing/disabled/ineligible/ambiguous policy match holds, with no first-row or hardcoded code fallback. Keep original omission separate from effective tuple | |
| StartDateActive / From Date | Today's calendar date from the active FSCR workflow's current-date context and explicitly selected business timezone. If a timestamp is supplied derive its date in that timezone; a business date needs same-request timezone provenance. Never use an attachment clock, laptop timezone, HTTP Date or assumed database date | New-rule preparation only when start omitted or an empty source cell has no explicit leave-blank instruction. Explicit 'leave the from date blank', explicit-null, whitespace-only and invalid dates are not default requests. Freeze one context per selected batch | No; preserve valid supplied dates. Missing/invalid/conflicting authority leaves unresolved; explicit leave-blank intent returns invalid-input without native preparation | |
| Optional new-child names | Omitted/blank multiplier, project or task stays blank under ora_input_validation.md; no reference-name default or first match | New mapping/default only; task-without-project invalid, BU required | Preserve presence and supplied names; explicit-null needs clarification, never existing-state clearing | |
| Other values | No established task default; preserve supplied values | Every proposal | No | |

## Default Application and Evidence

| Situation | What Happens |
|---|---|
| New request needs the start-date default | First check intent: explicit leave-blank is invalid and never becomes today. Otherwise resolve the authorized workflow date once, retain original omitted/unspecified-empty presence, record date provenance/timezone and validate completed range before native preparation |
| New request omits method | Apply lcr-rates-create-v1 during preparation, independently resolve Rates through target lookup, record original omission plus policy and target tuple provenance and review the effective value before final immutable artifact preparation. If method default authority/unique resolution is missing, hold; never inject a default through Task Hook changes |
| Bulk request mixes supplied and missing start dates | Use the same frozen workflow date only for eligible missing dates; retain each supplied date and its parent association. Return every row's result. An invalid supplied date is an input issue, not permission to replace it with today |
| Date range after defaulting | Apply the date validation owned by ora_input_validation.md to the effective start/end pair. An end date before the resolved start blocks that row; do not change either date to force acceptance |
| Task review and native serialization | Show the resolved From Date and its workflow-date/timezone provenance during task review before the normal loader preview. Serialize the explicit date as YYYY/MM/DD. Do not alter core's final preview format or introduce another approval gate |
| Final artifact prepared or approval pending | Validate the captured date against the reviewed concrete proposal. Do not recompute today, modify captured records or inject a default through Task Hook results. A missing/mismatched date blocks that load and requires freshly prepared source, validation, preview and approval through the owning Data Loader workflow |
| Proposal crosses midnight | Keep its reviewed date frozen; elapsed time does not silently rewrite prepared or approved data. If the user requests a newly current date, prepare a revised proposal and obtain the normal fresh loader approval |
| Existing rule or other operation | Return unsupported-operation before defaults, lookups or preparation for all existing-rule/child updates, append, clearing, rename, update no-op, delete, upsert or replay. No package or mutation |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LCR.DEFAULTS | decision | 2 | apply_default | applied->LCR.DEPENDENCIES;preserved->LCR.DEPENDENCIES;unresolved->LCR.ISSUES | LCR.INPUT | stop | Apply only the documented create default during preparation; preserve supplied/frozen dates and hold missing date authority or invalid completed proposals |
