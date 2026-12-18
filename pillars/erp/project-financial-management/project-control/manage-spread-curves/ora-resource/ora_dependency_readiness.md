# Manage Spread Curves: dependencies

Period profiles group displayed periods; curves weight amounts across actual periods. No direct profile-to-curve foreign key is established. Financial plan types do not create or assign curves. Resource defaults, planning resource overrides, and plan recalculation belong to owning tasks.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Exact target and curve | Verify target, exact task, native schema and complete current collision/preservation baseline |
| 2 | Scale and translations | Resolve current scale and installed language relationships |
| 3 | Owning assignments | Assign only through the owning task after curve completion |

## Dependency Rules

Prerequisites are obtained in preparation before the runtime dependency node is evaluated. If a template or populated baseline is absent, present exact declared export requests, obtain their owning approvals and acquire the exports through shared.setup-export.task-level-export. Resolve applicable scale/language references through their declared readers and ask for missing business choices. Start core.data-loader only after package preparation; no preexisting session is required. Actual acquisition/startup failure, invalid evidence, pending/denied approval or an unsupported contract blocks its phase. A prerequisite not yet acquired is a next action, not proof of a missing adapter.

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| SC.CURVE | Current identity and baseline | Yes | Create collision check, update or independent readback | Lookup | Approved complete fresh exact-task populated native FSM export | find_spread_curve_by_exact_name | Name is the native migration alternate key; no surrogate identity is needed in the package | Require verified absence for create or one exact baseline for update | Exact Name, classification and complete exported baseline |
| SC.SCALE | Amount Scale | Conditional | Create or requested scale change | Lookup | Declared standard lookup reader | resolve_spread_curve_amount_scale | Current task selection required | Use declared exact-code resolution | Verified scale and meaning |
| SC.LANGUAGE | Installed translations | Conditional | Translation rows supplied or changed, including parentDescriptionLanguage normalization | Lookup | Declared installed-language reader and captured source relationships | resolve_spread_curve_languages | Child identity is parent plus language | Resolve both language fields and preserve update relationships | Language and SourceLang |

Usage is not a create prerequisite. Retirement/deletion and assignment changes are unsupported; SC.INPUT refuses them before reference resolution. Future expansion must supply complete owning-reference coverage before enabling those operations. A supported EndDate update does not assert that a curve is unused and must not be described as deletion, detach or retirement.

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Applicable resolver supplies exact required evidence | Approved read-only route only |
| Blocked | Declared reader actually unavailable, ambiguous/failed resolution, invalid evidence, pending/denied approval or undocumented contract | No mutation or invented replacement; report phase and exact error or required approval and follow the declared acquisition/correction step |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SC.DEPENDENCIES | step | 30 | resolve_dependency | ready->SC.DEFAULTS;blocked->SC.ISSUES | SC.LOOKUPS | stop | Task Hook evaluation of the final ZIP before preview: verify evidence obtained through preparation/acquisition |
