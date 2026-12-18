# Dependency Readiness

Source IDs resolve in ../references/source-register.json.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Business Unit and Enterprise | Must preexist; never create prerequisite in this task |
| 2 | Application and applicable event mapping | Resolve actual application identity and disambiguate event/entity/WHT context |
| 3 | Requested optional reference values | Resolve only when supplied or conditionally required |
| 4 | Existing Application Tax Options | Fresh exact-scope classification before candidate |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| ATO-DEP-BU | Target Business Unit | Yes | All | Required | Current authorized target context plus FSM import hook | resolve_business_unit | Import skips unknown BU | Fix target crosswalk; do not create BU implicitly | Name; EnterpriseId |
| ATO-DEP-APP | Target application | Yes | All | Required | Current application identity plus FSM hook | resolve_application | ApplicationId required | Choose exact eligible application; no guessed short name | ApplicationShortName |
| ATO-DEP-EVENT | Event mapping context | Conditional | EventClassCode or EntityCode supplied | Conditional | Exact task export and FSM event resolver | resolve_event_context | Part of uniqueness | Both codes must identify the intended mapping; do not infer WHT | EventClassCode; EntityCode; WhtTaxFlag |
| ATO-DEP-REF | Optional classification/hierarchy/currency | Conditional | Supplied or source condition requires | Conditional | Verified target LOV evidence; source-bounded FSM validation | resolve_optional_references | Display label is not import code | Keep unresolved references explicitly pending; do not test by unapproved import | Canonical codes |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| SATISFIED | Exact unique prerequisite evidenced | Read only; no prerequisite creation |
| MISSING | Successful lookup has zero matches | Block affected row |
| AMBIGUOUS | More than one eligible match | Block; ask scoped identity question |
| UNAVAILABLE | Access/transport contract unavailable | Source-confirmed FSM fallback may be proposed through normal approval; no fabricated validation |
| EVIDENCE_UNRESOLVED | Behavior or mapping has not been proven | Disclose exact affected fields; no identity/audit/invalid-data override |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ATO.DEPENDENCIES | decision | 2 | resolve_dependency | ready->ATO.LOOKUPS;missing->ATO.BLOCKED | ATO.INPUT | stop | All applicable prerequisites |
